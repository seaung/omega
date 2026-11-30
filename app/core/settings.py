from functools import lru_cache
from pathlib import Path
from typing import Any

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

BASE_DIR = Path(__file__).resolve().parents[2]


class ConfigSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / '.env'),
        env_file_encoding='utf-8',
        case_sensitive=False,
        extra='ignore',
    )

    APP_NAME: str = 'Omega 漏洞管理运营平台'
    APP_HOST: str = '0.0.0.0'
    APP_PORT: int = 9331
    APP_DEBUG: bool = False
    LOG_LEVEL: str = 'INFO'

    DB_TYPE: str = 'sqlite'
    DB_USERNAME: str = 'postgres'
    DB_PASSWORD: str = 'postgres123456'
    DB_HOST: str = '127.0.0.1'
    DB_PORT: int = 5432
    DB_NAME: str = 'omega_db'
    DB_DRIVERNAME: str = 'sqlite+aiosqlite'
    DB_ECHO: bool = False
    DB_ECHO_POOL: bool = False
    DB_FUTURE: bool = True
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE: int = 3600
    DB_POOL_PRE_PING: bool = True
    DB_POOL_USE_LIFO: bool = True

    REDIS_URL: str = 'redis://127.0.0.1:6379/0'
    REDIS_CACHE_TTL: int = 300
    REDIS_ENABLED: bool = True

    JWT_SECRET_KEY: str = 'omega-dev-secret-change-me'
    JWT_ALGORITHM: str = 'HS256'
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 8
    PASSWORD_BCRYPT_ROUNDS: int = 12

    LDAP_ENABLED: bool = False
    LDAP_URL: str = 'ldap://127.0.0.1:389'
    LDAP_BIND_DN: str = ''
    LDAP_BIND_PASSWORD: str = ''
    LDAP_USER_BASE_DN: str = 'ou=users,dc=example,dc=com'
    LDAP_USER_OBJECT_CLASS: str = 'inetOrgPerson'
    LDAP_LOGIN_ATTRIBUTE: str = 'uid'
    LDAP_GROUP_BASE_DN: str = 'ou=groups,dc=example,dc=com'
    LDAP_ROLE_ATTRIBUTE: str = 'memberOf'
    LDAP_SYNC_PAGE_SIZE: int = 200
    LDAP_CONNECT_TIMEOUT: int = 10

    CELERY_BROKER_URL: str = 'redis://127.0.0.1:6379/1'
    CELERY_RESULT_BACKEND: str = 'redis://127.0.0.1:6379/2'
    CELERY_TASK_ALWAYS_EAGER: bool = False
    CELERY_TIMEZONE: str = 'Asia/Shanghai'

    CORS_ORIGINS: str = 'http://localhost:5173,http://127.0.0.1:5173'
    SESSION_COOKIE_NAME: str = 'omega_session'
    TRUSTED_HOSTS: str = '*'

    UPLOAD_DIR: str = str(BASE_DIR / 'var' / 'uploads')
    EXPORT_DIR: str = str(BASE_DIR / 'var' / 'exports')
    FRONTEND_DIST: str = str(BASE_DIR / 'frontend' / 'dist')
    BPMN_DIR: str = str(BASE_DIR / 'workflow' / 'bpmn')
    SEED_DIR: str = str(BASE_DIR / 'seed')
    AUDIT_LOG_FILE: str = str(BASE_DIR / 'var' / 'logs' / 'audit.log')

    @property
    def cors_origins(self) -> list[str]:
        return [item.strip() for item in self.CORS_ORIGINS.split(',') if item.strip()]

    @property
    def trusted_hosts(self) -> list[str]:
        return [item.strip() for item in self.TRUSTED_HOSTS.split(',') if item.strip()]

    @property
    def database_uri(self) -> URL:
        driver_by_type = {
            'sqlite': 'sqlite+aiosqlite',
            'postgres': 'postgresql+asyncpg',
            'postgresql': 'postgresql+asyncpg',
            'mysql': 'mysql+asyncmy',
        }
        drivername = driver_by_type.get(self.DB_TYPE.lower(), self.DB_DRIVERNAME)
        if drivername.startswith('sqlite'):
            return URL.create(drivername=drivername, database=self.DB_NAME)
        return URL.create(
            drivername=drivername,
            username=self.DB_USERNAME,
            password=self.DB_PASSWORD,
            host=self.DB_HOST,
            port=self.DB_PORT,
            database=self.DB_NAME,
        )

    def path(self, value: str) -> Path:
        path = Path(value)
        return path if path.is_absolute() else BASE_DIR / path

    def engine_options(self) -> dict[str, Any]:
        options: dict[str, Any] = {
            'echo': self.DB_ECHO,
            'echo_pool': self.DB_ECHO_POOL,
            'future': self.DB_FUTURE,
            'pool_pre_ping': self.DB_POOL_PRE_PING,
        }
        if not self.database_uri.get_backend_name() == 'sqlite':
            options.update(
                pool_size=self.DB_POOL_SIZE,
                max_overflow=self.DB_MAX_OVERFLOW,
                pool_timeout=self.DB_POOL_TIMEOUT,
                pool_recycle=self.DB_POOL_RECYCLE,
                pool_use_lifo=self.DB_POOL_USE_LIFO,
            )
        return options


@lru_cache
def get_settings() -> ConfigSettings:
    return ConfigSettings()


settings = get_settings()
