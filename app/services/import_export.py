from __future__ import annotations

import csv
import hashlib
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from openpyxl import Workbook, load_workbook
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.code import AuditAction
from app.core.exceptions import ImportException
from app.core.permission import PermissionContext
from app.core.security import hash_password
from app.core.settings import settings
from app.helper.log import get_logger
from app.models.audit import ImportBatch, ImportError
from app.models.users import User, UserSource, UserStatus
from app.services.audit import record_audit
from app.services.rbac import assign_role, get_org_subtree_ids

logger = get_logger(__name__)


def ensure_dirs() -> None:
    settings.path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    settings.path(settings.EXPORT_DIR).mkdir(parents=True, exist_ok=True)
    settings.path(settings.AUDIT_LOG_FILE).parent.mkdir(parents=True, exist_ok=True)


def save_upload(content: bytes, filename: str) -> tuple[Path, str]:
    ensure_dirs()
    suffix = Path(filename).suffix.lower() or '.csv'
    safe_name = f'{uuid.uuid4().hex}{suffix}'
    path = settings.path(settings.UPLOAD_DIR) / safe_name
    path.write_bytes(content)
    digest = hashlib.sha256(content).hexdigest()
    return path, digest


def read_rows(path: Path) -> list[dict[str, Any]]:
    if path.suffix.lower() == '.csv':
        with path.open('r', encoding='utf-8-sig', newline='') as handle:
            return [dict(row) for row in csv.DictReader(handle)]
    if path.suffix.lower() in {'.xlsx', '.xlsm'}:
        workbook = load_workbook(path, read_only=True, data_only=True)
        sheet = workbook.active
        rows = list(sheet.iter_rows(values_only=True))
        if not rows:
            return []
        headers = [str(item or '').strip() for item in rows[0]]
        return [dict(zip(headers, row)) for row in rows[1:] if any(value is not None for value in row)]
    raise ImportException('仅支持 CSV 与 XLSX 文件')


def write_rows(rows: Iterable[dict[str, Any]], headers: list[str], path: Path, fmt: str = 'csv') -> Path:
    ensure_dirs()
    rows = list(rows)
    if fmt == 'xlsx':
        workbook = Workbook()
        sheet = workbook.active
        sheet.append(headers)
        for row in rows:
            sheet.append([row.get(header) for header in headers])
        workbook.save(path)
        return path
    with path.open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=headers, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)
    return path


async def create_batch(
    db: AsyncSession,
    *,
    batch_type: str,
    file_name: str,
    storage_path: str,
    idempotency_key: str,
    operator_id: int | None,
) -> ImportBatch:
    existing = await db.execute(select(ImportBatch).where(ImportBatch.idempotency_key == idempotency_key))
    batch = existing.scalar_one_or_none()
    if batch and batch.status == 'success':
        return batch
    if batch is None:
        batch = ImportBatch(
            batch_type=batch_type,
            file_name=file_name,
            storage_path=storage_path,
            idempotency_key=idempotency_key,
            status='running',
            operator_id=operator_id,
            started_at=datetime.now(timezone.utc),
        )
        db.add(batch)
        await db.flush()
    else:
        batch.status = 'running'
        batch.success_rows = 0
        batch.failed_rows = 0
    return batch


async def finish_batch(
    db: AsyncSession,
    batch: ImportBatch,
    *,
    total: int,
    success: int,
    failed: int,
    errors: list[dict[str, Any]],
) -> None:
    batch.total_rows = total
    batch.success_rows = success
    batch.failed_rows = failed
    batch.status = 'success' if failed == 0 else 'partial'
    batch.finished_at = datetime.now(timezone.utc)
    batch.error_summary = {'errors': errors[:20]}
    for error in errors:
        db.add(
            ImportError(
                batch_id=batch.id,
                row_number=int(error.get('row', 0)),
                raw_data=error.get('row_data'),
                error_message=str(error.get('error', '')),
            )
        )
    await db.flush()


async def import_users(db: AsyncSession, path: Path, operator_id: int | None, batch: ImportBatch) -> ImportBatch:
    rows = read_rows(path)
    errors: list[dict[str, Any]] = []
    success = 0
    for index, row in enumerate(rows, start=2):
        try:
            username = str(row.get('username') or '').strip()
            if not username:
                raise ValueError('username 不能为空')
            result = await db.execute(select(User).where(User.username == username))
            user = result.scalar_one_or_none()
            if user is None:
                user = User(
                    username=username,
                    nickname=str(row.get('nickname') or username),
                    password_hash=hash_password(str(row.get('password') or 'ChangeMe123!')),
                    email=str(row.get('email')) if row.get('email') else None,
                    mobile=str(row.get('mobile')) if row.get('mobile') else None,
                    source=UserSource.IMPORT,
                    status=UserStatus.ACTIVE,
                )
                db.add(user)
                await db.flush()
            else:
                user.nickname = str(row.get('nickname') or user.nickname)
                user.email = str(row.get('email') or user.email) if row.get('email') else user.email
            role_codes = [
                code.strip()
                for code in str(row.get('role_codes') or '').split(',')
                if code.strip()
            ]
            for role_code in role_codes:
                await assign_role(db, user.id, role_code, granted_by=operator_id)
            success += 1
        except Exception as exc:
            errors.append({'row': index, 'row_data': row, 'error': str(exc)})
            logger.warning('user_import_row_failed', extra={'extra': {'row': index, 'error': str(exc)}})

    await finish_batch(db, batch, total=len(rows), success=success, failed=len(errors), errors=errors)
    await record_audit(
        db,
        action=AuditAction.IMPORT,
        resource_type='user',
        actor_id=operator_id,
        resource_name=batch.file_name,
        after={'total': len(rows), 'success': success, 'failed': len(errors)},
    )
    await db.commit()
    return batch


async def export_users(db: AsyncSession, context: PermissionContext, fmt: str = 'csv') -> Path:
    statement = select(User)
    if context.data_scope != 'all':
        org_ids = await get_org_subtree_ids(db, context.org_ids)
        statement = statement.where(User.department_id.in_(org_ids))
    result = await db.execute(statement.order_by(User.id))
    rows = [
        {
            'id': user.id,
            'username': user.username,
            'nickname': user.nickname,
            'email': user.email,
            'mobile': user.mobile,
            'department_id': user.department_id,
            'source': user.source.value if hasattr(user.source, 'value') else user.source,
            'status': user.status.value if hasattr(user.status, 'value') else user.status,
        }
        for user in result.scalars().all()
    ]
    headers = ['id', 'username', 'nickname', 'email', 'mobile', 'department_id', 'source', 'status']
    filename = f'users_{datetime.now().strftime("%Y%m%d%H%M%S")}.{fmt}'
    return write_rows(rows, headers, settings.path(settings.EXPORT_DIR) / filename, fmt)
