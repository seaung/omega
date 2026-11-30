from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ResourceNotFoundException, WorkflowException
from app.core.permission import PermissionContext
from app.models.workflows import WorkflowDefinition, WorkflowHistory, WorkflowInstance, WorkflowTask
from app.services.rbac import require_operation_node
from app.services.workflow.engine import workflow_engine
from app.services.workflow.task_map import NODE_TO_STATUS, NEXT_NODE

DEFAULT_DEFINITION_KEY = 'vulnerability_closure'


async def _get_definition(db: AsyncSession) -> WorkflowDefinition | None:
    result = await db.execute(
        select(WorkflowDefinition).where(WorkflowDefinition.key == DEFAULT_DEFINITION_KEY, WorkflowDefinition.is_active.is_(True))
    )
    return result.scalar_one_or_none()


async def start_workflow(
    db: AsyncSession,
    *,
    business_type: str,
    business_id: int,
    started_by: int | None,
    variables: dict[str, Any] | None = None,
) -> WorkflowInstance:
    definition = await _get_definition(db)
    initial_node = workflow_engine.initial_node()
    instance = WorkflowInstance(
        business_key=f'{business_type}:{business_id}',
        business_type=business_type,
        business_id=business_id,
        definition_id=definition.id if definition else None,
        status='running',
        current_nodes=[initial_node],
        variables=variables or {},
        started_by=started_by,
        started_at=datetime.now(timezone.utc),
    )
    db.add(instance)
    await db.flush()
    db.add(
        WorkflowTask(
            instance_id=instance.id,
            node_key=initial_node,
            node_name=initial_node,
            assignee_id=None,
            candidate_users=[],
            status='pending',
        )
    )
    db.add(
        WorkflowHistory(
            instance_id=instance.id,
            node_key='discover',
            action='start',
            operator_id=started_by,
            variables=variables or {},
        )
    )
    await db.flush()
    return instance


async def get_instance(
    db: AsyncSession,
    business_type: str,
    business_id: int,
) -> WorkflowInstance | None:
    result = await db.execute(
        select(WorkflowInstance).where(
            WorkflowInstance.business_type == business_type,
            WorkflowInstance.business_id == business_id,
        )
    )
    return result.scalar_one_or_none()


async def get_pending_task(db: AsyncSession, instance_id: int) -> WorkflowTask | None:
    result = await db.execute(
        select(WorkflowTask).where(
            WorkflowTask.instance_id == instance_id,
            WorkflowTask.status == 'pending',
        )
    )
    return result.scalar_one_or_none()


async def list_todo_tasks(db: AsyncSession, context: PermissionContext, limit: int = 100) -> list[dict[str, Any]]:
    result = await db.execute(
        select(WorkflowTask, WorkflowInstance)
        .join(WorkflowInstance, WorkflowInstance.id == WorkflowTask.instance_id)
        .where(WorkflowTask.status == 'pending')
        .order_by(WorkflowTask.id.desc())
        .limit(limit)
    )
    tasks: list[dict[str, Any]] = []
    for task, instance in result.all():
        candidates = set(task.candidate_users or [])
        if task.assignee_id not in (None, context.user_id) and context.user_id not in candidates:
            continue
        if task.node_key not in context.operation_nodes:
            continue
        tasks.append(
            {
                'task_id': task.id,
                'instance_id': instance.id,
                'business_type': instance.business_type,
                'business_id': instance.business_id,
                'node_key': task.node_key,
                'node_name': task.node_name,
                'assignee_id': task.assignee_id,
                'due_at': task.due_at,
                'variables': instance.variables,
            }
        )
    return tasks


async def complete_task(
    db: AsyncSession,
    *,
    task_id: int,
    context: PermissionContext,
    action: str = 'complete',
    comment: str | None = None,
    variables: dict[str, Any] | None = None,
    assignee_id: int | None = None,
) -> tuple[WorkflowTask, WorkflowInstance, str]:
    result = await db.execute(select(WorkflowTask).where(WorkflowTask.id == task_id))
    task = result.scalar_one_or_none()
    if task is None or task.status != 'pending':
        raise ResourceNotFoundException('待办任务不存在或已处理')
    require_operation_node(context, task.node_key)
    if task.assignee_id is not None and task.assignee_id != context.user_id:
        raise WorkflowException('当前待办不属于该账号')

    instance = await db.get(WorkflowInstance, task.instance_id)
    if instance is None:
        raise ResourceNotFoundException('流程实例不存在')

    next_node = workflow_engine.advance(task.node_key, {**(variables or {}), 'action': action})
    task.status = 'done'
    task.action = action
    task.comment = comment
    task.completed_at = datetime.now(timezone.utc)

    db.add(
        WorkflowHistory(
            instance_id=instance.id,
            node_key=task.node_key,
            action=action,
            operator_id=context.user_id,
            comment=comment,
            variables=variables or {},
        )
    )

    if next_node:
        db.add(
            WorkflowTask(
                instance_id=instance.id,
                node_key=next_node,
                node_name=next_node,
                assignee_id=assignee_id,
                candidate_users=[],
                status='pending',
            )
        )
        instance.current_nodes = [next_node]
    else:
        instance.status = 'completed'
        instance.current_nodes = []
        instance.ended_at = datetime.now(timezone.utc)

    instance.variables = {**(instance.variables or {}), **(variables or {})}
    await db.flush()
    return task, instance, next_node


async def get_history(db: AsyncSession, instance_id: int) -> list[dict[str, Any]]:
    result = await db.execute(
        select(WorkflowHistory).where(WorkflowHistory.instance_id == instance_id).order_by(WorkflowHistory.id)
    )
    return [
        {
            'id': item.id,
            'node_key': item.node_key,
            'action': item.action,
            'operator_id': item.operator_id,
            'comment': item.comment,
            'variables': item.variables,
            'created_time': item.created_time,
        }
        for item in result.scalars().all()
    ]


def next_status(node_key: str) -> str:
    return NODE_TO_STATUS.get(node_key, '').value if NODE_TO_STATUS.get(node_key) else NEXT_NODE.get(node_key, '')
