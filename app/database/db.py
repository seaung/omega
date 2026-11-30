from __future__ import annotations

import asyncio
from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import URL, event
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from app.core.settings import settings
from app.helper.log import get_logger

logger = get_logger(__name__)

async_engine: AsyncEngine | None = None
async_db_session: async_sessionmaker[AsyncSession] | None = None
_engine_lock = asyncio.Lock()


def create_database_uri() -> URL:
    return settings.database_uri


def create_async_engine_and_session(url: str | URL | None = None) -> tuple[AsyncEngine, async_sessionmaker[AsyncSession]]:
    engine = create_async_engine(url or create_database_uri(), **settings.engine_options())
    if engine.dialect.name == 'sqlite':
        @event.listens_for(engine.sync_engine, 'connect')
        def _sqlite_pragmas(dbapi_connection, _connection_record) -> None:
            cursor = dbapi_connection.cursor()
            cursor.execute('PRAGMA foreign_keys=ON')
            cursor.close()

    session_factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        autoflush=False,
        expire_on_commit=False,
    )
    return engine, session_factory


async def init_db() -> None:
    global async_engine, async_db_session
    if async_db_session is not None:
        return
    async with _engine_lock:
        if async_db_session is not None:
            return
        engine, session_factory = create_async_engine_and_session()
        async_engine = engine
        async_db_session = session_factory
        logger.info('database_initialized', extra={'extra': {'dialect': engine.dialect.name}})


async def close_db() -> None:
    global async_engine, async_db_session
    engine = async_engine
    async_engine = None
    async_db_session = None
    if engine is not None:
        await engine.dispose()
        logger.info('database_closed')


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    if async_db_session is None:
        await init_db()
    assert async_db_session is not None
    async with async_db_session() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise


async def create_all() -> None:
    from app.models import Base  # local import avoids circular dependency during startup

    if async_engine is None:
        await init_db()
    assert async_engine is not None
    async with async_engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    logger.info('database_schema_ready')


CurrentSession = Annotated[AsyncSession, Depends(get_db)]

DATABASE_URI = create_database_uri()
