from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.helper.model import Base, id_key


class WorkflowDefinition(Base):
    """BPMN 流程定义索引。"""

    __tablename__ = 'workflow_definitions'
    id: Mapped[id_key] = mapped_column(init=False)
    key: Mapped[str] = mapped_column(String(80), nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    version: Mapped[str] = mapped_column(String(30), default='1.0')
    bpmn_path: Mapped[str] = mapped_column(
        String(500), nullable=False, default='/workflow/bpmn/vulnerability_closure.bpmn'
    )
    description: Mapped[str | None] = mapped_column(String(1000), default=None)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class WorkflowInstance(Base):
    """业务流程实例，持久化当前节点与变量。"""

    __tablename__ = 'workflow_instances'
    id: Mapped[id_key] = mapped_column(init=False)
    business_key: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    business_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    business_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    definition_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey('workflow_definitions.id', ondelete='SET NULL'), default=None, index=True
    )
    status: Mapped[str] = mapped_column(String(30), default='running', index=True)
    current_nodes: Mapped[list] = mapped_column(JSON, default_factory=list)
    variables: Mapped[dict] = mapped_column(JSON, default_factory=dict)
    started_by: Mapped[int | None] = mapped_column(BigInteger, default=None)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)


class WorkflowTask(Base):
    """流程待办任务。"""

    __tablename__ = 'workflow_tasks'
    id: Mapped[id_key] = mapped_column(init=False)
    instance_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey('workflow_instances.id', ondelete='CASCADE'), nullable=False, index=True
    )
    node_key: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    node_name: Mapped[str] = mapped_column(String(150), default='')
    assignee_id: Mapped[int | None] = mapped_column(BigInteger, default=None, index=True)
    candidate_users: Mapped[list] = mapped_column(JSON, default_factory=list)
    status: Mapped[str] = mapped_column(String(30), default='pending', index=True)
    action: Mapped[str | None] = mapped_column(String(50), default=None)
    comment: Mapped[str | None] = mapped_column(String(2000), default=None)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)


class WorkflowHistory(Base):
    """流程节点操作历史。"""

    __tablename__ = 'workflow_histories'
    id: Mapped[id_key] = mapped_column(init=False)
    instance_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey('workflow_instances.id', ondelete='CASCADE'), nullable=False, index=True
    )
    node_key: Mapped[str] = mapped_column(String(50), nullable=False)
    action: Mapped[str] = mapped_column(String(50), default='')
    operator_id: Mapped[int | None] = mapped_column(BigInteger, default=None)
    comment: Mapped[str | None] = mapped_column(String(2000), default=None)
    variables: Mapped[dict | None] = mapped_column(JSON, default=None)
