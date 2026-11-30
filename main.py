import uvicorn

from app import create_app
from app.core.settings import settings


if __name__ == '__main__':
    uvicorn.run(
        create_app(),
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        log_level=settings.LOG_LEVEL.lower(),
    )
