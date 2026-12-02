"""Allocation API routes with human-in-the-loop approval."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.audited_route import AuditedRoute
from app.core.database import get_db
from app.repositories.simulation import AllocationRepository
from app.schemas.simulation import AllocationApproveRequest, AllocationResponse
from app.services.simulation_orchestrator import orchestrator

router = APIRouter(prefix="/allocations", tags=["allocations"], route_class=AuditedRoute)


@router.get("/recommendations", response_model=list[AllocationResponse])
async def get_recommendations():
    return orchestrator.get_recommendations()


@router.post("/{allocation_id}/approve", response_model=AllocationResponse)
async def approve_allocation(
    allocation_id: str,
    req: AllocationApproveRequest,
    db: AsyncSession = Depends(get_db),
):
    result = orchestrator.approve_allocation(allocation_id, req.approved)
    if not result:
        raise HTTPException(status_code=404, detail="Allocation not found")
    repo = AllocationRepository(db)
    await repo.update_status(allocation_id, result["status"])
    alloc = orchestrator.allocation_service._pending.get(allocation_id)
    if alloc:
        return AllocationResponse(
            id=alloc.id,
            patient_id=alloc.patient_id,
            resource_id=alloc.resource_id,
            resource_type=alloc.resource_type,
            score=alloc.score,
            status=alloc.status.value,
        )
    raise HTTPException(status_code=404, detail="Allocation not found")
