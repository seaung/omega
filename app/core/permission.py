from dataclasses import dataclass, field

from app.core.code import DataScope


@dataclass(frozen=True)
class PermissionContext:
    user_id: int
    username: str
    role_codes: frozenset[str] = frozenset()
    role_ids: frozenset[int] = frozenset()
    function_codes: frozenset[str] = frozenset()
    operation_nodes: frozenset[str] = frozenset()
    org_ids: frozenset[int] = frozenset()
    asset_group_ids: frozenset[int] = frozenset()
    assigned_vulnerability_ids: frozenset[int] = frozenset()
    data_scope: DataScope = DataScope.ORG_SELF
    is_three_role: bool = False
    three_role_code: str | None = None
    scene_rules: tuple = field(default_factory=tuple)

    def can(self, code: str) -> bool:
        return code in self.function_codes

    def can_node(self, node: str) -> bool:
        return node in self.operation_nodes


@dataclass(frozen=True)
class MatrixRule:
    scene_code: str
    role_code: str
    function_codes: frozenset[str] = frozenset()
    data_scope: DataScope = DataScope.ORG_SELF
    operation_nodes: frozenset[str] = frozenset()
    org_ids: frozenset[int] = frozenset()
    asset_group_ids: frozenset[int] = frozenset()
    priority: int = 100


SCOPE_RESTRICTIVENESS = {
    DataScope.ALL: 0,
    DataScope.ORG_TREE: 1,
    DataScope.ORG_SELF: 2,
    DataScope.ASSET_GROUP: 3,
    DataScope.ASSIGNED_ONLY: 4,
}


def combine_scopes(scopes: list[DataScope]) -> DataScope:
    if not scopes:
        return DataScope.ORG_SELF
    return max(scopes, key=lambda scope: SCOPE_RESTRICTIVENESS.get(scope, 2))
