"""Seed the read-only audit demonstration."""
from datetime import datetime, timedelta, timezone
from uuid import UUID

import sqlalchemy as sa
from alembic import op

revision = "003"
down_revision = "002"
branch_labels = None
depends_on = None

SESSION = UUID("59dd1e53-6b4c-4e68-8c8d-a6bffb744e15")
EVENTS = (
    ("visit", "web", "/"), ("theme", "web", "light"), ("language", "text", "en"),
    ("/simulation/start", "api", "200"), ("visit", "web", "/patients"),
    ("visit", "web", "/resources"), ("/kpis/snapshot", "api", "200"),
    ("chat", "text", None), ("/simulation/stop", "api", "200"),
    ("visit", "web", "/scenarios"), ("/simulation/monte-carlo", "api", "200"),
    ("monte_carlo", "streamlit", "surge_mce"), ("language", "voice", "es"),
    ("theme", "voice", "dark"), ("chat", "voice", None), ("visit", "web", "/audit"),
)

audit = sa.table(
    "audit_events", sa.column("session_id", sa.Uuid),
    sa.column("occurred_at", sa.DateTime(timezone=True)), sa.column("action", sa.String),
    sa.column("source", sa.String), sa.column("value", sa.String),
)


def upgrade():
    start = datetime.now(timezone.utc) - timedelta(minutes=2 * len(EVENTS))
    op.bulk_insert(audit, [
        dict(session_id=SESSION, occurred_at=start + timedelta(minutes=2 * index),
             action=action, source=source, value=value)
        for index, (action, source, value) in enumerate(EVENTS)
    ])


def downgrade():
    op.execute(audit.delete().where(audit.c.session_id == SESSION))
