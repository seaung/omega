from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.code import VulnerabilitySeverity, VulnerabilityStatus
from app.models.vuln import EvidenceType


class VulnerabilitySchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vuln_no: str
    title: str
    severity: VulnerabilitySeverity
    status: VulnerabilityStatus
    asset_id: int | None = None
    asset: dict | None = None
    cve_id: str | None = None
    cvss_score: float | None = None
    assignee_id: int | None = None
    assignee_dept_id: int | None = None
    fix_deadline: datetime | None = None
    workflow_instance_id: int | None = None
    created_time: datetime | None = None


class VulnerabilityCreate(BaseModel):
    vuln_no: str = Field(min_length=1, max_length=64)
    title: str = Field(min_length=1, max_length=300)
    severity: VulnerabilitySeverity = VulnerabilitySeverity.MEDIUM
    asset_id: int | None = None
    description: str | None = None
    cve_id: str | None = None
    cvss_score: float | None = None
    source: str = 'manual'
    assignee_id: int | None = None
    assignee_dept_id: int | None = None
    fix_deadline: datetime | None = None


class TransitionRequest(BaseModel):
    action: str = Field(min_length=1, max_length=50)
    comment: str | None = None
    assignee_id: int | None = None
    variables: dict = Field(default_factory=dict)


class AssignmentSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vulnerability_id: int
    assignee_id: int
    assigned_by: int | None = None
    status: str
    due_at: datetime | None = None
    note: str | None = None


class AssignmentCreate(BaseModel):
    assignee_id: int
    due_at: datetime | None = None
    note: str | None = None


class EvidenceSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vulnerability_id: int
    evidence_type: EvidenceType
    file_name: str
    file_path: str
    uploaded_by: int | None = None


class CommentSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vulnerability_id: int
    user_id: int
    content: str
    is_internal: bool
