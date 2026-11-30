from datetime import datetime
from enum import Enum

from sqlalchemy import BigInteger, Boolean, DateTime, Float, ForeignKey, Integer, JSON, String
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column

from app.core.code import VulnerabilitySeverity, VulnerabilityStatus
from app.helper.model import Base, id_key


class AssetType(str, Enum):
    HOST = 'host'
    APPLICATION = 'application'
    DATABASE = 'database'
    NETWORK = 'network'
    CLOUD = 'cloud'
    CONTAINER = 'container'


class Criticality(str, Enum):
    LOW = 'low'
    MEDIUM = 'medium'
    HIGH = 'high'
    CRITICAL = 'critical'


class AssignmentStatus(str, Enum):
    PENDING = 'pending'
    ACCEPTED = 'accepted'
    IN_PROGRESS = 'in_progress'
    DONE = 'done'
    REOPENED = 'reopened'


class EvidenceType(str, Enum):
    PROOF = 'proof'
    FIX = 'fix'
    RETEST = 'retest'
    WAIVER = 'waiver'


class AssetGroup(Base):
    """资产组，支持树形结构与负责人。"""

    __tablename__ = 'asset_groups'
    id: Mapped[id_key] = mapped_column(init=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, index=True)
    parent_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey('asset_groups.id', ondelete='CASCADE'), default=None, index=True
    )
    path: Mapped[str] = mapped_column(String(500), default='/', index=True)
    owner_dept_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey('sys_departments.id', ondelete='SET NULL'), default=None
    )
    owner_user_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey('sys_users.id', ondelete='SET NULL'), default=None
    )
    description: Mapped[str | None] = mapped_column(String(500), default=None)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Asset(Base):
    """资产实体，数据权限按资产组与负责人过滤。"""

    __tablename__ = 'assets'
    id: Mapped[id_key] = mapped_column(init=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    asset_no: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
    asset_type: Mapped[AssetType] = mapped_column(SqlEnum(AssetType), default=AssetType.HOST)
    group_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey('asset_groups.id', ondelete='SET NULL'), default=None, index=True
    )
    owner_user_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey('sys_users.id', ondelete='SET NULL'), default=None, index=True
    )
    owner_dept_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey('sys_departments.id', ondelete='SET NULL'), default=None, index=True
    )
    ip_address: Mapped[str | None] = mapped_column(String(64), default=None, index=True)
    hostname: Mapped[str | None] = mapped_column(String(150), default=None)
    os: Mapped[str | None] = mapped_column(String(100), default=None)
    application: Mapped[str | None] = mapped_column(String(150), default=None)
    criticality: Mapped[Criticality] = mapped_column(SqlEnum(Criticality), default=Criticality.MEDIUM)
    status: Mapped[str] = mapped_column(String(30), default='active')
    tags: Mapped[dict | None] = mapped_column(JSON, default=None)
    description: Mapped[str | None] = mapped_column(String(1000), default=None)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Vulnerability(Base):
    """漏洞主表，状态由 SpiffWorkflow 流程驱动。"""

    __tablename__ = 'vulnerabilities'
    id: Mapped[id_key] = mapped_column(init=False)
    vuln_no: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    severity: Mapped[VulnerabilitySeverity] = mapped_column(
        SqlEnum(VulnerabilitySeverity), default=VulnerabilitySeverity.MEDIUM, index=True
    )
    asset_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey('assets.id', ondelete='SET NULL'), default=None, index=True
    )
    source: Mapped[str] = mapped_column(String(50), default='manual')
    status: Mapped[VulnerabilityStatus] = mapped_column(
        SqlEnum(VulnerabilityStatus), default=VulnerabilityStatus.DISCOVERED, index=True
    )
    description: Mapped[str | None] = mapped_column(String(4000), default=None)
    cvss_score: Mapped[float | None] = mapped_column(Float, default=None)
    cve_id: Mapped[str | None] = mapped_column(String(50), default=None, index=True)
    cwe_id: Mapped[str | None] = mapped_column(String(50), default=None)
    suggestion: Mapped[str | None] = mapped_column(String(4000), default=None)
    assignee_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey('sys_users.id', ondelete='SET NULL'), default=None, index=True
    )
    assignee_dept_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey('sys_departments.id', ondelete='SET NULL'), default=None, index=True
    )
    discovered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    discoverer_id: Mapped[int | None] = mapped_column(BigInteger, default=None)
    fix_deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    fixed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    rejection_reason: Mapped[str | None] = mapped_column(String(1000), default=None)
    workflow_instance_id: Mapped[int | None] = mapped_column(BigInteger, default=None, index=True)
    extra: Mapped[dict | None] = mapped_column(JSON, default=None)


class VulnerabilityAssignment(Base):
    """派工记录，外包人员仅可见分配给自己的漏洞。"""

    __tablename__ = 'vulnerability_assignments'
    id: Mapped[id_key] = mapped_column(init=False)
    vulnerability_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey('vulnerabilities.id', ondelete='CASCADE'), nullable=False, index=True
    )
    assignee_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey('sys_users.id', ondelete='CASCADE'), nullable=False, index=True
    )
    assigned_by: Mapped[int | None] = mapped_column(BigInteger, default=None)
    status: Mapped[AssignmentStatus] = mapped_column(SqlEnum(AssignmentStatus), default=AssignmentStatus.PENDING)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    note: Mapped[str | None] = mapped_column(String(1000), default=None)


class VulnerabilityEvidence(Base):
    __tablename__ = 'vulnerability_evidences'
    id: Mapped[id_key] = mapped_column(init=False)
    vulnerability_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey('vulnerabilities.id', ondelete='CASCADE'), nullable=False, index=True
    )
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    evidence_type: Mapped[EvidenceType] = mapped_column(SqlEnum(EvidenceType), default=EvidenceType.PROOF)
    uploaded_by: Mapped[int | None] = mapped_column(BigInteger, default=None)
    description: Mapped[str | None] = mapped_column(String(1000), default=None)


class VulnerabilityComment(Base):
    __tablename__ = 'vulnerability_comments'
    id: Mapped[id_key] = mapped_column(init=False)
    vulnerability_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey('vulnerabilities.id', ondelete='CASCADE'), nullable=False, index=True
    )
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('sys_users.id', ondelete='CASCADE'), nullable=False)
    content: Mapped[str] = mapped_column(String(4000), nullable=False)
    is_internal: Mapped[bool] = mapped_column(Boolean, default=False)


class VulnerabilityTransition(Base):
    """漏洞流转历史，用于审计与时间线展示。"""

    __tablename__ = 'vulnerability_transitions'
    id: Mapped[id_key] = mapped_column(init=False)
    vulnerability_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey('vulnerabilities.id', ondelete='CASCADE'), nullable=False, index=True
    )
    to_status: Mapped[str] = mapped_column(String(30), nullable=False)
    node_key: Mapped[str] = mapped_column(String(50), nullable=False)
    from_status: Mapped[str | None] = mapped_column(String(30), default=None)
    operator_id: Mapped[int | None] = mapped_column(BigInteger, default=None)
    comment: Mapped[str | None] = mapped_column(String(2000), default=None)
    variables: Mapped[dict | None] = mapped_column(JSON, default=None)


VulnerabilitySeverityEnumAlias = VulnerabilitySeverity
