from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.api.api_v1 import api_router
from app.core.exceptions import AppException
from app.core.middleware import RequestContextMiddleware
from app.core.response import fail
from app.core.settings import settings
from app.database.db import close_db, init_db
from app.database.redis import redis_client_db
from app.helper.log import configure_logging, get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    configure_logging()
    await init_db()
    await redis_client_db.open()
    logger.info('application_started', extra={'extra': {'app': settings.APP_NAME}})
    try:
        yield
    finally:
        await redis_client_db.close()
        await close_db()
        logger.info('application_stopped')


def _request_id(request: Request) -> str | None:
    return getattr(request.state, 'request_id', None)


def create_app() -> FastAPI:
    app = FastAPI(title=settings.APP_NAME, version='1.0.0', lifespan=lifespan, debug=settings.APP_DEBUG)

    app.add_middleware(RequestContextMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=['*'],
        allow_headers=['*'],
    )
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.trusted_hosts)

    app.include_router(api_router)

    @app.exception_handler(AppException)
    async def handle_app_exception(request: Request, exc: AppException) -> JSONResponse:
        logger.warning(
            'business_exception',
            extra={'extra': {'error': exc.error, 'message': exc.message, 'path': request.url.path}},
        )
        return JSONResponse(
            status_code=exc.http_status,
            content=fail(exc.code, exc.message, exc.error, _request_id(request), exc.details),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content=fail(
                422,
                '请求参数校验失败',
                'validation_error',
                _request_id(request),
                exc.errors(),
            ),
        )

    @app.exception_handler(HTTPException)
    async def handle_http_exception(request: Request, exc: HTTPException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=fail(exc.status_code, str(exc.detail), 'http_error', _request_id(request)),
            headers=exc.headers,
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        logger.exception('unhandled_exception', extra={'extra': {'path': request.url.path}})
        return JSONResponse(
            status_code=500,
            content=fail(500, '服务内部错误', 'internal_error', _request_id(request)),
        )

    frontend_dist = Path(settings.FRONTEND_DIST)
    if frontend_dist.is_dir():
        app.mount('/', StaticFiles(directory=str(frontend_dist), html=True), name='frontend')

    return app
