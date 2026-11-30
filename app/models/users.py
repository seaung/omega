from datetime import datetime
from enum import Enum

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Integer, String
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column

from app.core.code import DataScope
from app.helper.model import Base, id_key


class MenuType(str, Enum):
    MENU = 'menu'
    BUTTON = 'button'
    API = 'api'


class UserStatus(str, Enum):
    ACTIVE = 'active'
    DISABLED = 'disabled'
    LOCKED = 'locked'


class UserSource(str, Enum):
    LOCAL = 'local'
    LDAP = 'ldap'
    IMPORT = 'import'


class Department(Base):
    """组织部门，path 使用 /id/ 形式支持上下级管理与前缀查询。"""

    __tablename__ = 'sys_departments'
    id: Mapped[id_key] = mapped_column(init=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, index=True)
    parent_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey('sys_departments.id', ondelete='CASCADE'), default=None, index=True
    )
    path: Mapped[str] = mapped_column(String(500), default='/', index=True)
    level: Mapped[int] = mapped_column(Integer, default=0)
    sort: Mapped[int] = mapped_column(Integer, default=0)
    leader_id: Mapped[int | None] = mapped_column(BigInteger, default=None)
    manager_ids: Mapped[str | None] = mapped_column(String(500), default=None)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Menu(Base):
    """菜单、按钮与 API 权限资源。"""

    __tablename__ = 'sys_menus'
    id: Mapped[id_key] = mapped_column(init=False)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    type: Mapped[MenuType] = mapped_column(SqlEnum(MenuType), default=MenuType.MENU)
    icon: Mapped[str | None] = mapped_column(String(50), default=None)
    component: Mapped[str | None] = mapped_column(String(200), default=None)
    route_path: Mapped[str | None] = mapped_column(String(200), default=None)
    permission_code: Mapped[str | None] = mapped_column(String(100), default=None, index=True)
    parent_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey('sys_menus.id', ondelete='CASCADE'), default=None
    )
    order: Mapped[int] = mapped_column(Integer, default=0)
    is_hidden: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Permission(Base):
    """功能权限点，供管理矩阵引用。"""

    __tablename__ = 'sys_permissions'
    id: Mapped[id_key] = mapped_column(init=False)
    code: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    type: Mapped[MenuType] = mapped_column(SqlEnum(MenuType), default=MenuType.API)
    resource: Mapped[str | None] = mapped_column(String(200), default=None)
    action: Mapped[str | None] = mapped_column(String(50), default=None)
    description: Mapped[str | None] = mapped_column(String(500), default=None)


class Role(Base):
    """角色，包含数据范围与三员标识。"""

    __tablename__ = 'sys_roles'
    id: Mapped[id_key] = mapped_column(init=False)
    code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), default=None)
    data_scope: Mapped[DataScope] = mapped_column(SqlEnum(DataScope), default=DataScope.ORG_SELF)
    is_system: Mapped[bool] = mapped_column(Boolean, default=False)
    is_three_role: Mapped[bool] = mapped_column(Boolean, default=False)
    three_role_code: Mapped[str | None] = mapped_column(String(50), default=None, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class User(Base):
    """统一账号，支持本地、LDAP 与导入三种来源。"""

    __tablename__ = 'sys_users'
    id: Mapped[id_key] = mapped_column(init=False)
    username: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
    nickname: Mapped[str] = mapped_column(String(100), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False, default='')
    email: Mapped[str | None] = mapped_column(String(255), unique=True, default=None)
    mobile: Mapped[str | None] = mapped_column(String(32), default=None)
    employee_no: Mapped[str | None] = mapped_column(String(64), default=None, index=True)
    department_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey('sys_departments.id', ondelete='SET NULL'), default=None, index=True
    )
    source: Mapped[UserSource] = mapped_column(SqlEnum(UserSource), default=UserSource.LOCAL)
    ldap_dn: Mapped[str | None] = mapped_column(String(500), default=None, index=True)
    status: Mapped[UserStatus] = mapped_column(SqlEnum(UserStatus), default=UserStatus.ACTIVE)
    failed_login_attempts: Mapped[int] = mapped_column(Integer, default=0)
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    must_change_password: Mapped[bool] = mapped_column(Boolean, default=False)

    def __str__(self) -> str:
        return f'User(id={self.id}, username={self.username})'

    def __repr__(self) -> str:
        return f'<User id={self.id} username={self.username}>'
