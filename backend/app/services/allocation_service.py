"""Resource allocation service with human-in-the-loop."""

from __future__ import annotations

from simulation.resources.allocator import Allocation, AllocationStatus, ResourceAllocator
from simulation.core.state import SimState


class AllocationService:
    def __init__(self) -> None:
        self.allocator = ResourceAllocator()
        self._pending: dict[str, Allocation] = {}

    def generate_recommendations(self, state: SimState) -> list[Allocation]:
        demands = self.allocator.build_demands(state.patients, state.clock.current_time)
        available = {
            "ed_box": sum(1 for r in state.resources.values() if r.resource_type == "ed_box"),
            "doctor": sum(1 for s in state.staff.values() if s.role.value == "doctor" and s.available),
            "icu_bed": sum(1 for r in state.resources.values() if r.resource_type == "icu_bed"),
        }
        allocations = self.allocator.allocate(demands, available)
        for alloc in allocations:
            self._pending[alloc.id] = alloc
        return allocations

    def approve(self, allocation_id: str, approved: bool = True) -> Allocation | None:
        alloc = self._pending.get(allocation_id)
        if not alloc:
            return None
        alloc.status = AllocationStatus.APPROVED if approved else AllocationStatus.REJECTED
        return alloc

    def apply_approved(self, state: SimState) -> list[Allocation]:
        applied = []
        for alloc in self._pending.values():
            if alloc.status == AllocationStatus.APPROVED:
                alloc.status = AllocationStatus.APPLIED
                patient = state.patients.get(alloc.patient_id)
                if patient and alloc.resource_type == "ed_box":
                    patient.assigned_box = alloc.resource_id
                applied.append(alloc)
        return applied

    def list_pending(self) -> list[Allocation]:
        return [a for a in self._pending.values() if a.status == AllocationStatus.PENDING]
