"""Simulation API routes."""

from fastapi import APIRouter

from app.api.audited_route import AuditedRoute

from app.schemas.simulation import (
    MonteCarloRequest,
    MonteCarloResponse,
    PTSnapshotRequest,
    SimulationAdvanceRequest,
    SimulationStartRequest,
    SimulationStatusResponse,
)
from app.services.simulation_orchestrator import orchestrator

router = APIRouter(prefix="/simulation", tags=["simulation"], route_class=AuditedRoute)


@router.post("/start", response_model=SimulationStatusResponse)
async def start_simulation(req: SimulationStartRequest):
    result = await orchestrator.start(req.scenario_id, req.mode, req.seed)
    return SimulationStatusResponse(**result)


@router.post("/stop", response_model=SimulationStatusResponse)
async def stop_simulation():
    result = await orchestrator.stop()
    return SimulationStatusResponse(**result)


@router.get("/status", response_model=SimulationStatusResponse)
async def get_status():
    return SimulationStatusResponse(**orchestrator.get_status())


@router.post("/advance", response_model=SimulationStatusResponse)
async def advance_simulation(req: SimulationAdvanceRequest):
    result = await orchestrator.advance(req.delta, req.horizon)
    return SimulationStatusResponse(**result)


@router.post("/mode/{mode}", response_model=SimulationStatusResponse)
async def set_mode(mode: int):
    result = await orchestrator.set_mode(mode)
    return SimulationStatusResponse(**result)


@router.post("/observe", response_model=SimulationStatusResponse)
async def observe_pt(snapshot: PTSnapshotRequest):
    result = await orchestrator.observe_pt(snapshot.model_dump())
    return SimulationStatusResponse(**result)


@router.post("/monte-carlo", response_model=MonteCarloResponse)
async def run_monte_carlo(req: MonteCarloRequest):
    result = await orchestrator.run_monte_carlo(req.scenario_id, req.n_replications, req.horizon)
    return MonteCarloResponse(**result)
