"""KPI API routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.audited_route import AuditedRoute
from app.core.database import get_db
from app.repositories.simulation import SimulationRepository
from app.schemas.simulation import KPIResponse
from app.services.kpi_service import KPIService
from app.services.simulation_orchestrator import orchestrator

router = APIRouter(prefix="/kpis", tags=["kpis"], route_class=AuditedRoute)


@router.get("/current", response_model=KPIResponse)
async def current_kpis():
    data = orchestrator.kpi_service.compute(orchestrator.state)
    return KPIResponse(**data)


@router.post("/snapshot")
async def save_snapshot(db: AsyncSession = Depends(get_db)):
    kpis = KPIService().snapshot(orchestrator.state)
    repo = SimulationRepository(db)
    snap = await repo.save_kpi_snapshot(kpis, orchestrator.state.clock.current_time)
    return {"id": snap.id, "simulation_time": snap.simulation_time}
