from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from typing import Any, TypeVar

from celery import Celery
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.settings import settings
from app.database.db import get_db, init_db

T = TypeVar('T')

celery_app = Celery(
    'omega',
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        'app.tasks.sync_tasks',
        'app.tasks.vulnerability_tasks',
        'app.tasks.notification_tasks',
        'app.tasks.report_tasks',
    ],
)

celery_app.conf.update(
    task_always_eager=settings.CELERY_TASK_ALWAYS_EAGER,
    task_eager_propagates=True,
    timezone=settings.CELERY_TIMEZONE,
    enable_utc=True,
    task_serializer='json',
    result_serializer='json',
    accept_content=['json'],
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    beat_schedule={
        'sync-ldap-every-30-minutes': {
            'task': 'app.tasks.sync_tasks.sync_ldap_task',
            'schedule': 1800.0,
        },
        'check-overdue-every-10-minutes': {
            'task': 'app.tasks.notification_tasks.check_overdue_task',
            'schedule': 600.0,
        },
        'compute-dashboard-every-5-minutes': {
            'task': 'app.tasks.report_tasks.compute_dashboard_task',
            'schedule': 300.0,
        },
    },
)


def run_async(action: Callable[[AsyncSession], Awaitable[T]]) -> T:
    async def wrapper() -> T:
        await init_db()
        async for db in get_db():
            return await action(db)
        raise RuntimeError('无法获取数据库会话')

    return asyncio.run(wrapper())
