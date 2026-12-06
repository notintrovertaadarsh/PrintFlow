from app.database.base import Base
from app import models


def test_phase_zero_tenant_tables_are_registered() -> None:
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
    assert expected.issubset(Base.metadata.tables.keys())


def test_tenant_owned_tables_include_tenant_id() -> None:
    tenant_tables = ("memberships", "branches", "storefronts", "agents", "printers", "audit_logs")
    for table_name in tenant_tables:
        assert "tenant_id" in Base.metadata.tables[table_name].c
    assert models.Tenant.__tablename__ == "tenants"
