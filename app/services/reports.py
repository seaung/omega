from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.code import DataScope, VulnerabilitySeverity, VulnerabilityStatus
from app.core.permission import PermissionContext
from app.models.audit import AuditLog
from app.models.users import User
from app.models.vuln import Vulnerability
from app.models.workflows import WorkflowTask
from app.services.rbac import apply_vulnerability_scope, get_org_subtree_ids


async def _scoped(db: AsyncSession, context: PermissionContext) -> PermissionContext:
    if context.data_scope in {DataScope.ALL, DataScope.ASSIGNED_ONLY}:
        return context
    return replace(context, org_ids=frozenset(await get_org_subtree_ids(db, context.org_ids)))


async def dashboard(db: AsyncSession, context: PermissionContext) -> dict[str, Any]:
    scoped = await _scoped(db, context)
    statement = apply_vulnerability_scope(select(Vulnerability), scoped)
    result = await db.execute(statement)
    vulnerabilities = list(result.scalars().all())
    now = datetime.now(timezone.utc)
    open_statuses = {
        VulnerabilityStatus.DISCOVERED,
        VulnerabilityStatus.TRIAGED,
        VulnerabilityStatus.ASSIGNED,
        VulnerabilityStatus.CONFIRMED,
        VulnerabilityStatus.FIXING,
        VulnerabilityStatus.FIXED,
        VulnerabilityStatus.RETESTING,
    }
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    pending_result = await db.execute(
        select(func.count()).select_from(
            select(WorkflowTask).where(WorkflowTask.status == 'pending').subquery()
        )
    )
    return {
        'total_vulnerabilities': len(vulnerabilities),
        'open_vulnerabilities': sum(1 for item in vulnerabilities if item.status in open_statuses),
        'critical_count': sum(1 for item in vulnerabilities if item.severity == VulnerabilitySeverity.CRITICAL),
        'high_count': sum(1 for item in vulnerabilities if item.severity == VulnerabilitySeverity.HIGH),
        'overdue_count': sum(
            1
            for item in vulnerabilities
            if item.fix_deadline and item.fix_deadline < now and item.status not in {
                VulnerabilityStatus.CLOSED,
                VulnerabilityStatus.ARCHIVED,
            }
        ),
        'pending_tasks': int(pending_result.scalar_one()),
        'closed_this_month': sum(
            1 for item in vulnerabilities if item.closed_at and item.closed_at >= month_start
        ),
    }


async def severity_distribution(db: AsyncSession, context: PermissionContext) -> list[dict[str, Any]]:
    scoped = await _scoped(db, context)
    statement = apply_vulnerability_scope(
        select(Vulnerability.severity, func.count()).group_by(Vulnerability.severity), scoped
    )
    result = await db.execute(statement)
    return [
        {'label': (severity.value if hasattr(severity, 'value') else severity), 'value': count}
        for severity, count in result.all()
    ]


async def sla_report(db: AsyncSession, context: PermissionContext, days: int = 30) -> list[dict[str, Any]]:
    scoped = await _scoped(db, context)
    since = datetime.now(timezone.utc) - timedelta(days=days)
    statement = apply_vulnerability_scope(
        select(Vulnerability, User).outerjoin(User, User.id == Vulnerability.assignee_id).where(
            Vulnerability.created_time >= since
        ),
        scoped,
    )
    result = await db.execute(statement)
    buckets: dict[int | None, dict[str, Any]] = {}
    for vulnerability, user in result.all():
        key = vulnerability.assignee_id
        bucket = buckets.setdefault(
            key,
            {
                'assignee_id': key,
                'assignee_name': user.nickname if user else '未分配',
                'total': 0,
                'on_time': 0,
                'overdue': 0,
            },
        )
        bucket['total'] += 1
        if vulnerability.closed_at and vulnerability.fix_deadline and vulnerability.closed_at <= vulnerability.fix_deadline:
            bucket['on_time'] += 1
        elif vulnerability.fix_deadline and vulnerability.fix_deadline < datetime.now(timezone.utc):
            bucket['overdue'] += 1
    for bucket in buckets.values():
        bucket['on_time_rate'] = round(bucket['on_time'] / bucket['total'], 4) if bucket['total'] else 0.0
    return sorted(buckets.values(), key=lambda item: item['total'], reverse=True)


async def audit_report(db: AsyncSession, context: PermissionContext, limit: int = 100) -> list[dict[str, Any]]:
    statement = select(AuditLog).order_by(AuditLog.id.desc()).limit(limit)
    if context.data_scope == DataScope.ASSIGNED_ONLY:
        statement = statement.where(AuditLog.actor_id == context.user_id)
    result = await db.execute(statement)
    return [
        {
            'id': item.id,
            'action': item.action,
            'resource_type': item.resource_type,
            'actor_name': item.actor_name,
            'resource_name': item.resource_name,
            'created_time': item.created_time.isoformat() if item.created_time else None,
        }
        for item in result.scalars().all()
    ]
