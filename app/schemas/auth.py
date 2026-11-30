from pydantic import BaseModel, ConfigDict, Field

from app.core.code import DataScope


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)
    use_ldap: bool = False


class CurrentUser(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    nickname: str
    department_id: int | None = None
    roles: list[str] = Field(default_factory=list)
    permissions: list[str] = Field(default_factory=list)
    operation_nodes: list[str] = Field(default_factory=list)
    data_scope: DataScope = DataScope.ORG_SELF
    is_three_role: bool = False
    three_role_code: str | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = 'bearer'
    expires_in: int
    user: CurrentUser
