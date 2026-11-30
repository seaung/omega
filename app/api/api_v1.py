from fastapi import APIRouter

from app.api.v1 import assets, auth, import_export, matrix, rbac, reports, users, vulnerabilities, workflow
from app.core.response import ok

api_router = APIRouter(prefix='/api/v1')

api_router.include_router(auth.router)
api_router.include_router(rbac.router)
api_router.include_router(matrix.router)
api_router.include_router(users.router)
api_router.include_router(assets.router)
api_router.include_router(vulnerabilities.router)
api_router.include_router(workflow.router)
api_router.include_router(import_export.router)
api_router.include_router(reports.router)


@api_router.get('/health', tags=['system'])
async def health() -> dict:
    return ok({'status': 'ok', 'service': 'omega'})
