from app.services.import_export import create_batch, import_users, read_rows
from app.services.seed import seed_rbac


async def test_read_csv_rows(tmp_path):
    path = tmp_path / 'users.csv'
    path.write_text('username,nickname,role_codes\nimported01,导入账号,security_operator\n', encoding='utf-8')
    rows = read_rows(path)
    assert rows == [{'username': 'imported01', 'nickname': '导入账号', 'role_codes': 'security_operator'}]


async def test_import_users_batch(session_factory, tmp_path):
    target = tmp_path / 'users.csv'
    target.write_text('username,nickname,role_codes\nimported02,批量账号,security_operator\n', encoding='utf-8')
    async with session_factory() as db:
        await seed_rbac(db)
        batch = await create_batch(
            db,
            batch_type='user',
            file_name='users.csv',
            storage_path=str(target),
            idempotency_key='test-users-002',
            operator_id=None,
        )
        batch = await import_users(db, target, 0, batch)
        assert batch.total_rows == 1
        assert batch.success_rows == 1
        assert batch.failed_rows == 0
