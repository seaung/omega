from pydantic import BaseModel, ConfigDict, Field

from app.models.vuln import AssetType, Criticality


class AssetGroupSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    code: str
    parent_id: int | None = None
    path: str
    owner_dept_id: int | None = None
    owner_user_id: int | None = None
    is_active: bool


class AssetGroupCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    code: str = Field(min_length=1, max_length=50)
    parent_id: int | None = None
    owner_dept_id: int | None = None
    owner_user_id: int | None = None
    description: str | None = None


class AssetSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    asset_no: str
    asset_type: AssetType
    group_id: int | None = None
    owner_user_id: int | None = None
    owner_dept_id: int | None = None
    ip_address: str | None = None
    criticality: Criticality
    status: str


class AssetCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    asset_no: str = Field(min_length=1, max_length=64)
    asset_type: AssetType = AssetType.HOST
    group_id: int | None = None
    owner_user_id: int | None = None
    owner_dept_id: int | None = None
    ip_address: str | None = None
    hostname: str | None = None
    os: str | None = None
    application: str | None = None
    criticality: Criticality = Criticality.MEDIUM
    description: str | None = None
