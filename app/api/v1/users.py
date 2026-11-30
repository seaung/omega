from __future__ import annotations

from fastapi import APIRouter, Depends, File, Query, Request, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user, get_permission_context, require_permission
from app.core.code import AuditAction, DataScope, PermissionCode
from app.core.exceptions import ConflictException, ResourceNotFoundException
from app.core.permission import PermissionContext
from app.core.response import ok, paginated
from app.core.security import hash_password
from app.models.users import Department, User, UserSource, UserStatus
from app.schemas.common import PageParams
from app.schemas.users import DepartmentCreate, RoleAssignment, UserCreate, UserUpdate
from app.services import ldap as ldap_service
from app.services.audit import record_audit
from app.services.import_export import create_batch, export_users, import_users, save_upload
from app.services.rbac import assign_role, get_org_subtree_ids, get_user_roles, revoke_role, sync_three_role_binding

router = APIRouter(prefix='/users', tags=['users'])


@router.get('')
async def list_users(
    params: PageParams = Depends(),
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.USER_VIEW)),
) -> dict:
    statement = select(User)
    if context.data_scope == DataScope.ASSIGNED_ONLY:
        statement = statement.where(User.id == context.user_id)
    elif context.data_scope != DataScope.ALL:
        org_ids = await get_org_subtree_ids(db, context.org_ids)
        statement = statement.where(User.department_id.in_(org_ids))
    if params.keyword:
        keyword = f'%{params.keyword}%'
        statement = statement.where(User.username.like(keyword) | User.nickname.like(keyword))
    total_result = await db.execute(select(func.count()).select_from(statement.subquery()))
    total = int(total_result.scalar_one())
    statement = statement.order_by(User.id.desc()).offset((params.page - 1) * params.page_size).limit(params.page_size)
    result = await db.execute(statement)
    items = [
        {
            'id': user.id,
            'username': user.username,
            'nickname': user.nickname,
            'email': user.email,
            'department_id': user.department_id,
            'status': user.status.value if hasattr(user.status, 'value') else user.status,
            'source': user.source.value if hasattr(user.source, 'value') else user.source,
        }
        for user in result.scalars().all()
    ]
    return paginated(items, total, params.page, params.page_size)


@router.post('')
async def create_user(
    payload: UserCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    actor: User = Depends(get_current_user),
    _: None = Depends(require_permission(PermissionCode.USER_CREATE)),
) -> dict:
    exists = await db.execute(select(User).where(User.username == payload.username))
    if exists.scalar_one_or_none():
        raise ConflictException('账号已存在')
    user = User(
        username=payload.username,
        nickname=payload.nickname,
        password_hash=hash_password(payload.password),
        email=payload.email,
        mobile=payload.mobile,
        department_id=payload.department_id,
        source=UserSource.LOCAL,
        status=UserStatus.ACTIVE,
    )
    db.add(user)
    await db.flush()
    for role_code in payload.role_codes:
        await assign_role(db, user.id, role_code, granted_by=actor.id)
    await record_audit(
        db,
        action=AuditAction.CREATE,
        resource_type='user',
        actor_id=actor.id,
        actor_name=actor.username,
        resource_id=user.id,
        resource_name=user.username,
        after={'username': user.username, 'roles': payload.role_codes},
        ip=request.client.host if request.client else None,
    )
    await db.commit()
    return ok({'id': user.id, 'username': user.username})


@router.put('/{user_id}')
async def update_user(
    user_id: int,
    payload: UserUpdate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    actor: User = Depends(get_current_user),
    _: None = Depends(require_permission(PermissionCode.USER_UPDATE)),
) -> dict:
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise ResourceNotFoundException('账号不存在')
    before = {
        'nickname': user.nickname,
        'email': user.email,
        'department_id': user.department_id,
        'status': user.status.value if hasattr(user.status, 'value') else user.status,
    }
    for field in ('nickname', 'email', 'mobile', 'department_id', 'status'):
        value = getattr(payload, field)
        if value is not None:
            setattr(user, field, value)
    if payload.role_codes is not None:
        roles, _, _ = await get_user_roles(db, user.id)
        for role in roles:
            await revoke_role(db, user.id, role.code)
        for role_code in payload.role_codes:
            await assign_role(db, user.id, role_code, granted_by=actor.id)
    await record_audit(
        db,
        action=AuditAction.UPDATE,
        resource_type='user',
        actor_id=actor.id,
        actor_name=actor.username,
        resource_id=user.id,
        resource_name=user.username,
        before=before,
        after=payload.model_dump(exclude_none=True),
        ip=request.client.host if request.client else None,
    )
    await db.commit()
    return ok({'id': user.id})


