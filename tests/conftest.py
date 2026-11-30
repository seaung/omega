import os

os.environ.setdefault('DB_TYPE', 'sqlite')
os.environ.setdefault('DB_NAME', ':memory:')
os.environ.setdefault('REDIS_ENABLED', 'false')
os.environ.setdefault('JWT_SECRET_KEY', 'omega-test-secret-key-at-least-32-bytes-long')

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app import create_app
from app.core.security import create_access_token, hash_password
from app.database.db import get_db
from app.models import Base
from app.models.users import User, UserSource, UserStatus
from app.services.rbac import assign_role
from app.services.seed import seed_all


@pytest_asyncio.fixture
async def session_factory():
    engine = create_async_engine(
        'sqlite+aiosqlite:///:memory:',
        echo=False,
        poolclass=StaticPool,
        connect_args={'check_same_thread': False},
    )
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    yield factory
    await engine.dispose()


@pytest_asyncio.fixture
async def admin_user(session_factory):
    async with session_factory() as db:
        await seed_all(db)
        user = User(
            username='security_admin',
            nickname='安全管理员',
            password_hash=hash_password('ChangeMe123!'),
            source=UserSource.LOCAL,
            status=UserStatus.ACTIVE,
        )
        db.add(user)
        await db.flush()
        await assign_role(db, user.id, 'security_admin')
        await db.commit()
        return user.id


@pytest_asyncio.fixture
async def client(session_factory, admin_user):
    app = create_app()

    async def override_get_db():
        async with session_factory() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    token = create_access_token('security_admin')
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url='http://test', headers={'Authorization': f'Bearer {token}'}
    ) as async_client:
        yield async_client
    app.dependency_overrides.clear()
