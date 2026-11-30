from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from app.core.security import hash_password
from app.core.settings import settings
from app.database.db import close_db, create_all, get_db, init_db
from app.helper.log import configure_logging
from app.models.users import User, UserSource, UserStatus
from app.services import ldap as ldap_service
from app.services.import_export import create_batch, ensure_dirs, import_users
from app.services.rbac import assign_role
from app.services.seed import seed_all


async def _with_db(action) -> None:
    configure_logging()
    await init_db()
    await create_all()
    try:
        async for db in get_db():
            await action(db)
    finally:
        await close_db()


async def _init_db(db) -> None:
    print('数据库表已就绪')


async def _seed(db) -> None:
    result = await seed_all(db)
    await db.commit()
    print(f"种子数据已写入: {result}")


async def _create_admin(db, args: argparse.Namespace) -> None:
    from sqlalchemy import select

    exists = await db.execute(select(User).where(User.username == args.username))
    if exists.scalar_one_or_none():
        print('账号已存在')
        return
    user = User(
        username=args.username,
        nickname=args.nickname or args.username,
        password_hash=hash_password(args.password),
        source=UserSource.LOCAL,
        status=UserStatus.ACTIVE,
    )
    db.add(user)
    await db.flush()
    for role_code in args.roles.split(','):
        if role_code.strip():
            await assign_role(db, user.id, role_code.strip())
    await db.commit()
    print(f'账号 {args.username} 已创建')


async def _sync_ldap(db) -> None:
    result = await ldap_service.sync_users(db)
    print(f'LDAP 同步完成: success={result.success} failed={result.failed}')


async def _import_users(db, args: argparse.Namespace) -> None:
    path = Path(args.file)
    if not path.exists():
        print('文件不存在')
        return
    batch = await create_batch(
        db,
        batch_type='user',
        file_name=path.name,
        storage_path=str(path),
        idempotency_key=f'cli:{path.name}:{path.stat().st_size}',
        operator_id=None,
    )
    batch = await import_users(db, path, None, batch)
    print(f'导入完成: total={batch.total_rows} success={batch.success_rows} failed={batch.failed_rows}')


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog='omega', description='Omega 漏洞管理运营平台命令行工具')
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('init-db', help='初始化数据库表')
    sub.add_parser('seed', help='写入 RBAC 与管理矩阵种子数据')

    create = sub.add_parser('create-admin', help='创建管理员账号')
    create.add_argument('--username', required=True)
    create.add_argument('--password', required=True)
    create.add_argument('--nickname')
    create.add_argument('--roles', default='security_admin', help='逗号分隔的角色编码')

    sub.add_parser('sync-ldap', help='从 LDAP 同步账号')

    import_parser = sub.add_parser('import-users', help='批量导入账号')
    import_parser.add_argument('--file', required=True)
    return parser


def main() -> None:
    ensure_dirs()
    args = build_parser().parse_args()
    if args.command == 'init-db':
        asyncio.run(_with_db(_init_db))
    elif args.command == 'seed':
        asyncio.run(_with_db(_seed))
    elif args.command == 'create-admin':
        asyncio.run(_with_db(lambda db: _create_admin(db, args)))
    elif args.command == 'sync-ldap':
        asyncio.run(_with_db(_sync_ldap))
    elif args.command == 'import-users':
        asyncio.run(_with_db(lambda db: _import_users(db, args)))


if __name__ == '__main__':
    main()
