"""Greedy resource allocator with clinical priority scoring."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any
from uuid import uuid4

from simulation.core.domain import PatientRecord


class AllocationStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    APPLIED = "applied"


@dataclass
class ResourceDemand:
    patient_id: str
    resource_type: str
    priority_score: float
    quantity: int = 1


@dataclass
class Allocation:
    id: str
    patient_id: str
    resource_id: str
    resource_type: str
    score: float
    status: AllocationStatus = AllocationStatus.PENDING
    metadata: dict[str, Any] = field(default_factory=dict)


class ResourceAllocator:
    def score_patient(self, patient: PatientRecord, current_time: float) -> float:
        wait = current_time - (patient.wait_start or patient.arrival_time)
        return (
            patient.severity * 100
            + (6 - patient.esi) * 10
            + wait * 0.5
            + patient.survival_probability * 20
        )

    def allocate(
        self,
        demands: list[ResourceDemand],
        available_resources: dict[str, int],
    ) -> list[Allocation]:
        """Greedy allocation sorted by clinical priority."""
        sorted_demands = sorted(demands, key=lambda d: d.priority_score, reverse=True)
        allocations: list[Allocation] = []
        remaining = dict(available_resources)

        for demand in sorted_demands:
            if remaining.get(demand.resource_type, 0) >= demand.quantity:
                remaining[demand.resource_type] -= demand.quantity
                allocations.append(
                    Allocation(
                        id=str(uuid4()),
                        patient_id=demand.patient_id,
                        resource_id=f"{demand.resource_type}_{demand.patient_id}",
                        resource_type=demand.resource_type,
                        score=demand.priority_score,
                    )
                )
        return allocations

    def build_demands(
        self, patients: dict[str, PatientRecord], current_time: float
    ) -> list[ResourceDemand]:
        demands = []
        for p in patients.values():
            if p.stage.value in ("waiting_box", "triage", "treatment"):
                score = self.score_patient(p, current_time)
                resource = "ed_box" if p.stage.value == "waiting_box" else "doctor"
                demands.append(
                    ResourceDemand(
                        patient_id=p.id,
                        resource_type=resource,
                        priority_score=score,
                    )
                )
        return demands
