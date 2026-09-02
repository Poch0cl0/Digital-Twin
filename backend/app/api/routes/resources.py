"""Resource API routes."""

from fastapi import APIRouter

from app.schemas.simulation import ResourceResponse
from app.services.simulation_orchestrator import orchestrator

router = APIRouter(prefix="/resources", tags=["resources"])


@router.get("", response_model=list[ResourceResponse])
async def list_resources():
    return orchestrator.get_resources()
