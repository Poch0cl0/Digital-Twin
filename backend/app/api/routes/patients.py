"""Patient API routes."""

from fastapi import APIRouter

from app.schemas.simulation import PatientResponse
from app.services.simulation_orchestrator import orchestrator

router = APIRouter(prefix="/patients", tags=["patients"])


@router.get("", response_model=list[PatientResponse])
async def list_patients():
    return orchestrator.get_patients()
