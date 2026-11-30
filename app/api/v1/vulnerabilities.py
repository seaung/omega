from fastapi import APIRouter, Depends, File, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user, get_permission_context, require_permission
from app.core.code import PermissionCode
from app.core.permission import PermissionContext
from app.core.response import ok, paginated
from app.models.users import User
from app.schemas.vulnerabilities import AssignmentCreate, TransitionRequest, VulnerabilityCreate
from app.services.import_export import create_batch, save_upload
from app.services.vulnerability import (
    assign_vulnerability,
    create_vulnerability,
    export_vulnerabilities,
    get_vulnerability,
    import_vulnerabilities,
    list_assignments,
    list_transitions,
    list_vulnerabilities,
    transition_vulnerability,
    vulnerability_to_dict,
)

router = APIRouter(prefix='/vulnerabilities', tags=['vulnerabilities'])


@router.get('')
async def vulnerabilities(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=200),
    keyword: str | None = None,
    severity: str | None = None,
    status: str | None = None,
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.VULN_VIEW)),
) -> dict:
    items, total = await list_vulnerabilities(
        db, context, page=page, page_size=page_size, keyword=keyword, severity=severity, status=status
    )
    return paginated(items, total, page, page_size)


@router.post('')
async def create_vulnerability_endpoint(
    payload: VulnerabilityCreate,
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.VULN_VIEW)),
) -> dict:
    vulnerability = await create_vulnerability(
        db,
        context,
        vuln_no=payload.vuln_no,
        title=payload.title,
        severity=payload.severity,
        asset_id=payload.asset_id,
        description=payload.description,
        cve_id=payload.cve_id,
        cvss_score=payload.cvss_score,
        source=payload.source,
        assignee_id=payload.assignee_id,
        assignee_dept_id=payload.assignee_dept_id,
        fix_deadline=payload.fix_deadline,
    )
    await db.commit()
    return ok(vulnerability_to_dict(vulnerability, context))


@router.post('/import')
async def import_vulnerability_file(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    actor: User = Depends(get_current_user),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.VULN_IMPORT)),
) -> dict:
    content = await file.read()
    path, digest = save_upload(content, file.filename or 'vulnerabilities.csv')
    batch = await create_batch(
        db,
        batch_type='vulnerability',
        file_name=file.filename or 'vulnerabilities.csv',
        storage_path=str(path),
        idempotency_key=digest,
        operator_id=actor.id,
    )
    batch = await import_vulnerabilities(db, path, actor.id, batch, context)
    return ok(
        {
            'batch_id': batch.id,
            'status': batch.status,
            'total': batch.total_rows,
            'success': batch.success_rows,
            'failed': batch.failed_rows,
            'errors': batch.error_summary,
        }
    )


@router.get('/export')
async def export_vulnerability_file(
    fmt: str = Query(default='csv', pattern='^(csv|xlsx)$'),
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.VULN_EXPORT)),
) -> FileResponse:
    path = await export_vulnerabilities(db, context, fmt)
    return FileResponse(path, filename=path.name)


@router.get('/{vulnerability_id}')
async def vulnerability_detail(
    vulnerability_id: int,
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.VULN_VIEW)),
) -> dict:
    vulnerability = await get_vulnerability(db, context, vulnerability_id)
    return ok(vulnerability_to_dict(vulnerability, context))


@router.post('/{vulnerability_id}/transition')
async def transition(
    vulnerability_id: int,
    payload: TransitionRequest,
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.WORKFLOW_OPERATE)),
) -> dict:
    result = await transition_vulnerability(
        db,
        context,
        vulnerability_id=vulnerability_id,
        action=payload.action,
        comment=payload.comment,
        variables=payload.variables,
        assignee_id=payload.assignee_id,
    )
    await db.commit()
    return ok(result)


@router.post('/{vulnerability_id}/assign')
async def assign(
    vulnerability_id: int,
    payload: AssignmentCreate,
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.VULN_ASSIGN)),
) -> dict:
    assignment = await assign_vulnerability(
        db,
        context,
        vulnerability_id=vulnerability_id,
        assignee_id=payload.assignee_id,
        due_at=payload.due_at,
        note=payload.note,
    )
    await db.commit()
    return ok({'id': assignment.id, 'assignee_id': assignment.assignee_id})


@router.get('/{vulnerability_id}/assignments')
async def assignments(
    vulnerability_id: int,
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.VULN_VIEW)),
) -> dict:
    await get_vulnerability(db, context, vulnerability_id)
    items = await list_assignments(db, vulnerability_id)
    return ok(
        [
            {
                'id': item.id,
                'vulnerability_id': item.vulnerability_id,
                'assignee_id': item.assignee_id,
                'status': item.status.value if hasattr(item.status, 'value') else item.status,
                'due_at': item.due_at,
                'note': item.note,
            }
            for item in items
        ]
    )


@router.get('/{vulnerability_id}/history')
async def history(
    vulnerability_id: int,
    db: AsyncSession = Depends(get_db),
    context: PermissionContext = Depends(get_permission_context),
    _: None = Depends(require_permission(PermissionCode.VULN_VIEW)),
) -> dict:
    await get_vulnerability(db, context, vulnerability_id)
    return ok(await list_transitions(db, vulnerability_id))
