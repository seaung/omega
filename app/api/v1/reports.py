from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_permission_context, require_permission
from app.core.code import PermissionCode
from app.core.permission import PermissionContext
from app.core.response import ok
from app.services.reports import audit_report, dashboard, severity_distribution, sla_report

router = APIRouter(prefix='/reports', tags=['reports'])


@router.get('/dashboard')
async def dashboard_endpoint(
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.REPORT_VIEW)),
) -> dict:
    return ok(await dashboard(db, context))


@router.get('/severity')
async def severity_endpoint(
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.REPORT_VIEW)),
) -> dict:
    return ok(await severity_distribution(db, context))


@router.get('/sla')
async def sla_endpoint(
    days: int = Query(default=30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.REPORT_VIEW)),
) -> dict:
    return ok(await sla_report(db, context, days))


@router.get('/audits')
async def audits_endpoint(
    limit: int = Query(default=100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.AUDIT_VIEW)),
) -> dict:
    return ok(await audit_report(db, context, limit))
