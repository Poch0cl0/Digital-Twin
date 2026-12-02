"""Write usage events without collecting chat contents or patient records."""
from uuid import UUID

from app.core.database import AsyncSessionLocal
from app.models.audit import AuditEvent

DEMO_SESSION = UUID("59dd1e53-6b4c-4e68-8c8d-a6bffb744e15")


async def record(session_id: UUID, action: str, source: str, value: str | None = None,
                 *, session_factory=AsyncSessionLocal):
    if session_id == DEMO_SESSION:
        return
    async with session_factory() as db:
        db.add(AuditEvent(session_id=session_id, action=action, source=source, value=value))
        await db.commit()
