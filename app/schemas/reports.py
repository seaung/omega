from pydantic import BaseModel, Field


class DashboardSummary(BaseModel):
    total_vulnerabilities: int = 0
    open_vulnerabilities: int = 0
    critical_count: int = 0
    high_count: int = 0
    overdue_count: int = 0
    pending_tasks: int = 0
    closed_this_month: int = 0


class SeverityPoint(BaseModel):
    label: str
    value: int


class SlaReportItem(BaseModel):
    assignee_id: int | None = None
    assignee_name: str = ''
    total: int = 0
    on_time: int = 0
    overdue: int = 0
    on_time_rate: float = 0.0


class AuditReportItem(BaseModel):
    id: int
    action: str
    resource_type: str
    actor_name: str
    resource_name: str | None = None
    created_time: str | None = None


class ReportQuery(BaseModel):
    days: int = Field(default=30, ge=1, le=365)
