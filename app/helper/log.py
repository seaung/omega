from __future__ import annotations

import json
import logging
from contextvars import ContextVar
from datetime import datetime, timezone
from typing import Any

from app.core.settings import settings

request_id_var: ContextVar[str] = ContextVar('request_id', default='-')
current_user_var: ContextVar[str] = ContextVar('current_user', default='-')
data_scope_var: ContextVar[str] = ContextVar('data_scope', default='-')

SENSITIVE_KEYS = {'password', 'token', 'authorization', 'secret', 'access_token', 'refresh_token'}


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            'ts': datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'request_id': request_id_var.get(),
            'user': current_user_var.get(),
            'data_scope': data_scope_var.get(),
        }
        if record.exc_info:
            payload['exc_info'] = self.formatException(record.exc_info)
        extra = getattr(record, 'extra', None)
        if isinstance(extra, dict):
            payload.update({k: v for k, v in extra.items() if k.lower() not in SENSITIVE_KEYS})
        return json.dumps(payload, ensure_ascii=False, default=str)


def configure_logging() -> None:
    root = logging.getLogger()
    if getattr(root, '_omega_configured', False):
        return
    root.setLevel(getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root.handlers.clear()
    root.addHandler(handler)
    root._omega_configured = True  # type: ignore[attr-defined]


def get_logger(name: str) -> logging.Logger:
    configure_logging()
    return logging.getLogger(name)


def mask_sensitive(values: dict[str, Any]) -> dict[str, Any]:
    return {
        key: '***' if key.lower() in SENSITIVE_KEYS else value
        for key, value in values.items()
    }
