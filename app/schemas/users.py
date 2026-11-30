from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.users import UserSource, UserStatus


class DepartmentSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    code: str
    parent_id: int | None = None
    path: str
    level: int
    sort: int
    is_active: bool


class DepartmentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    code: str = Field(min_length=1, max_length=50)
    parent_id: int | None = None
    sort: int = 0
    leader_id: int | None = None
    manager_ids: str | None = None


class UserSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    nickname: str
    email: str | None = None
    mobile: str | None = None
    department_id: int | None = None
    source: UserSource
    status: UserStatus
    last_login_at: datetime | None = None


class UserCreate(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    nickname: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=8, max_length=128)
    email: str | None = None
    mobile: str | None = None
    department_id: int | None = None
    role_codes: list[str] = Field(default_factory=list)


class UserUpdate(BaseModel):
    nickname: str | None = None
    email: str | None = None
    mobile: str | None = None
    department_id: int | None = None
    status: UserStatus | None = None
    role_codes: list[str] | None = None


class RoleAssignment(BaseModel):
    role_code: str
    scope_org_id: int | None = None
