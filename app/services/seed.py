from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.code import DataScope
from app.core.settings import settings
from app.models.matrix import ManagementMatrix
from app.models.rbac import role_operation_nodes, role_permissions
from app.models.users import Menu, MenuType, Permission, Role
from app.models.workflows import WorkflowDefinition
from app.services.matrix import invalidate_matrix_cache


def _load_json(name: str) -> dict[str, Any]:
    path = settings.path(settings.SEED_DIR) / name
    return json.loads(path.read_text(encoding='utf-8'))


async def _upsert(db: AsyncSession, model, key: str, value: str, values: dict[str, Any]):
    result = await db.execute(select(model).where(getattr(model, key) == value))
    instance = result.scalar_one_or_none()
    if instance is None:
        instance = model(**values)
        db.add(instance)
        await db.flush()
    else:
        for field, field_value in values.items():
            setattr(instance, field, field_value)
    return instance


async def seed_rbac(db: AsyncSession) -> dict[str, int]:
    data = _load_json('rbac_seed.json')
    for item in data['permissions']:
        await _upsert(
            db,
            Permission,
            'code',
            item['code'],
            {
                'code': item['code'],
                'name': item['name'],
                'type': MenuType(item.get('type', 'api')),
                'resource': item.get('resource'),
                'action': item.get('action'),
                'description': item.get('description'),
            },
        )
    await db.flush()

    for item in data['roles']:
        role = await _upsert(
            db,
            Role,
            'code',
            item['code'],
            {
                'code': item['code'],
                'name': item['name'],
                'description': item.get('description'),
                'data_scope': DataScope(item.get('data_scope', 'org_self')),
                'is_system': item.get('is_system', True),
                'is_three_role': item.get('is_three_role', False),
                'three_role_code': item.get('three_role_code'),
                'is_active': True,
            },
        )
        await db.execute(role_permissions.delete().where(role_permissions.c.role_id == role.id))
        permissions = await db.execute(
            select(Permission.id).where(Permission.code.in_(item.get('permissions', [])))
        )
        permission_ids = list(permissions.scalars().all())
        if permission_ids:
            await db.execute(
                role_permissions.insert(),
                [{'role_id': role.id, 'permission_id': pid} for pid in permission_ids],
            )
        await db.execute(role_operation_nodes.delete().where(role_operation_nodes.c.role_id == role.id))
        nodes = item.get('operation_nodes', [])
        if nodes:
            await db.execute(
                role_operation_nodes.insert(),
                [{'role_id': role.id, 'node_key': node} for node in nodes],
            )

    for order, item in enumerate(data.get('menus', []), start=1):
        await _upsert(
            db,
            Menu,
            'route_path',
            item['route_path'],
            {
                'name': item['name'],
                'type': MenuType.MENU,
                'route_path': item['route_path'],
                'icon': item.get('icon'),
                'permission_code': item.get('permission_code'),
                'order': item.get('order', order),
                'is_active': True,
            },
        )
    await db.flush()
    return {'permissions': len(data['permissions']), 'roles': len(data['roles']), 'menus': len(data.get('menus', []))}


async def seed_matrix(db: AsyncSession) -> dict[str, int]:
    data = _load_json('matrix_seed.json')
    for item in data['rules']:
        result = await db.execute(
            select(ManagementMatrix).where(
                ManagementMatrix.scene_code == item['scene_code'],
                ManagementMatrix.role_code == item['role_code'],
            )
        )
        rule = result.scalar_one_or_none()
        values = {
            'scene_code': item['scene_code'],
            'scene_name': item['scene_name'],
            'role_code': item['role_code'],
            'function_codes': item.get('function_codes', []),
            'data_scope': DataScope(item.get('data_scope', 'org_self')),
            'org_ids': item.get('org_ids', []),
            'asset_group_ids': item.get('asset_group_ids', []),
            'operation_nodes': item.get('operation_nodes', []),
            'priority': item.get('priority', 100),
            'is_active': True,
        }
        if rule is None:
            db.add(ManagementMatrix(**values))
        else:
            for field, value in values.items():
                setattr(rule, field, value)
    await db.flush()
    await invalidate_matrix_cache()
    return {'rules': len(data['rules'])}


async def seed_workflows(db: AsyncSession) -> dict[str, int]:
    definitions = [
        {
            'key': 'vulnerability_closure',
            'name': '漏洞闭环流程',
            'version': '1.0',
            'bpmn_path': str(settings.path(settings.BPMN_DIR) / 'vulnerability_closure.bpmn'),
            'description': '发现、定级、派发、确认、修复、复测、关闭、归档',
        }
    ]
    for item in definitions:
        result = await db.execute(select(WorkflowDefinition).where(WorkflowDefinition.key == item['key']))
        definition = result.scalar_one_or_none()
        if definition is None:
            db.add(WorkflowDefinition(**item, is_active=True))
        else:
            for key, value in item.items():
                setattr(definition, key, value)
    await db.flush()
    return {'definitions': len(definitions)}


async def seed_all(db: AsyncSession) -> dict[str, Any]:
    rbac = await seed_rbac(db)
    matrix = await seed_matrix(db)
    workflows = await seed_workflows(db)
    return {'rbac': rbac, 'matrix': matrix, 'workflows': workflows}
