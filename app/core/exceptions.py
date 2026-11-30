from typing import Any

from app.core.code import BusinessCode, ErrorCode


class AppException(Exception):
    def __init__(
        self,
        message: str,
        *,
        code: BusinessCode = BusinessCode.BAD_REQUEST,
        error: ErrorCode | str = ErrorCode.RESOURCE_NOT_FOUND,
        http_status: int = 400,
        details: Any | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.error = error.value if isinstance(error, ErrorCode) else error
        self.http_status = http_status
        self.details = details


class UnauthorizedException(AppException):
    def __init__(self, message: str = '认证失败或令牌已过期', **kwargs: Any) -> None:
        super().__init__(
            message,
            code=BusinessCode.UNAUTHORIZED,
            error=kwargs.pop('error', ErrorCode.INVALID_CREDENTIALS),
            http_status=401,
            **kwargs,
        )


class PermissionDeniedException(AppException):
    def __init__(self, message: str = '功能权限不足', **kwargs: Any) -> None:
        super().__init__(
            message,
            code=BusinessCode.FORBIDDEN,
            error=kwargs.pop('error', ErrorCode.PERMISSION_DENIED),
            http_status=403,
            **kwargs,
        )


class DataScopeDeniedException(AppException):
    def __init__(self, message: str = '超出数据权限范围', **kwargs: Any) -> None:
        super().__init__(
            message,
            code=BusinessCode.FORBIDDEN,
            error=kwargs.pop('error', ErrorCode.DATA_SCOPE_DENIED),
            http_status=403,
            **kwargs,
        )


class OperationNodeDeniedException(AppException):
    def __init__(self, message: str = '当前角色无权参与该运营环节', **kwargs: Any) -> None:
        super().__init__(
            message,
            code=BusinessCode.FORBIDDEN,
            error=kwargs.pop('error', ErrorCode.OPERATION_NODE_DENIED),
            http_status=403,
            **kwargs,
        )


class ResourceNotFoundException(AppException):
    def __init__(self, message: str = '资源不存在', **kwargs: Any) -> None:
        super().__init__(
            message,
            code=BusinessCode.NOT_FOUND,
            error=kwargs.pop('error', ErrorCode.RESOURCE_NOT_FOUND),
            http_status=404,
            **kwargs,
        )


class ConflictException(AppException):
    def __init__(self, message: str = '资源冲突', **kwargs: Any) -> None:
        super().__init__(
            message,
            code=BusinessCode.CONFLICT,
            error=kwargs.pop('error', ErrorCode.DUPLICATE_RESOURCE),
            http_status=409,
            **kwargs,
        )


class ThreeRoleConflictException(AppException):
    def __init__(self, message: str = '三员账号权限互斥，不能同时兼任', **kwargs: Any) -> None:
        super().__init__(
            message,
            code=BusinessCode.CONFLICT,
            error=kwargs.pop('error', ErrorCode.THREE_ROLE_CONFLICT),
            http_status=409,
            **kwargs,
        )


class InvalidStatusException(AppException):
    def __init__(self, message: str = '当前状态不允许该操作', **kwargs: Any) -> None:
        super().__init__(
            message,
            code=BusinessCode.WORKFLOW_ERROR,
            error=kwargs.pop('error', ErrorCode.INVALID_STATUS),
            http_status=409,
            **kwargs,
        )


class WorkflowException(AppException):
    def __init__(self, message: str = '流程流转失败', **kwargs: Any) -> None:
        super().__init__(
            message,
            code=BusinessCode.WORKFLOW_ERROR,
            error=kwargs.pop('error', ErrorCode.WORKFLOW_CONFLICT),
            http_status=409,
            **kwargs,
        )


class ImportException(AppException):
    def __init__(self, message: str = '导入失败', **kwargs: Any) -> None:
        super().__init__(
            message,
            code=BusinessCode.IMPORT_ERROR,
            error=kwargs.pop('error', ErrorCode.IMPORT_FAILED),
            http_status=422,
            **kwargs,
        )


class LDAPException(AppException):
    def __init__(self, message: str = 'LDAP 操作失败', **kwargs: Any) -> None:
        super().__init__(
            message,
            code=BusinessCode.LDAP_ERROR,
            error=kwargs.pop('error', ErrorCode.LDAP_FAILED),
            http_status=502,
            **kwargs,
        )
