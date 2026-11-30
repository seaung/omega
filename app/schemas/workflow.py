from datetime import datetime

from pydantic import BaseModel, Field


class WorkflowTaskSchema(BaseModel):
    task_id: int
    instance_id: int
    business_type: str
    business_id: int
    node_key: str
    node_name: str
    assignee_id: int | None = None
    due_at: datetime | None = None
    variables: dict = Field(default_factory=dict)


class CompleteTaskRequest(BaseModel):
    action: str = Field(min_length=1, max_length=50)
    comment: str | None = None
    assignee_id: int | None = None
    variables: dict = Field(default_factory=dict)


class WorkflowHistorySchema(BaseModel):
    id: int
    node_key: str
    action: str
    operator_id: int | None = None
    comment: str | None = None
    variables: dict | None = None
    created_time: datetime | None = None
