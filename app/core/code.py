from enum import Enum, IntEnum


class StatusEnum(IntEnum):
    State = 0
    Code = 1


class BusinessCode(IntEnum):
    SUCCESS = 0
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    NOT_FOUND = 404
    CONFLICT = 409
    VALIDATION_ERROR = 422
    RATE_LIMITED = 429
    INTERNAL_ERROR = 500
    WORKFLOW_ERROR = 600
    IMPORT_ERROR = 700
    LDAP_ERROR = 800


class ErrorCode(str, Enum):
    PERMISSION_DENIED = 'permission_denied'
    DATA_SCOPE_DENIED = 'data_scope_denied'
    OPERATION_NODE_DENIED = 'operation_node_denied'
    RESOURCE_NOT_FOUND = 'resource_not_found'
    DUPLICATE_RESOURCE = 'duplicate_resource'
    INVALID_CREDENTIALS = 'invalid_credentials'
    THREE_ROLE_CONFLICT = 'three_role_conflict'
    INVALID_STATUS = 'invalid_status'
    IMPORT_FAILED = 'import_failed'
    LDAP_FAILED = 'ldap_failed'
    WORKFLOW_CONFLICT = 'workflow_conflict'


class PermissionCode(str, Enum):
    USER_VIEW = 'user:view'
    USER_CREATE = 'user:create'
    USER_UPDATE = 'user:update'
    USER_DELETE = 'user:delete'
    USER_IMPORT = 'user:import'
    USER_EXPORT = 'user:export'
    ORG_VIEW = 'org:view'
    ORG_MANAGE = 'org:manage'
    ROLE_VIEW = 'role:view'
    ROLE_MANAGE = 'role:manage'
    MATRIX_VIEW = 'matrix:view'
    MATRIX_MANAGE = 'matrix:manage'
    ASSET_VIEW = 'asset:view'
    ASSET_MANAGE = 'asset:manage'
    VULN_VIEW = 'vuln:view'
    VULN_ASSIGN = 'vuln:assign'
    VULN_CONFIRM = 'vuln:confirm'
    VULN_FIX = 'vuln:fix'
    VULN_RETEST = 'vuln:retest'
    VULN_CLOSE = 'vuln:close'
    VULN_IMPORT = 'vuln:import'
    VULN_EXPORT = 'vuln:export'
    WORKFLOW_VIEW = 'workflow:view'
    WORKFLOW_OPERATE = 'workflow:operate'
    REPORT_VIEW = 'report:view'
    AUDIT_VIEW = 'audit:view'
    SYSTEM_CONFIG = 'system:config'


class ThreeRoleCode(str, Enum):
    SYS_ADMIN = 'sys_admin'
    SECURITY_ADMIN = 'security_admin'
    AUDIT_ADMIN = 'audit_admin'


class DataScope(str, Enum):
    ALL = 'all'
    ORG_TREE = 'org_tree'
    ORG_SELF = 'org_self'
    ASSET_GROUP = 'asset_group'
    ASSIGNED_ONLY = 'assigned_only'


class OperationNode(str, Enum):
    DISCOVER = 'discover'
    TRIAGE = 'triage'
    ASSIGN = 'assign'
    CONFIRM = 'confirm'
    FIX = 'fix'
    RETEST = 'retest'
    CLOSE = 'close'
    ARCHIVE = 'archive'


class VulnerabilityStatus(str, Enum):
    DISCOVERED = 'discovered'
    TRIAGED = 'triaged'
    ASSIGNED = 'assigned'
    CONFIRMED = 'confirmed'
    FIXING = 'fixing'
    FIXED = 'fixed'
    RETESTING = 'retesting'
    CLOSED = 'closed'
    ARCHIVED = 'archived'
    REJECTED = 'rejected'


class VulnerabilitySeverity(str, Enum):
    INFO = 'info'
    LOW = 'low'
    MEDIUM = 'medium'
    HIGH = 'high'
    CRITICAL = 'critical'


class AuditAction(str, Enum):
    LOGIN = 'login'
    LOGOUT = 'logout'
    CREATE = 'create'
    UPDATE = 'update'
    DELETE = 'delete'
    ASSIGN = 'assign'
    TRANSITION = 'transition'
    IMPORT = 'import'
    EXPORT = 'export'
    SYNC = 'sync'
    CONFIG = 'config'
    DENIED = 'denied'
