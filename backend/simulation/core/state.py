"""Serializable simulation state for fork/reconcile/Monte Carlo."""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from enum import IntEnum
from typing import Any

from simulation.core.clock import SimulationClock
from simulation.core.domain import PatientRecord, ResourceUnit, StaffRecord
from simulation.core.rng import SimulationRNG


class OperationMode(IntEnum):
    DIGITAL_SHADOW = 0
    SYNCHRONISED_DT = 1
    EXPLORATORY_DT = 2


@dataclass
class SDState:
    patients_waiting: float = 0.0
    patients_in_treatment: float = 0.0
    icu_occupied: float = 0.0
    staff_available: float = 10.0
    saturation_index: float = 0.0
    avg_wait_time: float = 0.0
  # stocks for SD integrator
    stocks: dict[str, float] = field(default_factory=lambda: {
        "patients_waiting": 0.0,
        "patients_in_treatment": 0.0,
        "icu_occupied": 0.0,
        "staff_fatigue": 0.0,
    })

    def to_dict(self) -> dict[str, Any]:
        return {
            "patients_waiting": self.patients_waiting,
            "patients_in_treatment": self.patients_in_treatment,
            "icu_occupied": self.icu_occupied,
            "staff_available": self.staff_available,
            "saturation_index": self.saturation_index,
            "avg_wait_time": self.avg_wait_time,
            "stocks": dict(self.stocks),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SDState:
        return cls(
            patients_waiting=data.get("patients_waiting", 0.0),
            patients_in_treatment=data.get("patients_in_treatment", 0.0),
            icu_occupied=data.get("icu_occupied", 0.0),
            staff_available=data.get("staff_available", 10.0),
            saturation_index=data.get("saturation_index", 0.0),
            avg_wait_time=data.get("avg_wait_time", 0.0),
            stocks=dict(data.get("stocks", {})),
        )


@dataclass
class SimState:
    clock: SimulationClock = field(default_factory=SimulationClock)
    rng: SimulationRNG = field(default_factory=lambda: SimulationRNG(42))
    mode: OperationMode = OperationMode.DIGITAL_SHADOW
    patients: dict[str, PatientRecord] = field(default_factory=dict)
    staff: dict[str, StaffRecord] = field(default_factory=dict)
    resources: dict[str, ResourceUnit] = field(default_factory=dict)
    sd_state: SDState = field(default_factory=SDState)
    pending_arrivals: list[dict[str, Any]] = field(default_factory=list)
    completed_patient_ids: list[str] = field(default_factory=list)
    metrics_buffer: list[dict[str, Any]] = field(default_factory=list)
    scenario_id: str = "default_mce"
    is_running: bool = False

    def clone(self, rng_offset: int = 0) -> SimState:
        """Deep clone for sim_fork / Monte Carlo."""
        cloned = copy.deepcopy(self)
        cloned.rng = self.rng.fork(rng_offset)
        cloned.metrics_buffer = []
        return cloned

    def to_dict(self) -> dict[str, Any]:
        return {
            "clock": self.clock.to_dict(),
            "rng": self.rng.to_dict(),
            "mode": int(self.mode),
            "patients": {k: v.to_dict() for k, v in self.patients.items()},
            "staff": {k: v.to_dict() for k, v in self.staff.items()},
            "resources": {k: v.to_dict() for k, v in self.resources.items()},
            "sd_state": self.sd_state.to_dict(),
            "pending_arrivals": list(self.pending_arrivals),
            "completed_patient_ids": list(self.completed_patient_ids),
            "scenario_id": self.scenario_id,
            "is_running": self.is_running,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SimState:
        return cls(
            clock=SimulationClock.from_dict(data.get("clock", {})),
            rng=SimulationRNG.from_dict(data.get("rng", {"seed": 42})),
            mode=OperationMode(data.get("mode", 0)),
            patients={
                k: PatientRecord.from_dict(v) for k, v in data.get("patients", {}).items()
            },
            staff={k: StaffRecord.from_dict(v) for k, v in data.get("staff", {}).items()},
            resources={
                k: ResourceUnit.from_dict(v) for k, v in data.get("resources", {}).items()
            },
            sd_state=SDState.from_dict(data.get("sd_state", {})),
            pending_arrivals=list(data.get("pending_arrivals", [])),
            completed_patient_ids=list(data.get("completed_patient_ids", [])),
            scenario_id=data.get("scenario_id", "default_mce"),
            is_running=data.get("is_running", False),
        )

    def active_patient_count(self) -> int:
        terminal = {"discharge", "death"}
        return sum(1 for p in self.patients.values() if p.stage.value not in terminal)

    def count_by_stage(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for p in self.patients.values():
            counts[p.stage.value] = counts.get(p.stage.value, 0) + 1
        return counts
