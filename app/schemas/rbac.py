from pydantic import BaseModel, ConfigDict, Field

from app.core.code import DataScope


class PermissionSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    type: str
    resource: str | None = None
    action: str | None = None


class RoleSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    description: str | None = None
    data_scope: DataScope
    is_system: bool
    is_three_role: bool
    three_role_code: str | None = None
    is_active: bool


class RoleCreate(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=100)
    description: str | None = None
    data_scope: DataScope = DataScope.ORG_SELF
    permission_codes: list[str] = Field(default_factory=list)
    operation_nodes: list[str] = Field(default_factory=list)
