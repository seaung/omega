from __future__ import annotations

import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.code import AuditAction
from app.core.exceptions import UnauthorizedException
from app.core.permission import PermissionContext
from app.core.security import create_access_token, hash_password, verify_password
from app.core.settings import settings
from app.schemas.auth import CurrentUser, TokenResponse
from app.services import ldap as ldap_service
from app.services.audit import record_audit
from app.services.rbac import load_permission_context
from app.models.users import User, UserSource, UserStatus


MAX_FAILED_ATTEMPTS = 5
LOCK_MINUTES = 15


async def _find_user(db: AsyncSession, username: str) -> User | None:
    result = await db.execute(select(User).where(User.username == username))
    return result.scalar_one_or_none()


async def authenticate_local(db: AsyncSession, username: str, password: str) -> User:
    user = await _find_user(db, username)
    if user is None or user.status != UserStatus.ACTIVE:
        raise UnauthorizedException()
    if user.locked_until and user.locked_until > datetime.now(timezone.utc):
        raise UnauthorizedException('账号已锁定，请稍后再试')
    if not verify_password(password, user.password_hash):
        user.failed_login_attempts += 1
        if user.failed_login_attempts >= MAX_FAILED_ATTEMPTS:
            user.locked_until = datetime.now(timezone.utc) + timedelta(minutes=LOCK_MINUTES)
        await db.commit()
        raise UnauthorizedException('用户名或密码错误')
    user.failed_login_attempts = 0
    user.locked_until = None
    user.last_login_at = datetime.now(timezone.utc)
    await db.commit()
    return user


async def authenticate_ldap(db: AsyncSession, username: str, password: str) -> User:
    data = ldap_service.authenticate(username, password)
    if data is None:
        raise UnauthorizedException('LDAP 认证失败')
    user = await _find_user(db, username)
    if user is None:
        user = User(
            username=username,
            nickname=data['nickname'] or username,
            password_hash=hash_password(secrets.token_urlsafe(24)),
            email=data.get('email'),
            source=UserSource.LDAP,
            ldap_dn=data['dn'],
            status=UserStatus.ACTIVE,
        )
        db.add(user)
        await db.flush()
    user.last_login_at = datetime.now(timezone.utc)
    user.status = UserStatus.ACTIVE
    await db.commit()
    return user


def build_current_user(user: User, context: PermissionContext) -> CurrentUser:
    return CurrentUser(
        id=user.id,
        username=user.username,
        nickname=user.nickname,
        department_id=user.department_id,
        roles=sorted(context.role_codes),
        permissions=sorted(context.function_codes),
        operation_nodes=sorted(context.operation_nodes),
        data_scope=context.data_scope,
        is_three_role=context.is_three_role,
        three_role_code=context.three_role_code,
    )


async def login(
    db: AsyncSession,
    username: str,
    password: str,
    *,
    use_ldap: bool = False,
    ip: str | None = None,
    user_agent: str | None = None,
) -> TokenResponse:
    user = await authenticate_ldap(db, username, password) if use_ldap else await authenticate_local(db, username, password)
    context = await load_permission_context(db, user)
    current_user = build_current_user(user, context)
    token = create_access_token(
        user.username,
        roles=sorted(context.role_codes),
        org_ids=sorted(context.org_ids),
    )
    await record_audit(
        db,
        action=AuditAction.LOGIN,
        resource_type='user',
        actor_id=user.id,
        actor_name=user.username,
        resource_id=user.id,
        resource_name=user.username,
        ip=ip,
        user_agent=user_agent,
    )
    await db.commit()
    return TokenResponse(
        access_token=token,
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=current_user,
    )
