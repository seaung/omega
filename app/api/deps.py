from __future__ import annotations

from collections.abc import Callable

from fastapi import Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import UnauthorizedException
from app.core.permission import PermissionContext
from app.core.security import decode_access_token
from app.core.settings import settings
from app.database.db import get_db
from app.models.users import User, UserStatus
from app.services.rbac import (
    load_permission_context,
    require_operation_node as check_node,
    require_permission as check_permission,
)


async def get_current_user(request: Request, db: AsyncSession = Depends(get_db)) -> User:
    header = request.headers.get('authorization', '')
    token = header[7:] if header.lower().startswith('bearer ') else request.cookies.get(settings.SESSION_COOKIE_NAME)
    if not token:
        raise UnauthorizedException('缺少访问令牌')
    payload = decode_access_token(token)
    result = await db.execute(select(User).where(User.username == payload['sub']))
    user = result.scalar_one_or_none()
    if user is None or user.status != UserStatus.ACTIVE:
        raise UnauthorizedException('账号不存在或已禁用')
    return user


async def get_permission_context(
    request: Request,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PermissionContext:
    cached = getattr(request.state, 'permission_context', None)
    if cached is not None:
        return cached
    scene_code = request.headers.get('x-scene-code')
    context = await load_permission_context(db, user, scene_code)
    request.state.permission_context = context
    return context


def require_permission(code: str) -> Callable[..., None]:
    async def dependency(context: PermissionContext = Depends(get_permission_context)) -> None:
        check_permission(context, code)

    return dependency


def require_operation_node(node: str) -> Callable[..., None]:
    async def dependency(context: PermissionContext = Depends(get_permission_context)) -> None:
        check_node(context, node)

    return dependency


__all__ = [
    'get_db',
    'get_current_user',
    'get_permission_context',
    'require_permission',
    'require_operation_node',
]
