from app.core.code import OperationNode, PermissionCode, VulnerabilityStatus

NODE_TO_STATUS: dict[str, VulnerabilityStatus] = {
    OperationNode.DISCOVER.value: VulnerabilityStatus.DISCOVERED,
    OperationNode.TRIAGE.value: VulnerabilityStatus.TRIAGED,
    OperationNode.ASSIGN.value: VulnerabilityStatus.ASSIGNED,
    OperationNode.CONFIRM.value: VulnerabilityStatus.CONFIRMED,
    OperationNode.FIX.value: VulnerabilityStatus.FIXING,
    OperationNode.RETEST.value: VulnerabilityStatus.RETESTING,
    OperationNode.CLOSE.value: VulnerabilityStatus.CLOSED,
    OperationNode.ARCHIVE.value: VulnerabilityStatus.ARCHIVED,
}

NODE_TO_PERMISSION: dict[str, str] = {
    OperationNode.TRIAGE.value: PermissionCode.VULN_ASSIGN,
    OperationNode.ASSIGN.value: PermissionCode.VULN_ASSIGN,
    OperationNode.CONFIRM.value: PermissionCode.VULN_CONFIRM,
    OperationNode.FIX.value: PermissionCode.VULN_FIX,
    OperationNode.RETEST.value: PermissionCode.VULN_RETEST,
    OperationNode.CLOSE.value: PermissionCode.VULN_CLOSE,
    OperationNode.ARCHIVE.value: PermissionCode.VULN_CLOSE,
}

ALLOWED_TRANSITIONS: dict[VulnerabilityStatus, set[VulnerabilityStatus]] = {
    VulnerabilityStatus.DISCOVERED: {VulnerabilityStatus.TRIAGED, VulnerabilityStatus.REJECTED},
    VulnerabilityStatus.TRIAGED: {VulnerabilityStatus.ASSIGNED, VulnerabilityStatus.REJECTED},
    VulnerabilityStatus.ASSIGNED: {VulnerabilityStatus.CONFIRMED, VulnerabilityStatus.REJECTED},
    VulnerabilityStatus.CONFIRMED: {VulnerabilityStatus.FIXING},
    VulnerabilityStatus.FIXING: {VulnerabilityStatus.FIXED},
    VulnerabilityStatus.FIXED: {VulnerabilityStatus.RETESTING},
    VulnerabilityStatus.RETESTING: {VulnerabilityStatus.CLOSED, VulnerabilityStatus.FIXING},
    VulnerabilityStatus.CLOSED: {VulnerabilityStatus.ARCHIVED},
    VulnerabilityStatus.ARCHIVED: set(),
    VulnerabilityStatus.REJECTED: set(),
}

NEXT_NODE: dict[str, str] = {
    OperationNode.DISCOVER.value: OperationNode.TRIAGE.value,
    OperationNode.TRIAGE.value: OperationNode.ASSIGN.value,
    OperationNode.ASSIGN.value: OperationNode.CONFIRM.value,
    OperationNode.CONFIRM.value: OperationNode.FIX.value,
    OperationNode.FIX.value: OperationNode.RETEST.value,
    OperationNode.RETEST.value: OperationNode.CLOSE.value,
    OperationNode.CLOSE.value: OperationNode.ARCHIVE.value,
    OperationNode.ARCHIVE.value: '',
}
