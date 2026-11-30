from app.core.code import VulnerabilitySeverity
from app.core.security import hash_password
from app.models.users import User, UserSource, UserStatus
from app.models.vuln import Vulnerability, VulnerabilityAssignment
from app.services.rbac import assign_role, load_permission_context
from app.services.vulnerability import create_vulnerability


async def test_outsourcer_only_sees_assigned_vulnerabilities(session_factory, admin_user):
    async with session_factory() as db:
        outsourcer = User(
            username='outsourcer01',
            nickname='外包工程师',
            password_hash=hash_password('ChangeMe123!'),
            source=UserSource.LOCAL,
            status=UserStatus.ACTIVE,
        )
        db.add(outsourcer)
        await db.flush()
        await assign_role(db, outsourcer.id, 'outsourcer')
        await db.commit()

        admin = await db.get(User, admin_user)
        from app.services.rbac import load_permission_context as load_context

        admin_context = await load_context(db, admin)
        visible = await create_vulnerability(
            db,
            admin_context,
            vuln_no='VULN-2026-0001',
            title='对外服务存在高危漏洞',
            severity=VulnerabilitySeverity.HIGH,
        )
        hidden = await create_vulnerability(
            db,
            admin_context,
            vuln_no='VULN-2026-0002',
            title='内网主机存在中危漏洞',
            severity=VulnerabilitySeverity.MEDIUM,
        )
        db.add(
            VulnerabilityAssignment(
                vulnerability_id=visible.id,
                assignee_id=outsourcer.id,
                assigned_by=admin_user,
                status='pending',
            )
        )
        await db.commit()

        context = await load_permission_context(db, outsourcer)
        assert context.data_scope.value == 'assigned_only'
        assert visible.id in context.assigned_vulnerability_ids
        assert hidden.id not in context.assigned_vulnerability_ids
        assert 'asset:view' not in context.function_codes
