from pydantic import BaseModel, ConfigDict, Field

from app.core.code import DataScope


class MatrixRuleSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    scene_code: str
    scene_name: str
    role_code: str
    function_codes: list[str] = Field(default_factory=list)
    data_scope: DataScope
    org_ids: list[int] = Field(default_factory=list)
    asset_group_ids: list[int] = Field(default_factory=list)
    operation_nodes: list[str] = Field(default_factory=list)
    priority: int
    is_active: bool


class MatrixRuleCreate(BaseModel):
    scene_code: str
    scene_name: str
    role_code: str
    function_codes: list[str] = Field(default_factory=list)
    data_scope: DataScope = DataScope.ORG_SELF
    org_ids: list[int] = Field(default_factory=list)
    asset_group_ids: list[int] = Field(default_factory=list)
    operation_nodes: list[str] = Field(default_factory=list)
    priority: int = 100
    description: str | None = None
    is_active: bool = True


class MatrixPreview(BaseModel):
    role_code: str
    function_codes: list[str] = Field(default_factory=list)
    operation_nodes: list[str] = Field(default_factory=list)
    data_scope: DataScope
