"""Write usage events without collecting chat contents or patient records."""
from uuid import UUID

from app.core.database import AsyncSessionLocal
from app.models.audit import AuditEvent


async def record(session_id: UUID, action: str, source: str, value: str | None = None,
                 *, session_factory=AsyncSessionLocal):
    async with session_factory() as db:
        db.add(AuditEvent(session_id=session_id, action=action, source=source, value=value))
        await db.commit()
