from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_permission_context
from app.core.permission import PermissionContext
from app.core.response import ok
from app.models.audit import ImportBatch, ImportError
from app.schemas.import_export import ImportBatchSchema

router = APIRouter(prefix='/import-export', tags=['import-export'])


@router.get('/batches')
async def list_batches(
    batch_type: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
) -> dict:
    statement = select(ImportBatch).order_by(ImportBatch.id.desc()).limit(limit)
    if batch_type:
        statement = statement.where(ImportBatch.batch_type == batch_type)
    if context.data_scope.value != 'all' and context.data_scope.value != 'assigned_only':
        statement = statement.where(ImportBatch.operator_id == context.user_id)
    result = await db.execute(statement)
    return ok([ImportBatchSchema.model_validate(item).model_dump(mode='json') for item in result.scalars().all()])


@router.get('/batches/{batch_id}')
async def batch_detail(
    batch_id: int,
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
) -> dict:
    batch = await db.get(ImportBatch, batch_id)
    if batch is None:
        return ok(None)
    result = await db.execute(select(ImportError).where(ImportError.batch_id == batch_id))
    errors = [
        {'row': item.row_number, 'raw': item.raw_data, 'error': item.error_message}
        for item in result.scalars().all()
    ]
    return ok({**ImportBatchSchema.model_validate(batch).model_dump(mode='json'), 'errors': errors})
