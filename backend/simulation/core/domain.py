"""Simulation domain models: patients, resources, care stages, triage."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, IntEnum
from typing import Any


class CareStage(str, Enum):
    ARRIVAL = "arrival"
    TRIAGE = "triage"
    WAITING_BOX = "waiting_box"
    IMMEDIATE_RESUS = "immediate_resus"
    TREATMENT = "treatment"
    IMAGING = "imaging"
    SURGERY = "surgery"
    ICU = "icu"
    DISCHARGE = "discharge"
    DEATH = "death"


class StartTriage(str, Enum):
    RED = "red"
    YELLOW = "yellow"
    GREEN = "green"
    BLACK = "black"


class ESI(IntEnum):
    """Emergency Severity Index (1=most urgent)."""

    LEVEL_1 = 1
    LEVEL_2 = 2
    LEVEL_3 = 3
    LEVEL_4 = 4
    LEVEL_5 = 5


START_TO_ESI: dict[StartTriage, ESI] = {
    StartTriage.RED: ESI.LEVEL_1,
    StartTriage.YELLOW: ESI.LEVEL_2,
    StartTriage.GREEN: ESI.LEVEL_4,
    StartTriage.BLACK: ESI.LEVEL_5,
}


class ResourceFamily(str, Enum):
    HUMAN = "human"
    INFRASTRUCTURE = "infrastructure"
    EQUIPMENT = "equipment"
    LOGISTICS = "logistics"


class HumanRole(str, Enum):
    DOCTOR = "doctor"
    NURSE = "nurse"
    ADMIN = "admin"


class InfrastructureType(str, Enum):
    ED_BOX = "ed_box"
    ICU_BED = "icu_bed"
    OR_ROOM = "or_room"
    TRIAGE_STATION = "triage_station"


class EquipmentType(str, Enum):
    VENTILATOR = "ventilator"
    MONITOR = "monitor"
    IMAGING = "imaging"


class LogisticsType(str, Enum):
    MEDICATION = "medication"
    BLOOD = "blood"
    SUPPLIES = "supplies"


@dataclass
class PatientRecord:
    """Serializable patient state for SimState."""

    id: str
    arrival_time: float
    stage: CareStage = CareStage.ARRIVAL
    start_level: StartTriage = StartTriage.GREEN
    esi: int = 4
    injury_type: str = "trauma"
    severity: float = 0.5  # 0=stable, 1=critical
    deterioration_rate: float = 0.01
    wait_start: float | None = None
    triage_time: float | None = None
    treatment_start: float | None = None
    discharge_time: float | None = None
    death_time: float | None = None
    assigned_box: str | None = None
    assigned_staff: list[str] = field(default_factory=list)
    survival_probability: float = 0.9

    def update_severity(self, current_time: float, saturation_factor: float = 1.0) -> None:
        """Deteriorate while waiting without care."""
        if self.stage in (CareStage.DISCHARGE, CareStage.DEATH):
            return
        if self.stage in (CareStage.WAITING_BOX, CareStage.TRIAGE, CareStage.ARRIVAL):
            elapsed = current_time - (self.wait_start or self.arrival_time)
            self.severity = min(
                1.0,
                self.severity + self.deterioration_rate * elapsed * saturation_factor,
            )
            self.survival_probability = max(0.0, self.survival_probability - 0.002 * saturation_factor)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "arrival_time": self.arrival_time,
            "stage": self.stage.value,
            "start_level": self.start_level.value,
            "esi": self.esi,
            "injury_type": self.injury_type,
            "severity": self.severity,
            "deterioration_rate": self.deterioration_rate,
            "wait_start": self.wait_start,
            "triage_time": self.triage_time,
            "treatment_start": self.treatment_start,
            "discharge_time": self.discharge_time,
            "death_time": self.death_time,
            "assigned_box": self.assigned_box,
            "assigned_staff": list(self.assigned_staff),
            "survival_probability": self.survival_probability,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PatientRecord:
        return cls(
            id=data["id"],
            arrival_time=data["arrival_time"],
            stage=CareStage(data["stage"]),
            start_level=StartTriage(data["start_level"]),
            esi=data["esi"],
            injury_type=data.get("injury_type", "trauma"),
            severity=data.get("severity", 0.5),
            deterioration_rate=data.get("deterioration_rate", 0.01),
            wait_start=data.get("wait_start"),
            triage_time=data.get("triage_time"),
            treatment_start=data.get("treatment_start"),
            discharge_time=data.get("discharge_time"),
            death_time=data.get("death_time"),
            assigned_box=data.get("assigned_box"),
            assigned_staff=list(data.get("assigned_staff", [])),
            survival_probability=data.get("survival_probability", 0.9),
        )


@dataclass
class StaffRecord:
    id: str
    role: HumanRole
    available: bool = True
    fatigue: float = 0.0
    current_patient_id: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "role": self.role.value,
            "available": self.available,
            "fatigue": self.fatigue,
            "current_patient_id": self.current_patient_id,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> StaffRecord:
        return cls(
            id=data["id"],
            role=HumanRole(data["role"]),
            available=data.get("available", True),
            fatigue=data.get("fatigue", 0.0),
            current_patient_id=data.get("current_patient_id"),
        )


@dataclass
class ResourceUnit:
    id: str
    family: ResourceFamily
    resource_type: str
    capacity: int = 1
    in_use: int = 0
    location: str | None = None

    @property
    def utilization(self) -> float:
        return self.in_use / self.capacity if self.capacity > 0 else 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "family": self.family.value,
            "resource_type": self.resource_type,
            "capacity": self.capacity,
            "in_use": self.in_use,
            "location": self.location,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ResourceUnit:
        return cls(
            id=data["id"],
            family=ResourceFamily(data["family"]),
            resource_type=data["resource_type"],
            capacity=data.get("capacity", 1),
            in_use=data.get("in_use", 0),
            location=data.get("location"),
        )
