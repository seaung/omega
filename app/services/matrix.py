from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.code import DataScope
from app.core.permission import MatrixRule, combine_scopes
from app.core.settings import settings
from app.database.redis import redis_client_db
from app.helper.log import get_logger
from app.models.matrix import ManagementMatrix
from app.models.users import User

logger = get_logger(__name__)


def _cache_key(role_codes: frozenset[str], scene_code: str | None) -> str:
    roles = ','.join(sorted(role_codes)) or '-'
    return f'omega:matrix:{roles}:{scene_code or "all"}'


def _serialize(rule: MatrixRule) -> dict[str, Any]:
    return {
        'scene_code': rule.scene_code,
        'role_code': rule.role_code,
        'function_codes': sorted(rule.function_codes),
        'data_scope': rule.data_scope.value,
        'operation_nodes': sorted(rule.operation_nodes),
        'org_ids': sorted(rule.org_ids),
        'asset_group_ids': sorted(rule.asset_group_ids),
        'priority': rule.priority,
    }


def _deserialize(payload: dict[str, Any]) -> MatrixRule:
    return MatrixRule(
        scene_code=payload['scene_code'],
        role_code=payload['role_code'],
        function_codes=frozenset(payload.get('function_codes', [])),
        data_scope=DataScope(payload.get('data_scope', DataScope.ORG_SELF.value)),
        operation_nodes=frozenset(payload.get('operation_nodes', [])),
        org_ids=frozenset(payload.get('org_ids', [])),
        asset_group_ids=frozenset(payload.get('asset_group_ids', [])),
        priority=int(payload.get('priority', 100)),
    )


def _from_model(model: ManagementMatrix) -> MatrixRule:
    return MatrixRule(
        scene_code=model.scene_code,
        role_code=model.role_code,
        function_codes=frozenset(model.function_codes or []),
        data_scope=model.data_scope,
        operation_nodes=frozenset(model.operation_nodes or []),
        org_ids=frozenset(model.org_ids or []),
        asset_group_ids=frozenset(model.asset_group_ids or []),
        priority=model.priority,
    )


async def get_matrix_rules(
    db: AsyncSession,
    role_codes: frozenset[str],
    scene_code: str | None = None,
) -> list[MatrixRule]:
    if not role_codes:
        return []
    key = _cache_key(role_codes, scene_code)
    try:
        cached = await redis_client_db.get(key)
        if cached:
            return [_deserialize(item) for item in json.loads(cached)]
    except Exception as exc:
        logger.debug('matrix_cache_read_failed', extra={'extra': {'error': str(exc)}})

    now = datetime.now(timezone.utc)
    statement = select(ManagementMatrix).where(
        ManagementMatrix.is_active.is_(True),
        ManagementMatrix.role_code.in_(role_codes),
    )
    if scene_code:
        statement = statement.where(ManagementMatrix.scene_code == scene_code)
    statement = statement.order_by(ManagementMatrix.priority.asc(), ManagementMatrix.id.asc())
    result = await db.execute(statement)
    rules = [_from_model(row) for row in result.scalars().all() if row.effective_from is None or row.effective_from <= now]
    rules = [rule for rule in rules if rule.data_scope]

    try:
        await redis_client_db.setex(key, settings.REDIS_CACHE_TTL, json.dumps([_serialize(rule) for rule in rules]))
    except Exception as exc:
        logger.debug('matrix_cache_write_failed', extra={'extra': {'error': str(exc)}})
    return rules


async def resolve_matrix_permissions(
    db: AsyncSession,
    user: User,
    role_codes: frozenset[str],
    scene_code: str | None = None,
) -> tuple[frozenset[str], frozenset[str], DataScope, frozenset[int], frozenset[int]]:
    rules = await get_matrix_rules(db, role_codes, scene_code)
    functions: set[str] = set()
    nodes: set[str] = set()
    org_ids: set[int] = set()
    group_ids: set[int] = set()
    scopes: list[DataScope] = []
    for rule in rules:
        functions.update(rule.function_codes)
        nodes.update(rule.operation_nodes)
        org_ids.update(rule.org_ids)
        group_ids.update(rule.asset_group_ids)
        scopes.append(rule.data_scope)
    if user.department_id:
        org_ids.add(user.department_id)
    return (
        frozenset(functions),
        frozenset(nodes),
        combine_scopes(scopes) if scopes else DataScope.ORG_SELF,
        frozenset(org_ids),
        frozenset(group_ids),
    )


async def invalidate_matrix_cache() -> None:
    try:
        keys = await redis_client_db.keys('omega:matrix:*')
        if keys:
            await redis_client_db.delete(*keys)
    except Exception as exc:
        logger.debug('matrix_cache_invalidate_failed', extra={'extra': {'error': str(exc)}})
