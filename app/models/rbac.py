from sqlalchemy import BigInteger, Boolean, Column, DateTime, ForeignKey, String, Table, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.helper.model import Base, id_key

user_roles = Table(
    'sys_user_roles',
    Base.metadata,
    Column('user_id', BigInteger, ForeignKey('sys_users.id', ondelete='CASCADE'), primary_key=True),
    Column('role_id', BigInteger, ForeignKey('sys_roles.id', ondelete='CASCADE'), primary_key=True),
    Column('scope_org_id', BigInteger, ForeignKey('sys_departments.id', ondelete='SET NULL'), nullable=True),
    Column('granted_by', BigInteger, nullable=True),
    Column('created_time', DateTime(timezone=True), server_default=func.now(), nullable=False),
)

role_permissions = Table(
    'sys_role_permissions',
    Base.metadata,
    Column('role_id', BigInteger, ForeignKey('sys_roles.id', ondelete='CASCADE'), primary_key=True),
    Column('permission_id', BigInteger, ForeignKey('sys_permissions.id', ondelete='CASCADE'), primary_key=True),
)

role_menus = Table(
    'sys_role_menus',
    Base.metadata,
    Column('role_id', BigInteger, ForeignKey('sys_roles.id', ondelete='CASCADE'), primary_key=True),
    Column('menu_id', BigInteger, ForeignKey('sys_menus.id', ondelete='CASCADE'), primary_key=True),
)

role_operation_nodes = Table(
    'sys_role_operation_nodes',
    Base.metadata,
    Column('role_id', BigInteger, ForeignKey('sys_roles.id', ondelete='CASCADE'), primary_key=True),
    Column('node_key', String(50), primary_key=True),
)

user_asset_groups = Table(
    'sys_user_asset_groups',
    Base.metadata,
    Column('user_id', BigInteger, ForeignKey('sys_users.id', ondelete='CASCADE'), primary_key=True),
    Column('group_id', BigInteger, ForeignKey('asset_groups.id', ondelete='CASCADE'), primary_key=True),
)


class ThreeRoleBinding(Base):
    """三员互斥绑定：一个账号在同一时刻只能拥有一种三员身份。"""

    __tablename__ = 'sys_three_role_bindings'
    __table_args__ = (UniqueConstraint('user_id', name='uq_three_role_user'),)
    id: Mapped[id_key] = mapped_column(init=False)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('sys_users.id', ondelete='CASCADE'), nullable=False)
    role_code: Mapped[str] = mapped_column(String(50), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
