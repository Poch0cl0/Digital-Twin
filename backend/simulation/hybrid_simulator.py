"""Hybrid ABS+SD simulator built on SimPy."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import simpy
import yaml

from simulation.agents.admin_staff import AdminStaffAgent
from simulation.agents.doctor_agent import DoctorAgent
from simulation.agents.nurse_agent import NurseAgent
from simulation.agents.patient_agent import PatientAgent
from simulation.core.domain import (
    HumanRole,
    InfrastructureType,
    PatientRecord,
    ResourceFamily,
    ResourceUnit,
    StaffRecord,
)
from simulation.core.event_bus import EventBus
from simulation.core.rng import SimulationRNG
from simulation.core.state import OperationMode, SimState
from simulation.coupling import CouplingBridge
from simulation.data_feeder import DataFeeder
from simulation.resources.pool import ResourcePools


class HybridSimulator:
    def __init__(
        self,
        state: SimState | None = None,
        config_path: str | Path | None = None,
        params: dict | None = None,
    ) -> None:
        self.state = state or SimState()
        self.rng = self.state.rng
        self.event_bus = EventBus()
        self.params = params or {}
        self.config = self._load_config(config_path)
        self.params = {**self.config.get("simulation", {}), **self.params}
        self.env = simpy.Environment(initial_time=self.state.clock.current_time)
        self.pools = ResourcePools(self.env, self.config)
        self.coupling = CouplingBridge(self.params)
        self.data_feeder = DataFeeder()
        self._processes: list[simpy.events.Process] = []
        self._arrival_index = 0
        self._agents_started = False

    def _load_config(self, config_path: str | Path | None) -> dict:
        if config_path is None:
            return {
                "staff": {"doctors": 4, "nurses": 8, "admins": 2},
                "infrastructure": {"ed_boxes": 8, "icu_beds": 4, "or_rooms": 2, "triage_stations": 2},
                "equipment": {"ventilators": 6, "monitors": 12, "imaging": 2},
                "simulation": {},
            }
        with open(config_path, encoding="utf-8") as f:
            return yaml.safe_load(f)

    def initialize_resources(self) -> None:
        cfg = self.config
        for i in range(cfg.get("staff", {}).get("doctors", 4)):
            sid = f"DOC{i+1}"
            self.state.staff[sid] = StaffRecord(id=sid, role=HumanRole.DOCTOR)
        for i in range(cfg.get("staff", {}).get("nurses", 8)):
            sid = f"NUR{i+1}"
            self.state.staff[sid] = StaffRecord(id=sid, role=HumanRole.NURSE)
        for i in range(cfg.get("staff", {}).get("admins", 2)):
            sid = f"ADM{i+1}"
            self.state.staff[sid] = StaffRecord(id=sid, role=HumanRole.ADMIN)

        infra = cfg.get("infrastructure", {})
        for i in range(infra.get("ed_boxes", 8)):
            rid = f"box_{i+1}"
            self.state.resources[rid] = ResourceUnit(
                id=rid,
                family=ResourceFamily.INFRASTRUCTURE,
                resource_type=InfrastructureType.ED_BOX.value,
                location=f"zone_a",
            )
        for i in range(infra.get("icu_beds", 4)):
            rid = f"icu_{i+1}"
            self.state.resources[rid] = ResourceUnit(
                id=rid,
                family=ResourceFamily.INFRASTRUCTURE,
                resource_type=InfrastructureType.ICU_BED.value,
            )

    def setup_scenario(self, scenario_id: str, scenarios_path: str | Path | None = None) -> None:
        self.state.scenario_id = scenario_id
        if scenarios_path:
            self.data_feeder.load_scenarios(scenarios_path)
        arrivals = self.data_feeder.generate_arrivals(scenario_id, self.rng, self.params)
        self.state.pending_arrivals = arrivals
        self.state.patients = self.data_feeder.create_patient_records(arrivals)
        self._arrival_index = 0

    def start_staff_agents(self) -> None:
        if self._agents_started:
            return
        for sid, staff in self.state.staff.items():
            if staff.role == HumanRole.DOCTOR:
                DoctorAgent(sid, self).start()
            elif staff.role == HumanRole.NURSE:
                NurseAgent(sid, self).start()
            else:
                AdminStaffAgent(sid, self).start()
        self._agents_started = True

    def _arrival_process(self):
        while self._arrival_index < len(self.state.pending_arrivals):
            arrival = self.state.pending_arrivals[self._arrival_index]
            wait = max(0, arrival["arrival_time"] - self.env.now)
            yield self.env.timeout(wait)
            patient = self.state.patients[arrival["id"]]
            PatientAgent(patient.id, self, patient).start()
            self._arrival_index += 1
            self.event_bus.publish("patient_arrival", {"patient_id": patient.id})

    def _coupling_process(self):
        interval = self.params.get("coupling_interval", 1.0)
        while self.state.is_running:
            yield self.env.timeout(interval)
            self.coupling.couple(self.state, interval)
            self.state.clock.current_time = self.env.now
            self.event_bus.publish("coupling_tick", {"time": self.env.now})

    def run_until(self, until: float) -> SimState:
        self.state.is_running = True
        self.initialize_resources()
        self.start_staff_agents()
        self.env.process(self._arrival_process())
        self.env.process(self._coupling_process())
        self.env.run(until=until)
        self.state.clock.current_time = self.env.now
        self.state.is_running = False
        return self.state

    def step(self, delta: float = 1.0) -> SimState:
        target = self.env.now + delta
        if not self._agents_started:
            self.initialize_resources()
            self.start_staff_agents()
            self.env.process(self._arrival_process())
            self.env.process(self._coupling_process())
            self.state.is_running = True
        self.env.run(until=target)
        self.state.clock.current_time = self.env.now
        self.coupling.couple(self.state, delta)
        return self.state

    def get_kpi_snapshot(self) -> dict[str, Any]:
        from app.services.kpi_service import KPIService

        return KPIService().compute(self.state)

    @classmethod
    def from_state(cls, state: SimState, config_path: str | Path | None = None) -> HybridSimulator:
        sim = cls(state=state, config_path=config_path)
        sim.env = simpy.Environment(initial_time=state.clock.current_time)
        sim.pools = ResourcePools(sim.env, sim.config)
        return sim
