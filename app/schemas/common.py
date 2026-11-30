from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar('T')


class PageParams(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=200)
    keyword: str | None = None
    sort: str | None = None
    order: str = 'desc'


class BatchResult(BaseModel, Generic[T]):
    total: int = 0
    success: int = 0
    failed: int = 0
    errors: list[dict[str, Any]] = Field(default_factory=list)


class IdList(BaseModel):
    ids: list[int] = Field(default_factory=list)


class StatusResponse(BaseModel):
    success: bool = True
    message: str = 'ok'