@router.delete('/{user_id}')
async def delete_user(
    user_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
    actor: User = Depends(get_current_user),
    _: None = Depends(require_permission(PermissionCode.USER_DELETE)),
) -> dict:
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise ResourceNotFoundException('账号不存在')
    await sync_three_role_binding(db, user.id, None)
    await db.delete(user)
    await record_audit(
        db,
        action=AuditAction.DELETE,
        resource_type='user',
        actor_id=actor.id,
        actor_name=actor.username,
        resource_id=user.id,
        resource_name=user.username,
        ip=request.client.host if request.client else None,
    )
    await db.commit()
    return ok({'deleted': True})


@router.post('/{user_id}/roles')
async def assign_user_role(
    user_id: int,
    payload: RoleAssignment,
    db: AsyncSession = Depends(get_db),
    actor: User = Depends(get_current_user),
    _: None = Depends(require_permission(PermissionCode.ROLE_MANAGE)),
) -> dict:
    await assign_role(db, user_id, payload.role_code, scope_org_id=payload.scope_org_id, granted_by=actor.id)
    await record_audit(
        db,
        action=AuditAction.UPDATE,
        resource_type='user_role',
        actor_id=actor.id,
        actor_name=actor.username,
        resource_id=user_id,
        after={'role_code': payload.role_code},
    )
    await db.commit()
    return ok({'assigned': True})


@router.delete('/{user_id}/roles/{role_code}')
async def revoke_user_role(
    user_id: int,
    role_code: str,
    db: AsyncSession = Depends(get_db),
    actor: User = Depends(get_current_user),
    _: None = Depends(require_permission(PermissionCode.ROLE_MANAGE)),
) -> dict:
    await revoke_role(db, user_id, role_code)
    await db.commit()
    return ok({'revoked': True})


@router.get('/orgs')
async def list_departments(
    db: AsyncSession = Depends(get_db),
    _: None = Depends(require_permission(PermissionCode.ORG_VIEW)),
) -> dict:
    result = await db.execute(select(Department).order_by(Department.path, Department.sort))
    return ok(
        [
            {
                'id': item.id,
                'name': item.name,
                'code': item.code,
                'parent_id': item.parent_id,
                'path': item.path,
                'level': item.level,
                'sort': item.sort,
                'is_active': item.is_active,
            }
            for item in result.scalars().all()
        ]
    )


@router.post('/orgs')
async def create_department(
    payload: DepartmentCreate,
    db: AsyncSession = Depends(get_db),
    _: None = Depends(require_permission(PermissionCode.ORG_MANAGE)),
) -> dict:
    parent_path = '/'
    level = 0
    if payload.parent_id:
        parent = await db.get(Department, payload.parent_id)
        if parent is None:
            raise ResourceNotFoundException('上级组织不存在')
        parent_path = parent.path
        level = parent.level + 1
    department = Department(
        name=payload.name,
        code=payload.code,
        parent_id=payload.parent_id,
        path=parent_path,
        level=level,
        sort=payload.sort,
        leader_id=payload.leader_id,
        manager_ids=payload.manager_ids,
        is_active=True,
    )
    db.add(department)
    await db.flush()
    department.path = f'{parent_path}{department.id}/'
    await db.commit()
    return ok({'id': department.id, 'path': department.path})


@router.post('/import')
async def import_user_file(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    actor: User = Depends(get_current_user),
    _: None = Depends(require_permission(PermissionCode.USER_IMPORT)),
) -> dict:
    content = await file.read()
    path, digest = save_upload(content, file.filename or 'users.csv')
    batch = await create_batch(
        db,
        batch_type='user',
        file_name=file.filename or 'users.csv',
        storage_path=str(path),
        idempotency_key=digest,
        operator_id=actor.id,
    )
    batch = await import_users(db, path, actor.id, batch)
    return ok(
        {
            'batch_id': batch.id,
            'status': batch.status,
            'total': batch.total_rows,
            'success': batch.success_rows,
            'failed': batch.failed_rows,
            'errors': batch.error_summary,
        }
    )


@router.get('/export')
async def export_user_file(
    fmt: str = Query(default='csv', pattern='^(csv|xlsx)$'),
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.USER_EXPORT)),
) -> FileResponse:
    path = await export_users(db, context, fmt)
    return FileResponse(path, filename=path.name)


@router.post('/ldap/sync')
async def sync_ldap_users(
    request: Request,
    db: AsyncSession = Depends(get_db),
    actor: User = Depends(get_current_user),
    _: None = Depends(require_permission(PermissionCode.USER_IMPORT)),
) -> dict:
    result = await ldap_service.sync_users(db)
    await record_audit(
        db,
        action=AuditAction.SYNC,
        resource_type='user',
        actor_id=actor.id,
        actor_name=actor.username,
        after={'success': result.success, 'failed': result.failed},
        ip=request.client.host if request.client else None,
    )
    await db.commit()
    return ok({'total': result.total, 'success': result.success, 'failed': result.failed, 'errors': result.errors})
