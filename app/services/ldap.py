from __future__ import annotations

import secrets
from typing import Any

from ldap3 import Connection, NONE, Server, SUBTREE
from ldap3.utils.conv import escape_filter_chars
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import LDAPException
from app.core.security import hash_password
from app.core.settings import settings
from app.helper.log import get_logger
from app.models.users import Role, User, UserSource, UserStatus
from app.schemas.common import BatchResult
from app.services.rbac import assign_role

logger = get_logger(__name__)


def _server() -> Server:
    return Server(settings.LDAP_URL, get_info=NONE, connect_timeout=settings.LDAP_CONNECT_TIMEOUT)


def _admin_connection() -> Connection:
    if not settings.LDAP_ENABLED:
        raise LDAPException('LDAP 未启用')
    connection = Connection(
        _server(),
        user=settings.LDAP_BIND_DN or None,
        password=settings.LDAP_BIND_PASSWORD or None,
        auto_bind=True,
        receive_timeout=settings.LDAP_CONNECT_TIMEOUT,
    )
    return connection


def _entry_to_user_data(entry: Any) -> dict[str, Any]:
    attributes = entry.entry_attributes_as_dict
    cn = attributes.get('cn') or attributes.get(settings.LDAP_LOGIN_ATTRIBUTE) or []
    mail = attributes.get('mail') or []
    groups = attributes.get(settings.LDAP_ROLE_ATTRIBUTE) or []
    username = str(attributes.get(settings.LDAP_LOGIN_ATTRIBUTE, [cn[0] if cn else ''])[0])
    return {
        'username': username,
        'nickname': str(cn[0]) if cn else username,
        'email': str(mail[0]) if mail else None,
        'dn': entry.entry_dn,
        'groups': [str(group).split(',')[0].removeprefix('CN=').removeprefix('cn=') for group in groups],
    }


def authenticate(username: str, password: str) -> dict[str, Any] | None:
    try:
        connection = _admin_connection()
        search_filter = f'({settings.LDAP_LOGIN_ATTRIBUTE}={escape_filter_chars(username)})'
        found = connection.search(
            settings.LDAP_USER_BASE_DN,
            search_filter,
            search_scope=SUBTREE,
            attributes=['cn', 'mail', settings.LDAP_LOGIN_ATTRIBUTE, settings.LDAP_ROLE_ATTRIBUTE],
            size_limit=1,
        )
        if not found or not connection.entries:
            return None
        data = _entry_to_user_data(connection.entries[0])
        user_connection = Connection(
            _server(), user=data['dn'], password=password, auto_bind=True,
            receive_timeout=settings.LDAP_CONNECT_TIMEOUT,
        )
        if not user_connection.bound:
            return None
        return data
    except LDAPException:
        raise
    except Exception as exc:
        logger.warning('ldap_authenticate_failed', extra={'extra': {'username': username, 'error': str(exc)}})
        return None


def search_users() -> list[dict[str, Any]]:
    try:
        connection = _admin_connection()
        connection.search(
            settings.LDAP_USER_BASE_DN,
            f'(objectClass={settings.LDAP_USER_OBJECT_CLASS})',
            search_scope=SUBTREE,
            attributes=['cn', 'mail', settings.LDAP_LOGIN_ATTRIBUTE, settings.LDAP_ROLE_ATTRIBUTE],
            size_limit=settings.LDAP_SYNC_PAGE_SIZE,
        )
        return [_entry_to_user_data(entry) for entry in connection.entries]
    except LDAPException:
        raise
    except Exception as exc:
        raise LDAPException(f'LDAP 查询失败: {exc}') from exc


async def sync_users(db: AsyncSession) -> BatchResult:
    entries = search_users()
    result = BatchResult(total=len(entries))
    role_result = await db.execute(select(Role.code))
    known_roles = set(role_result.scalars().all())

    for entry in entries:
        try:
            username = entry['username']
            if not username:
                raise ValueError('LDAP 条目缺少登录名')
            query = await db.execute(select(User).where(User.username == username))
            user = query.scalar_one_or_none()
            if user is None:
                user = User(
                    username=username,
                    nickname=entry['nickname'] or username,
                    password_hash=hash_password(secrets.token_urlsafe(24)),
                    email=entry.get('email'),
                    source=UserSource.LDAP,
                    ldap_dn=entry['dn'],
                    status=UserStatus.ACTIVE,
                )
                db.add(user)
                await db.flush()
            else:
                user.nickname = entry['nickname'] or user.nickname
                user.email = entry.get('email') or user.email
                user.ldap_dn = entry['dn']
                user.source = UserSource.LDAP

            for group in entry.get('groups', []):
                role_code = group.lower()
                if role_code in known_roles:
                    await assign_role(db, user.id, role_code)
            result.success += 1
        except Exception as exc:
            result.failed += 1
            result.errors.append({'username': entry.get('username'), 'error': str(exc)})
            logger.warning('ldap_sync_user_failed', extra={'extra': {'username': entry.get('username'), 'error': str(exc)}})
    await db.commit()
    return result
