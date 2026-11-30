from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.code import VulnerabilityStatus
from app.models.audit import Notification
from app.models.vuln import Vulnerability
from app.tasks.celery_app import celery_app, run_async


async def _create_notification(
    db: AsyncSession,
    *,
    recipient_id: int,
    subject: str,
    content: str,
    related_type: str,
    related_id: int,
) -> Notification | None:
    existing = await db.execute(
        select(Notification).where(
            Notification.recipient_id == recipient_id,
            Notification.subject == subject,
            Notification.related_type == related_type,
            Notification.related_id == related_id,
        )
    )
    if existing.scalar_one_or_none():
        return None
    notification = Notification(
        recipient_id=recipient_id,
        channel='in_app',
        subject=subject,
        content=content,
        status='pending',
        related_type=related_type,
        related_id=related_id,
    )
    db.add(notification)
    await db.flush()
    return notification


@celery_app.task(name='app.tasks.notification_tasks.send_notification_task', bind=True, max_retries=3)
def send_notification_task(self, notification_id: int) -> dict:
    async def action(db: AsyncSession) -> dict:
        notification = await db.get(Notification, notification_id)
        if notification is None:
            return {'skipped': True}
        notification.status = 'sent'
        notification.sent_at = datetime.now(timezone.utc)
        await db.commit()
        return {'id': notification.id, 'status': notification.status}

    try:
        return run_async(action)
    except Exception as exc:
        raise self.retry(exc=exc, countdown=30)


@celery_app.task(name='app.tasks.notification_tasks.check_overdue_task')
def check_overdue_task() -> dict:
    async def action(db: AsyncSession) -> dict:
        now = datetime.now(timezone.utc)
        result = await db.execute(
            select(Vulnerability).where(
                Vulnerability.fix_deadline.is_not(None),
                Vulnerability.fix_deadline < now,
                Vulnerability.status.notin_(
                    [VulnerabilityStatus.CLOSED, VulnerabilityStatus.ARCHIVED]
                ),
            )
        )
        count = 0
        for vulnerability in result.scalars().all():
            if not vulnerability.assignee_id:
                continue
            subject = f'漏洞修复超时：{vulnerability.vuln_no}'
            notification = await _create_notification(
                db,
                recipient_id=vulnerability.assignee_id,
                subject=subject,
                content=f'漏洞 {vulnerability.title} 已超过修复期限，请尽快处理并更新状态。',
                related_type='vulnerability',
                related_id=vulnerability.id,
            )
            if notification:
                count += 1
        await db.commit()
        return {'checked': True, 'created': count}

    return run_async(action)
