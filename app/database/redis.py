from __future__ import annotations

from urllib.parse import unquote, urlparse

from redis.asyncio import Redis

from app.core.settings import settings
from app.helper.log import get_logger

logger = get_logger(__name__)


class RedisClientDB(Redis):
    def __init__(self, url: str | None = None) -> None:
        parsed = urlparse(url or settings.REDIS_URL)
        kwargs: dict = {
            'host': parsed.hostname or '127.0.0.1',
            'port': parsed.port or 6379,
            'db': int((parsed.path or '/0').lstrip('/') or 0),
            'decode_responses': True,
            'socket_connect_timeout': settings.LDAP_CONNECT_TIMEOUT,
        }
        if parsed.password:
            kwargs['password'] = unquote(parsed.password)
        super().__init__(**kwargs)

    async def open(self) -> bool:
        if not settings.REDIS_ENABLED:
            logger.info('redis_disabled')
            return False
        try:
            await self.ping()
            logger.info('redis_connected', extra={'extra': {'db': self.connection_pool.connection_kwargs.get('db')}})
            return True
        except Exception as exc:
            logger.warning('redis_unavailable', extra={'extra': {'error': str(exc)}})
            return False

    async def close(self) -> None:
        await self.aclose()
        logger.info('redis_closed')


redis_client_db: RedisClientDB = RedisClientDB()
