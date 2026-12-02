"""Add audit events for Digital Twin."""
import sqlalchemy as sa
from alembic import op

revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "audit_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("session_id", sa.Uuid(), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("action", sa.String(120), nullable=False),
        sa.Column("source", sa.String(16), nullable=False),
        sa.Column("value", sa.String(80)),
        if_not_exists=True,
    )
    op.create_index("ix_audit_session_event", "audit_events", ["session_id", "id"], if_not_exists=True)


def downgrade():
    op.drop_table("audit_events")
