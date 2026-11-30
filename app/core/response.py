from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

from app.core.code import BusinessCode

T = TypeVar('T')


class BaseResponse(BaseModel, Generic[T]):
    code: int = Field(default=BusinessCode.SUCCESS)
    message: str = 'success'
    data: T | None = None
    request_id: str | None = None


class PageData(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int = 1
    page_size: int = 20
    pages: int = 0


class HttpResponse(BaseResponse[T], Generic[T]):
    pass


class ErrorResponse(BaseModel):
    code: int
    message: str
    error: str | None = None
    request_id: str | None = None
    details: Any | None = None


def ok(data: T | None = None, message: str = 'success', request_id: str | None = None) -> dict[str, Any]:
    return {
        'code': BusinessCode.SUCCESS,
        'message': message,
        'data': data,
        'request_id': request_id,
    }


def paginated(
    items: list[T],
    total: int,
    page: int = 1,
    page_size: int = 20,
    message: str = 'success',
    request_id: str | None = None,
) -> dict[str, Any]:
    pages = (total + page_size - 1) // page_size if page_size else 0
    return ok(
        {
            'items': items,
            'total': total,
            'page': page,
            'page_size': page_size,
            'pages': pages,
        },
        message=message,
        request_id=request_id,
    )


def fail(
    code: BusinessCode | int,
    message: str,
    error: str | None = None,
    request_id: str | None = None,
    details: Any | None = None,
) -> dict[str, Any]:
    return {
        'code': int(code),
        'message': message,
        'error': error,
        'request_id': request_id,
        'details': details,
    }
