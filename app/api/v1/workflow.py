from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_permission_context, require_permission
from app.core.code import PermissionCode
from app.core.permission import PermissionContext
from app.core.response import ok
from app.schemas.workflow import CompleteTaskRequest
from app.services.workflow.service import complete_task, get_history, list_todo_tasks

router = APIRouter(prefix='/workflow', tags=['workflow'])


@router.get('/todo')
async def todo(
    limit: int = Query(default=100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.WORKFLOW_VIEW)),
) -> dict:
    return ok(await list_todo_tasks(db, context, limit))


@router.post('/tasks/{task_id}/complete')
async def complete(
    task_id: int,
    payload: CompleteTaskRequest,
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.WORKFLOW_OPERATE)),
) -> dict:
    task, instance, next_node = await complete_task(
        db,
        task_id=task_id,
        context=context,
        action=payload.action,
        comment=payload.comment,
        variables=payload.variables,
        assignee_id=payload.assignee_id,
    )
    await db.commit()
    return ok(
        {
            'task_id': task.id,
            'instance_id': instance.id,
            'status': instance.status,
            'next_node': next_node,
        }
    )


@router.get('/instances/{instance_id}/history')
async def history(
    instance_id: int,
    db: AsyncSession = Depends(get_db),
    _: None = Depends(require_permission(PermissionCode.WORKFLOW_VIEW)),
) -> dict:
    return ok(await get_history(db, instance_id))
