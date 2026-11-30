import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.settings import settings
from app.database.redis import redis_client_db
from app.models.users import User, UserStatus
from app.services.rbac import load_permission_context
from app.services.reports import dashboard, severity_distribution, sla_report
from app.tasks.celery_app import celery_app, run_async


async def _default_context(db: AsyncSession):
    result = await db.execute(select(User).where(User.status == UserStatus.ACTIVE).order_by(User.id))
    user = result.scalar_one_or_none()
    if user is None:
        return None
    return await load_permission_context(db, user, 'audit_report')


@celery_app.task(name='app.tasks.report_tasks.compute_dashboard_task')
def compute_dashboard_task() -> dict:
    async def action(db: AsyncSession) -> dict:
        context = await _default_context(db)
        if context is None:
            return {'skipped': True}
        payload = {
            'summary': await dashboard(db, context),
            'severity': await severity_distribution(db, context),
        }
        try:
            await redis_client_db.setex(
                'omega:dashboard:latest', settings.REDIS_CACHE_TTL, json.dumps(payload, ensure_ascii=False, default=str)
            )
        except Exception:
            pass
        return payload

    return run_async(action)


@celery_app.task(name='app.tasks.report_tasks.compute_sla_task')
def compute_sla_task(days: int = 30) -> dict:
    async def action(db: AsyncSession) -> dict:
        context = await _default_context(db)
        if context is None:
            return {'skipped': True}
        payload = await sla_report(db, context, days)
        try:
            await redis_client_db.setex(
                'omega:sla:latest', settings.REDIS_CACHE_TTL, json.dumps(payload, ensure_ascii=False, default=str)
            )
        except Exception:
            pass
        return {'items': len(payload)}

    return run_async(action)
