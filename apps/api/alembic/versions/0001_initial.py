"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-04-29
"""

from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "admin_users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_admin_users_email", "admin_users", ["email"], unique=True)
    op.create_table(
        "qr_links",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("token", sa.String(length=32), nullable=False),
        sa.Column("management_key_hash", sa.Text(), nullable=True),
        sa.Column("original_url", sa.Text(), nullable=False),
        sa.Column("normalized_url", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("style", sa.JSON(), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_qr_links_status_expires", "qr_links", ["status", "expires_at"])
    op.create_index("ix_qr_links_token", "qr_links", ["token"], unique=True)
    op.create_table(
        "qr_scan_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("qr_link_id", sa.Integer(), sa.ForeignKey("qr_links.id"), nullable=False),
        sa.Column("scanned_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ip_hash", sa.Text(), nullable=True),
        sa.Column("user_agent", sa.Text(), nullable=True),
        sa.Column("referer", sa.Text(), nullable=True),
    )
    op.create_index("ix_qr_scan_events_link_time", "qr_scan_events", ["qr_link_id", "scanned_at"])


def downgrade() -> None:
    op.drop_index("ix_qr_scan_events_link_time", table_name="qr_scan_events")
    op.drop_table("qr_scan_events")
    op.drop_index("ix_qr_links_token", table_name="qr_links")
    op.drop_index("ix_qr_links_status_expires", table_name="qr_links")
    op.drop_table("qr_links")
    op.drop_index("ix_admin_users_email", table_name="admin_users")
    op.drop_table("admin_users")

