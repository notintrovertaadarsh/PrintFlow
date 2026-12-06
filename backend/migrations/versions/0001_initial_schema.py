"""Create PrintFlow tenant and printer foundation.

Revision ID: 0001_initial
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def enable_rls(table: str, column: str = "tenant_id") -> None:
    op.execute(sa.text("ALTER TABLE " + table + " ENABLE ROW LEVEL SECURITY"))
    op.execute(sa.text("ALTER TABLE " + table + " FORCE ROW LEVEL SECURITY"))
    policy = (
        "CREATE POLICY " + table + "_tenant_isolation ON " + table
        + " USING (" + column + " = NULLIF(current_setting($p$app.tenant_id$p$, true), $p$$p$)::uuid)"
        + " WITH CHECK (" + column + " = NULLIF(current_setting($p$app.tenant_id$p$, true), $p$$p$)::uuid)"
    )
    op.execute(sa.text(policy))


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("email", sa.String(320)),
        sa.Column("phone", sa.String(20)),
        sa.Column("full_name", sa.String(150)),
        sa.Column("password_hash", sa.Text()),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("email_verified_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("email IS NOT NULL OR phone IS NOT NULL", name="ck_users_contact_required"),
        sa.UniqueConstraint("email"),
        sa.UniqueConstraint("phone"),
    )
    op.create_table(
        "tenants",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("name", sa.String(180), nullable=False),
        sa.Column("slug", sa.String(100), nullable=False, unique=True),
        sa.Column("country_code", sa.String(2), nullable=False, server_default="IN"),
        sa.Column("currency", sa.String(3), nullable=False, server_default="INR"),
        sa.Column("timezone", sa.String(80), nullable=False, server_default="Asia/Kolkata"),
        sa.Column("status", sa.String(20), nullable=False, server_default="ACTIVE"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("status IN ('ACTIVE', 'SUSPENDED', 'CLOSED')", name="ck_tenants_status"),
    )
    op.create_table(
        "memberships",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", sa.Uuid(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", sa.String(30), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="ACTIVE"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("tenant_id", "user_id", name="uq_memberships_tenant_user"),
        sa.CheckConstraint("role IN ('OWNER', 'MANAGER', 'OPERATOR', 'ACCOUNTANT')", name="ck_memberships_role"),
        sa.CheckConstraint("status IN ('ACTIVE', 'INVITED', 'SUSPENDED')", name="ck_memberships_status"),
    )
    op.create_table(
        "branches",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", sa.Uuid(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("slug", sa.String(100), nullable=False),
        sa.Column("address", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("status", sa.String(20), nullable=False, server_default="ACTIVE"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("tenant_id", "slug", name="uq_branches_tenant_slug"),
        sa.UniqueConstraint("tenant_id", "id", name="uq_branches_tenant_id"),
        sa.CheckConstraint("status IN ('ACTIVE', 'SUSPENDED', 'CLOSED')", name="ck_branches_status"),
    )
    op.create_index("ix_branches_tenant_id", "branches", ["tenant_id"])
    op.create_table(
        "storefronts",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("branch_id", sa.Uuid(), nullable=False),
        sa.Column("public_slug", sa.String(120), nullable=False, unique=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["tenant_id", "branch_id"], ["branches.tenant_id", "branches.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("tenant_id", "id", name="uq_storefronts_tenant_id"),
    )
    op.create_table(
        "agents",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("branch_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("platform", sa.String(20), nullable=False, server_default="WINDOWS"),
        sa.Column("agent_version", sa.String(40)),
        sa.Column("status", sa.String(20), nullable=False, server_default="PENDING"),
        sa.Column("last_heartbeat_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["tenant_id", "branch_id"], ["branches.tenant_id", "branches.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("tenant_id", "id", name="uq_agents_tenant_id"),
        sa.CheckConstraint("platform IN ('WINDOWS', 'LINUX')", name="ck_agents_platform"),
        sa.CheckConstraint("status IN ('PENDING', 'ONLINE', 'OFFLINE', 'DISABLED', 'UPDATE_REQUIRED')", name="ck_agents_status"),
    )
    op.create_index("ix_agents_last_heartbeat", "agents", ["last_heartbeat_at"])
    op.create_table(
        "printers",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("branch_id", sa.Uuid(), nullable=False),
        sa.Column("agent_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("system_printer_name", sa.String(255), nullable=False),
        sa.Column("manufacturer", sa.String(100)),
        sa.Column("model", sa.String(150)),
        sa.Column("capabilities", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("status", sa.String(20), nullable=False, server_default="UNKNOWN"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["tenant_id", "branch_id"], ["branches.tenant_id", "branches.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["tenant_id", "agent_id"], ["agents.tenant_id", "agents.id"], ondelete="CASCADE"),
        sa.CheckConstraint("status IN ('ONLINE', 'OFFLINE', 'ERROR', 'UNKNOWN')", name="ck_printers_status"),
    )
    op.create_index("ix_printers_tenant_branch", "printers", ["tenant_id", "branch_id"])
    op.create_table(
        "audit_logs",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", sa.Uuid(), sa.ForeignKey("tenants.id", ondelete="SET NULL")),
        sa.Column("actor_user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("action", sa.String(120), nullable=False),
        sa.Column("resource_type", sa.String(80), nullable=False),
        sa.Column("resource_id", sa.Uuid()),
        sa.Column("metadata", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_audit_logs_tenant_created", "audit_logs", ["tenant_id", "created_at"])

    enable_rls("tenants", "id")
    for table in ("memberships", "branches", "storefronts", "agents", "printers", "audit_logs"):
        enable_rls(table)


def downgrade() -> None:
    for table in ("audit_logs", "printers", "agents", "storefronts", "branches", "memberships", "tenants"):
        op.execute(sa.text("DROP POLICY IF EXISTS " + table + "_tenant_isolation ON " + table))
        op.execute(sa.text("ALTER TABLE " + table + " DISABLE ROW LEVEL SECURITY"))
    op.drop_index("ix_audit_logs_tenant_created", table_name="audit_logs")
    op.drop_table("audit_logs")
    op.drop_index("ix_printers_tenant_branch", table_name="printers")
    op.drop_table("printers")
    op.drop_index("ix_agents_last_heartbeat", table_name="agents")
    op.drop_table("agents")
    op.drop_table("storefronts")
    op.drop_index("ix_branches_tenant_id", table_name="branches")
    op.drop_table("branches")
    op.drop_table("memberships")
    op.drop_table("tenants")
    op.drop_table("users")
