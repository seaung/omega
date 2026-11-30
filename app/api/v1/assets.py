from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_permission_context, require_permission
from app.core.code import PermissionCode
from app.core.permission import PermissionContext
from app.core.response import ok, paginated
from app.schemas.assets import AssetCreate, AssetGroupCreate, AssetGroupSchema, AssetSchema
from app.services.vulnerability.asset import (
    create_asset,
    create_asset_group,
    get_asset,
    list_asset_groups,
    list_assets,
)

router = APIRouter(prefix='/assets', tags=['assets'])


@router.get('/groups')
async def groups(
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.ASSET_VIEW)),
) -> dict:
    items = await list_asset_groups(db, context)
    return ok([AssetGroupSchema.model_validate(item).model_dump(mode='json') for item in items])


@router.post('/groups')
async def create_group(
    payload: AssetGroupCreate,
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.ASSET_MANAGE)),
) -> dict:
    group = await create_asset_group(
        db,
        context,
        name=payload.name,
        code=payload.code,
        parent_id=payload.parent_id,
        owner_dept_id=payload.owner_dept_id,
        owner_user_id=payload.owner_user_id,
        description=payload.description,
    )
    await db.commit()
    return ok(AssetGroupSchema.model_validate(group).model_dump(mode='json'))


@router.get('')
async def assets(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=200),
    keyword: str | None = None,
    group_id: int | None = None,
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.ASSET_VIEW)),
) -> dict:
    items, total = await list_assets(
        db, context, page=page, page_size=page_size, keyword=keyword, group_id=group_id
    )
    return paginated(
        [AssetSchema.model_validate(item).model_dump(mode='json') for item in items],
        total,
        page,
        page_size,
    )


@router.post('')
async def create_asset_endpoint(
    payload: AssetCreate,
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.ASSET_MANAGE)),
) -> dict:
    asset = await create_asset(
        db,
        context,
        name=payload.name,
        asset_no=payload.asset_no,
        asset_type=payload.asset_type,
        group_id=payload.group_id,
        owner_user_id=payload.owner_user_id,
        owner_dept_id=payload.owner_dept_id,
        ip_address=payload.ip_address,
        criticality=payload.criticality,
        description=payload.description,
    )
    await db.commit()
    return ok(AssetSchema.model_validate(asset).model_dump(mode='json'))


@router.get('/{asset_id}')
async def asset_detail(
    asset_id: int,
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.ASSET_VIEW)),
) -> dict:
    asset = await get_asset(db, context, asset_id)
    return ok(AssetSchema.model_validate(asset).model_dump(mode='json'))
