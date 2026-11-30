from __future__ import annotations

from sqlalchemy import Select, false, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.code import DataScope
from app.core.exceptions import (
    DataScopeDeniedException,
    OperationNodeDeniedException,
    PermissionDeniedException,
    ResourceNotFoundException,
    ThreeRoleConflictException,
)
from app.core.permission import PermissionContext, SCOPE_RESTRICTIVENESS
from app.models.rbac import (
    ThreeRoleBinding,
    role_operation_nodes,
    role_permissions,
    user_asset_groups,
    user_roles,
)
from app.models.users import Department, Permission, Role, User
from app.models.vuln import Asset, Vulnerability, VulnerabilityAssignment
from app.services.matrix import resolve_matrix_permissions


async def get_user_roles(db: AsyncSession, user_id: int) -> tuple[list[Role], frozenset[int], frozenset[str]]:
    result = await db.execute(
        select(Role)
        .join(user_roles, user_roles.c.role_id == Role.id)
        .where(user_roles.c.user_id == user_id, Role.is_active.is_(True))
    )
    roles = list(result.scalars().all())
    return roles, frozenset(role.id for role in roles), frozenset(role.code for role in roles)


async def get_role_permissions(db: AsyncSession, role_ids: frozenset[int]) -> frozenset[str]:
    if not role_ids:
        return frozenset()
    result = await db.execute(
        select(Permission.code)
        .join(role_permissions, role_permissions.c.permission_id == Permission.id)
        .where(role_permissions.c.role_id.in_(role_ids))
    )
    return frozenset(result.scalars().all())


async def get_operation_nodes(db: AsyncSession, role_ids: frozenset[int]) -> frozenset[str]:
    if not role_ids:
        return frozenset()
    result = await db.execute(
        select(role_operation_nodes.c.node_key).where(role_operation_nodes.c.role_id.in_(role_ids))
    )
    return frozenset(result.scalars().all())


async def get_scope_org_ids(db: AsyncSession, user_id: int) -> frozenset[int]:
    result = await db.execute(
        select(user_roles.c.scope_org_id).where(
            user_roles.c.user_id == user_id, user_roles.c.scope_org_id.is_not(None)
        )
    )
    return frozenset(item for item in result.scalars().all() if item is not None)


async def get_asset_group_ids(db: AsyncSession, user_id: int) -> frozenset[int]:
    result = await db.execute(select(user_asset_groups.c.group_id).where(user_asset_groups.c.user_id == user_id))
    return frozenset(result.scalars().all())


async def get_assigned_vulnerability_ids(db: AsyncSession, user_id: int) -> frozenset[int]:
    result = await db.execute(
        select(VulnerabilityAssignment.vulnerability_id).where(VulnerabilityAssignment.assignee_id == user_id)
    )
    return frozenset(result.scalars().all())


async def load_permission_context(
    db: AsyncSession,
    user: User,
    scene_code: str | None = None,
) -> PermissionContext:
    roles, role_ids, role_codes = await get_user_roles(db, user.id)
    direct_functions = await get_role_permissions(db, role_ids)
    direct_nodes = await get_operation_nodes(db, role_ids)
    matrix_functions, matrix_nodes, matrix_scope, matrix_orgs, matrix_groups = await resolve_matrix_permissions(
        db, user, role_codes, scene_code
    )

    role_scopes = [role.data_scope for role in roles]
    data_scope = (
        matrix_scope
        if matrix_functions or matrix_nodes
        else (
            max(role_scopes, key=lambda scope: SCOPE_RESTRICTIVENESS[scope])
            if role_scopes
            else DataScope.ORG_SELF
        )
    )

    org_ids = set(matrix_orgs)
    org_ids.update(await get_scope_org_ids(db, user.id))
    if user.department_id:
        org_ids.add(user.department_id)

    group_ids = set(matrix_groups)
    group_ids.update(await get_asset_group_ids(db, user.id))

    binding = await db.execute(
        select(ThreeRoleBinding).where(ThreeRoleBinding.user_id == user.id, ThreeRoleBinding.is_active.is_(True))
    )
    three_role = binding.scalar_one_or_none()
    three_role_code = three_role.role_code if three_role else next(
        (role.three_role_code for role in roles if role.is_three_role and role.three_role_code), None
    )

    return PermissionContext(
        user_id=user.id,
        username=user.username,
        role_codes=role_codes,
        role_ids=role_ids,
        function_codes=direct_functions | matrix_functions,
        operation_nodes=direct_nodes | matrix_nodes,
        org_ids=frozenset(org_ids),
        asset_group_ids=frozenset(group_ids),
        assigned_vulnerability_ids=await get_assigned_vulnerability_ids(db, user.id),
        data_scope=data_scope,
        is_three_role=bool(three_role_code),
        three_role_code=three_role_code,
    )


def require_permission(context: PermissionContext, code: str) -> None:
    if not context.can(code):
        raise PermissionDeniedException(details={'required': code})


def require_operation_node(context: PermissionContext, node: str) -> None:
    if not context.can_node(node):
        raise OperationNodeDeniedException(details={'required_node': node})


async def get_org_subtree_ids(db: AsyncSession, root_ids: frozenset[int] | set[int]) -> set[int]:
    if not root_ids:
        return set()
    result = await db.execute(select(Department.id, Department.path).where(Department.id.in_(root_ids)))
    paths = [row.path for row in result.all() if row.path]
    if not paths:
        return set(root_ids)
    result = await db.execute(select(Department.id).where(or_(*[Department.path.startswith(path) for path in paths])))
    return set(result.scalars().all()) | set(root_ids)


