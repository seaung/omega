from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, require_permission
from app.core.code import PermissionCode
from app.core.response import ok
from app.models.rbac import ThreeRoleBinding
from app.models.users import Permission, Role
from app.schemas.rbac import RoleCreate, RoleSchema
from app.services.rbac import upsert_role

router = APIRouter(prefix='/rbac', tags=['rbac'])


@router.get('/roles')
async def list_roles(
    db: AsyncSession = Depends(get_db),
    _: None = Depends(require_permission(PermissionCode.ROLE_VIEW)),
) -> dict:
    result = await db.execute(select(Role).order_by(Role.id))
    return ok([RoleSchema.model_validate(role).model_dump(mode='json') for role in result.scalars().all()])


@router.get('/permissions')
async def list_permissions(
    db: AsyncSession = Depends(get_db),
    _: None = Depends(require_permission(PermissionCode.ROLE_VIEW)),
) -> dict:
    result = await db.execute(select(Permission).order_by(Permission.id))
    return ok(
        [
            {
                'id': item.id,
                'code': item.code,
                'name': item.name,
                'type': item.type.value if hasattr(item.type, 'value') else item.type,
                'resource': item.resource,
                'action': item.action,
            }
            for item in result.scalars().all()
        ]
    )


@router.post('/roles')
async def create_role(
    payload: RoleCreate,
    db: AsyncSession = Depends(get_db),
    _: None = Depends(require_permission(PermissionCode.ROLE_MANAGE)),
) -> dict:
    role = await upsert_role(
        db,
        code=payload.code,
        name=payload.name,
        description=payload.description,
        data_scope=payload.data_scope,
        permission_codes=payload.permission_codes,
        operation_nodes=payload.operation_nodes,
    )
    await db.commit()
    return ok(RoleSchema.model_validate(role).model_dump(mode='json'))


@router.get('/three-roles')
async def list_three_roles(
    db: AsyncSession = Depends(get_db),
    _: None = Depends(require_permission(PermissionCode.ROLE_VIEW)),
) -> dict:
    result = await db.execute(select(ThreeRoleBinding).where(ThreeRoleBinding.is_active.is_(True)))
    return ok(
        [
            {'user_id': item.user_id, 'role_code': item.role_code}
            for item in result.scalars().all()
        ]
    )
