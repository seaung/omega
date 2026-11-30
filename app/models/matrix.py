from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, JSON, String
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column

from app.core.code import DataScope
from app.helper.model import Base, id_key


class ManagementMatrix(Base):
    """管理矩阵：场景 × 角色 × 功能 × 数据范围 × 运营节点。"""

    __tablename__ = 'management_matrix'
    id: Mapped[id_key] = mapped_column(init=False)
    scene_code: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    scene_name: Mapped[str] = mapped_column(String(150), nullable=False)
    role_code: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    function_codes: Mapped[list] = mapped_column(JSON, default_factory=list)
    data_scope: Mapped[DataScope] = mapped_column(SqlEnum(DataScope), default=DataScope.ORG_SELF, index=True)
    org_ids: Mapped[list] = mapped_column(JSON, default_factory=list)
    asset_group_ids: Mapped[list] = mapped_column(JSON, default_factory=list)
    operation_nodes: Mapped[list] = mapped_column(JSON, default_factory=list)
    priority: Mapped[int] = mapped_column(Integer, default=100)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    effective_from: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    effective_to: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    description: Mapped[str | None] = mapped_column(String(1000), default=None)


class DataScopeRule(Base):
    """数据范围细则，支持组织、资产组、指派关系等条件。"""

    __tablename__ = 'data_scope_rules'
    id: Mapped[id_key] = mapped_column(init=False)
    role_code: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    resource_type: Mapped[str] = mapped_column(String(50), nullable=False)
    scope_type: Mapped[str] = mapped_column(String(50), nullable=False)
    scope_value: Mapped[str | None] = mapped_column(String(255), default=None)
    condition: Mapped[dict | None] = mapped_column(JSON, default=None)
    is_allow: Mapped[bool] = mapped_column(Boolean, default=True)
    priority: Mapped[int] = mapped_column(Integer, default=100)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
