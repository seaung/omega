from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user, get_permission_context
from app.core.permission import PermissionContext
from app.core.response import ok
from app.models.users import User
from app.schemas.auth import LoginRequest
from app.services.auth import build_current_user, login

router = APIRouter(prefix='/auth', tags=['auth'])


@router.post('/login')
async def login_endpoint(
    payload: LoginRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> dict:
    response = await login(
        db,
        payload.username,
        payload.password,
        use_ldap=payload.use_ldap,
        ip=request.client.host if request.client else None,
        user_agent=request.headers.get('user-agent'),
    )
    return ok(response.model_dump(mode='json'))


@router.get('/me')
async def current_user(
    user: User = Depends(get_current_user),
    context: PermissionContext = Depends(get_permission_context),
) -> dict:
    return ok(build_current_user(user, context).model_dump(mode='json'))


@router.post('/logout')
async def logout() -> dict:
    return ok({'message': '已登出'})
