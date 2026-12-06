from sqlalchemy import text

from app.database.session import engine


def test_initial_migration_created_expected_tables() -> None:
    expected = {
        "users",
        "tenants",
        "memberships",
        "branches",
        "storefronts",
        "agents",
        "printers",
        "audit_logs",
    }
    with engine.connect() as connection:
        rows = connection.execute(
            text("SELECT tablename FROM pg_tables WHERE schemaname = 'public'")
        )
        actual = {row[0] for row in rows}
    assert expected.issubset(actual)


def test_tenant_row_security_policies_exist() -> None:
    expected = {
        "tenants_tenant_isolation",
        "memberships_tenant_isolation",
        "branches_tenant_isolation",
        "storefronts_tenant_isolation",
        "agents_tenant_isolation",
        "printers_tenant_isolation",
        "audit_logs_tenant_isolation",
    }
    with engine.connect() as connection:
        rows = connection.execute(
            text("SELECT policyname FROM pg_policies WHERE schemaname = 'public'")
        )
        actual = {row[0] for row in rows}
    assert expected.issubset(actual)
