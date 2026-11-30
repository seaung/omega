from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.code import AuditAction
from app.helper.log import request_id_var
from app.models.audit import AuditLog


async def record_audit(
    db: AsyncSession,
    *,
    action: AuditAction | str,
    resource_type: str,
    actor_id: int | None = None,
    actor_name: str = '',
    resource_id: int | None = None,
    resource_name: str | None = None,
    before: dict[str, Any] | None = None,
    after: dict[str, Any] | None = None,
    reason: str | None = None,
    ip: str | None = None,
    user_agent: str | None = None,
    flush: bool = True,
) -> AuditLog:
    entry = AuditLog(
        action=action.value if isinstance(action, AuditAction) else action,
        resource_type=resource_type,
        actor_id=actor_id,
        actor_name=actor_name,
        resource_id=resource_id,
        resource_name=resource_name,
        before=before,
        after=after,
        reason=reason,
        ip=ip,
        user_agent=user_agent,
        request_id=request_id_var.get(),
    )
    db.add(entry)
    if flush:
        await db.flush()
    return entry


async def list_audits(
    db: AsyncSession,
    *,
    action: str | None = None,
    actor_id: int | None = None,
    resource_type: str | None = None,
    limit: int = 100,
) -> list[AuditLog]:
    statement = select(AuditLog).order_by(AuditLog.created_time.desc()).limit(limit)
    if action:
        statement = statement.where(AuditLog.action == action)
    if actor_id:
        statement = statement.where(AuditLog.actor_id == actor_id)
    if resource_type:
        statement = statement.where(AuditLog.resource_type == resource_type)
    result = await db.execute(statement)
    return list(result.scalars().all())
