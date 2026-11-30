from app.services import ldap as ldap_service
from app.services.seed import seed_rbac


class FakeEntry:
    entry_dn = 'uid=ldap01,ou=users,dc=example,dc=com'
    entry_attributes_as_dict = {
        'uid': ['ldap01'],
        'cn': ['LDAP 用户'],
        'mail': ['ldap01@example.com'],
        'memberOf': ['CN=security_operator,ou=groups,dc=example,dc=com'],
    }


async def test_ldap_sync_creates_user_and_role(session_factory, monkeypatch):
    monkeypatch.setattr(
        ldap_service,
        'search_users',
        lambda: [ldap_service._entry_to_user_data(FakeEntry())],
    )
    async with session_factory() as db:
        await seed_rbac(db)
        result = await ldap_service.sync_users(db)
        assert result.total == 1
        assert result.success == 1
        assert result.failed == 0

        from sqlalchemy import select
        from app.models.users import User

        user = (await db.execute(select(User).where(User.username == 'ldap01'))).scalar_one()
        assert user.nickname == 'LDAP 用户'
        assert user.ldap_dn == FakeEntry.entry_dn
