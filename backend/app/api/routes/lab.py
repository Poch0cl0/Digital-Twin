"""Preferences, assistant and browser-scoped audit API."""
from datetime import datetime
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Header, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.models.audit import AuditEvent
from app.services.audit import record
from app.services.chat import assistant_reply

router = APIRouter(prefix="/lab", tags=["laboratory"])
PAGES = {"/", "/patients", "/resources", "/scenarios", "/audit"}


class Preference(BaseModel):
    action: Literal["visit", "theme", "language"]
    value: str


class ChatMessage(BaseModel):
    message: str = Field(min_length=1, max_length=500, pattern=r"\S")
    language: Literal["es", "en"]
    source: Literal["text", "voice"]


class AuditRow(BaseModel):
    id: int
    occurred_at: datetime
    action: str
    source: str
    value: str | None


@router.post("/preferences")
async def preference(data: Preference, x_session_id: UUID = Header()):
    allowed = {"visit": PAGES, "theme": {"dark", "light"}, "language": {"es", "en"}}
    if data.value not in allowed[data.action]:
        raise HTTPException(422, "Invalid preference")
    await record(x_session_id, data.action, "web", data.value)
    return {"ok": True}


@router.post("/chat")
async def chat(data: ChatMessage, x_session_id: UUID = Header()):
    result = await assistant_reply(data.message, data.language)
    action = result["action"]
    await record(x_session_id, action["type"] if action else "chat", data.source,
                 action["value"] if action else None)
    return result


@router.get("/audit", response_model=list[AuditRow])
async def audit(x_session_id: UUID = Header(), limit: int = Query(50, ge=1, le=100)):
    async with AsyncSessionLocal() as db:
        rows = await db.scalars(select(AuditEvent).where(AuditEvent.session_id == x_session_id)
                                .order_by(AuditEvent.id.desc()).limit(limit))
        return rows.all()