def apply_vulnerability_scope(statement: Select, context: PermissionContext) -> Select:
    if context.data_scope == DataScope.ALL:
        return statement
    if context.data_scope == DataScope.ASSIGNED_ONLY:
        return statement.where(
            or_(
                Vulnerability.assignee_id == context.user_id,
                Vulnerability.id.in_(context.assigned_vulnerability_ids),
            )
        )
    if context.data_scope == DataScope.ASSET_GROUP:
        asset_ids = select(Asset.id).where(Asset.group_id.in_(context.asset_group_ids))
        return statement.where(Vulnerability.asset_id.in_(asset_ids))
    return statement.where(
        or_(
            Vulnerability.assignee_dept_id.in_(context.org_ids),
            Vulnerability.asset_id.in_(select(Asset.id).where(Asset.owner_dept_id.in_(context.org_ids))),
        )
    )


def apply_asset_scope(statement: Select, context: PermissionContext) -> Select:
    if context.data_scope == DataScope.ALL:
        return statement
    if context.data_scope == DataScope.ASSIGNED_ONLY:
        return statement.where(false())
    if context.data_scope == DataScope.ASSET_GROUP:
        return statement.where(Asset.group_id.in_(context.asset_group_ids))
    return statement.where(
        or_(
            Asset.owner_dept_id.in_(context.org_ids),
            Asset.owner_user_id == context.user_id,
            Asset.group_id.in_(context.asset_group_ids),
        )
    )


async def ensure_data_scope(context: PermissionContext, org_id: int | None) -> None:
    if context.data_scope == DataScope.ALL or org_id is None:
        return
    if org_id not in context.org_ids:
        raise DataScopeDeniedException()


async def check_three_role_conflict(db: AsyncSession, user_id: int, role_code: str) -> None:
    result = await db.execute(
        select(ThreeRoleBinding).where(ThreeRoleBinding.user_id == user_id, ThreeRoleBinding.is_active.is_(True))
    )
    binding = result.scalar_one_or_none()
    if binding and binding.role_code != role_code:
        raise ThreeRoleConflictException()
    roles, _, _ = await get_user_roles(db, user_id)
    for role in roles:
        if role.is_three_role and role.code != role_code:
            raise ThreeRoleConflictException()


async def assign_role(
    db: AsyncSession,
    user_id: int,
    role_code: str,
    *,
    scope_org_id: int | None = None,
    granted_by: int | None = None,
) -> None:
    await check_three_role_conflict(db, user_id, role_code)
    role_result = await db.execute(select(Role).where(Role.code == role_code))
    role = role_result.scalar_one_or_none()
    if role is None:
        raise ResourceNotFoundException(f'角色 {role_code} 不存在')
    exists = await db.execute(
        select(user_roles.c.user_id).where(
            user_roles.c.user_id == user_id, user_roles.c.role_id == role.id
        )
    )
    if exists.first() is None:
        await db.execute(
            user_roles.insert().values(
                user_id=user_id,
                role_id=role.id,
                scope_org_id=scope_org_id,
                granted_by=granted_by,
            )
        )
    if role.is_three_role and role.three_role_code:
        await sync_three_role_binding(db, user_id, role.three_role_code)


async def revoke_role(db: AsyncSession, user_id: int, role_code: str) -> None:
    role_result = await db.execute(select(Role).where(Role.code == role_code))
    role = role_result.scalar_one_or_none()
    if role is None:
        return
    await db.execute(user_roles.delete().where(user_roles.c.user_id == user_id, user_roles.c.role_id == role.id))
    if role.is_three_role:
        await sync_three_role_binding(db, user_id, None)


async def sync_three_role_binding(db: AsyncSession, user_id: int, role_code: str | None) -> None:
    result = await db.execute(
        select(ThreeRoleBinding).where(ThreeRoleBinding.user_id == user_id, ThreeRoleBinding.is_active.is_(True))
    )
    current = result.scalar_one_or_none()
    if current:
        current.is_active = False
    if role_code:
        db.add(ThreeRoleBinding(user_id=user_id, role_code=role_code, is_active=True))


async def upsert_role(
    db: AsyncSession,
    *,
    code: str,
    name: str,
    description: str | None,
    data_scope: DataScope,
    permission_codes: list[str],
    operation_nodes: list[str],
) -> Role:
    result = await db.execute(select(Role).where(Role.code == code))
    role = result.scalar_one_or_none()
    if role is None:
        role = Role(code=code, name=name, description=description, data_scope=data_scope, is_active=True)
        db.add(role)
        await db.flush()
    else:
        role.name = name
        role.description = description
        role.data_scope = data_scope

    await db.execute(role_permissions.delete().where(role_permissions.c.role_id == role.id))
    if permission_codes:
        permission_result = await db.execute(select(Permission.id).where(Permission.code.in_(permission_codes)))
        permission_ids = list(permission_result.scalars().all())
        if permission_ids:
            await db.execute(
                role_permissions.insert(),
                [{'role_id': role.id, 'permission_id': pid} for pid in permission_ids],
            )

    await db.execute(role_operation_nodes.delete().where(role_operation_nodes.c.role_id == role.id))
    if operation_nodes:
        await db.execute(
            role_operation_nodes.insert(),
            [{'role_id': role.id, 'node_key': node} for node in operation_nodes],
        )
    return role
