from fastapi import APIRouter, Depends, Header
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_permission_context, require_permission
from app.core.code import PermissionCode
from app.core.permission import PermissionContext
from app.core.response import ok
from app.models.matrix import ManagementMatrix
from app.schemas.matrix import MatrixPreview, MatrixRuleCreate, MatrixRuleSchema
from app.services.matrix import get_matrix_rules, invalidate_matrix_cache

router = APIRouter(prefix='/matrix', tags=['matrix'])


@router.get('')
async def list_matrix(
    scene_code: str | None = None,
    db: AsyncSession = Depends(get_db),
    _: None = Depends(require_permission(PermissionCode.MATRIX_VIEW)),
) -> dict:
    statement = select(ManagementMatrix).order_by(ManagementMatrix.priority, ManagementMatrix.id)
    if scene_code:
        statement = statement.where(ManagementMatrix.scene_code == scene_code)
    result = await db.execute(statement)
    return ok([MatrixRuleSchema.model_validate(item).model_dump(mode='json') for item in result.scalars().all()])


@router.post('')
async def save_matrix_rule(
    payload: MatrixRuleCreate,
    db: AsyncSession = Depends(get_db),
    _: None = Depends(require_permission(PermissionCode.MATRIX_MANAGE)),
) -> dict:
    result = await db.execute(
        select(ManagementMatrix).where(
            ManagementMatrix.scene_code == payload.scene_code,
            ManagementMatrix.role_code == payload.role_code,
        )
    )
    rule = result.scalar_one_or_none()
    values = payload.model_dump()
    if rule is None:
        rule = ManagementMatrix(**values)
        db.add(rule)
    else:
        for key, value in values.items():
            setattr(rule, key, value)
    await db.commit()
    await invalidate_matrix_cache()
    return ok(MatrixRuleSchema.model_validate(rule).model_dump(mode='json'))


@router.get('/preview')
async def preview_matrix(
    scene_code: str | None = None,
    x_scene_code: str | None = Header(default=None, alias='x-scene-code'),
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
) -> dict:
    scene = scene_code or x_scene_code
    rules = await get_matrix_rules(db, context.role_codes, scene)
    preview: list[MatrixPreview] = []
    for rule in rules:
        preview.append(
            MatrixPreview(
                role_code=rule.role_code,
                function_codes=sorted(rule.function_codes),
                operation_nodes=sorted(rule.operation_nodes),
                data_scope=rule.data_scope,
            )
        )
    return ok([item.model_dump(mode='json') for item in preview])
