from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ImportBatchSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    batch_type: str
    file_name: str
    status: str
    total_rows: int
    success_rows: int
    failed_rows: int
    error_summary: dict | None = None
    operator_id: int | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None


class ImportResult(BaseModel):
    batch_id: int
    status: str
    total: int
    success: int
    failed: int
    errors: dict | None = None
