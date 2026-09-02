"""Pydantic schemas for API."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class KPIResponse(BaseModel):
    waiting_time: float = 0.0
    length_of_stay: float = 0.0
    icu_occupancy_rate: float = 0.0
    time_to_triage: float = 0.0
    resource_utilization: float = 0.0
    adjusted_mortality_rate: float = 0.0
    saturation_index: float = 0.0
    active_patients: int = 0
    simulation_time: float = 0.0


class SimulationStartRequest(BaseModel):
    scenario_id: str = "default_mce"
    mode: int = Field(0, ge=0, le=2)
    seed: int | None = None


class SimulationAdvanceRequest(BaseModel):
    delta: float = Field(1.0, gt=0)
    horizon: float | None = None
    speed: float = 1.0


class SimulationStatusResponse(BaseModel):
    mode: int
    is_running: bool
    simulation_time: float
    scenario_id: str
    active_patients: int
    kpis: KPIResponse


class PatientResponse(BaseModel):
    id: str
    stage: str
    start_level: str
    esi: int
    severity: float
    arrival_time: float
    survival_probability: float
    assigned_box: str | None = None


class ResourceResponse(BaseModel):
    id: str
    family: str
    resource_type: str
    capacity: int = 1
    in_use: int = 0
    utilization: float = 0.0
    location: str | None = None


class ScenarioResponse(BaseModel):
    id: str
    name: str
    description: str | None = None


class MonteCarloRequest(BaseModel):
    scenario_id: str = "default_mce"
    n_replications: int = Field(100, ge=1, le=500)
    horizon: float = Field(120.0, gt=0)


class MonteCarloResponse(BaseModel):
    replications: int
    kpis: dict[str, Any]


class AllocationResponse(BaseModel):
    id: str
    patient_id: str
    resource_id: str
    resource_type: str
    score: float
    status: str


class AllocationApproveRequest(BaseModel):
  approved: bool = True


class PTSnapshotRequest(BaseModel):
    timestamp: float = 0.0
    patients: list[dict[str, Any]] = Field(default_factory=list)
    resources: dict[str, Any] = Field(default_factory=dict)
    saturation_index: float = 0.0


class WebSocketMessage(BaseModel):
    type: str
    payload: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime | None = None
