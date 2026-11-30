from sqlalchemy import select

from app.core.exceptions import ThreeRoleConflictException
from app.models.users import User
from app.services.rbac import assign_role, load_permission_context


async def test_current_user_contains_matrix_permissions(client):
    response = await client.get('/api/v1/auth/me')
    assert response.status_code == 200
    data = response.json()['data']
    assert data['username'] == 'security_admin'
    assert 'vuln:view' in data['permissions']
    assert 'assign' in data['operation_nodes']
    assert data['data_scope'] == 'all'


async def test_role_listing_requires_auth(client):
    response = await client.get('/api/v1/rbac/roles')
    assert response.status_code == 200
    codes = [item['code'] for item in response.json()['data']]
    assert {'sys_admin', 'security_admin', 'audit_admin', 'outsourcer'}.issubset(set(codes))


async def test_three_role_conflict(session_factory, admin_user):
    async with session_factory() as db:
        result = await db.execute(select(User).where(User.username == 'security_admin'))
        user = result.scalar_one()
        try:
            await assign_role(db, user.id, 'sys_admin')
            assert False, '三员互斥未生效'
        except ThreeRoleConflictException:
            assert True


async def test_permission_context_has_data_scope(session_factory, admin_user):
    async with session_factory() as db:
        result = await db.execute(select(User).where(User.id == admin_user))
        user = result.scalar_one()
        context = await load_permission_context(db, user)
        assert context.data_scope.value == 'all'
        assert 'security_admin' in context.role_codes
