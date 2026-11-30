from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.import_export import create_batch, import_users
from app.services.ldap import sync_users
from app.tasks.celery_app import celery_app, run_async


@celery_app.task(name='app.tasks.sync_tasks.sync_ldap_task', bind=True, max_retries=3)
def sync_ldap_task(self) -> dict:
    async def action(db: AsyncSession) -> dict:
        result = await sync_users(db)
        return {'total': result.total, 'success': result.success, 'failed': result.failed, 'errors': result.errors}

    try:
        return run_async(action)
    except Exception as exc:
        raise self.retry(exc=exc, countdown=30)


@celery_app.task(name='app.tasks.sync_tasks.import_users_task', bind=True, max_retries=2)
def import_users_task(self, file_path: str, file_name: str, idempotency_key: str, operator_id: int | None) -> dict:
    async def action(db: AsyncSession) -> dict:
        path = Path(file_path)
        batch = await create_batch(
            db,
            batch_type='user',
            file_name=file_name,
            storage_path=file_path,
            idempotency_key=idempotency_key,
            operator_id=operator_id,
        )
        batch = await import_users(db, path, operator_id or 0, batch)
        return {
            'batch_id': batch.id,
            'status': batch.status,
            'total': batch.total_rows,
            'success': batch.success_rows,
            'failed': batch.failed_rows,
        }

    try:
        return run_async(action)
    except Exception as exc:
        raise self.retry(exc=exc, countdown=20)


@celery_app.task(name='app.tasks.sync_tasks.ping_task')
def ping_task() -> str:
    return 'pong'
