from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.helper.model import Base, id_key


class AuditLog(Base):
    """只增不改的审计日志。"""

    __tablename__ = 'audit_logs'
    id: Mapped[id_key] = mapped_column(init=False)
    action: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    resource_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    actor_id: Mapped[int | None] = mapped_column(BigInteger, default=None, index=True)
    actor_name: Mapped[str] = mapped_column(String(100), default='')
    resource_id: Mapped[int | None] = mapped_column(BigInteger, default=None, index=True)
    resource_name: Mapped[str | None] = mapped_column(String(200), default=None)
    before: Mapped[dict | None] = mapped_column(JSON, default=None)
    after: Mapped[dict | None] = mapped_column(JSON, default=None)
    reason: Mapped[str | None] = mapped_column(String(1000), default=None)
    ip: Mapped[str | None] = mapped_column(String(64), default=None)
    user_agent: Mapped[str | None] = mapped_column(String(500), default=None)
    request_id: Mapped[str | None] = mapped_column(String(64), default=None, index=True)


class ImportBatch(Base):
    """批量导入任务批次与幂等键。"""

    __tablename__ = 'import_batches'
    id: Mapped[id_key] = mapped_column(init=False)
    batch_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_path: Mapped[str] = mapped_column(String(500), default='')
    idempotency_key: Mapped[str | None] = mapped_column(String(128), default=None, unique=True, index=True)
    status: Mapped[str] = mapped_column(String(30), default='pending', index=True)
    total_rows: Mapped[int] = mapped_column(Integer, default=0)
    success_rows: Mapped[int] = mapped_column(Integer, default=0)
    failed_rows: Mapped[int] = mapped_column(Integer, default=0)
    error_summary: Mapped[dict | None] = mapped_column(JSON, default=None)
    operator_id: Mapped[int | None] = mapped_column(BigInteger, default=None)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)


class ImportError(Base):
    __tablename__ = 'import_errors'
    id: Mapped[id_key] = mapped_column(init=False)
    batch_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey('import_batches.id', ondelete='CASCADE'), nullable=False, index=True
    )
    row_number: Mapped[int] = mapped_column(Integer, nullable=False)
    raw_data: Mapped[dict | None] = mapped_column(JSON, default=None)
    error_message: Mapped[str] = mapped_column(String(1000), default='')


class Notification(Base):
    __tablename__ = 'notifications'
    id: Mapped[id_key] = mapped_column(init=False)
    recipient_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    channel: Mapped[str] = mapped_column(String(30), default='in_app')
    subject: Mapped[str] = mapped_column(String(200), default='')
    content: Mapped[str] = mapped_column(String(4000), default='')
    status: Mapped[str] = mapped_column(String(30), default='pending', index=True)
    related_type: Mapped[str | None] = mapped_column(String(50), default=None)
    related_id: Mapped[int | None] = mapped_column(BigInteger, default=None)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    error_message: Mapped[str | None] = mapped_column(String(1000), default=None)
