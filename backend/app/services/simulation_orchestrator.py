"""Async simulation orchestrator coordinating hybrid simulator and modes."""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Any, Callable

from app.core.config import settings
from app.services.allocation_service import AllocationService
from app.services.kpi_service import KPIService
from simulation.core.rng import SimulationRNG
from simulation.core.state import OperationMode, SimState
from simulation.hybrid_simulator import HybridSimulator
from simulation.modes.digital_shadow import DigitalShadowMode
from simulation.modes.exploratory import ExploratoryMode
from simulation.modes.synchronised import SynchronisedMode
from simulation.sync_manager import SyncManager

logger = logging.getLogger(__name__)


class SimulationOrchestrator:
    def __init__(self) -> None:
        self.state = SimState(rng=SimulationRNG(settings.simulation_seed))
        self.config_path = settings.simulation_params_path
        self.scenarios_path = settings.scenarios_path
        self.simulator: HybridSimulator | None = None
        self.sync_manager = SyncManager(primary_state=self.state, config_path=str(self.config_path))
        self.kpi_service = KPIService()
        self.allocation_service = AllocationService()
        self._loop_task: asyncio.Task | None = None
        self._subscribers: list[Callable[[dict[str, Any]], None]] = []
        self._running = False
        self.current_run_id: int | None = None

    def subscribe(self, callback: Callable[[dict[str, Any]], None]) -> None:
        self._subscribers.append(callback)

    def _notify(self, event_type: str, payload: dict[str, Any]) -> None:
        message = {"type": event_type, "payload": payload}
        for cb in self._subscribers:
            try:
                cb(message)
            except Exception as e:
                logger.error("Subscriber error: %s", e)

    def _ensure_simulator(self) -> HybridSimulator:
        if self.simulator is None:
            self.simulator = HybridSimulator(
                state=self.state,
                config_path=self.config_path if self.config_path.exists() else None,
                params={"coupling_interval": settings.coupling_interval},
            )
            self.sync_manager.primary_state = self.state
        return self.simulator

    async def start(self, scenario_id: str = "default_mce", mode: int = 0, seed: int | None = None) -> dict:
        if seed is not None:
            self.state.rng = SimulationRNG(seed)
        self.state.mode = OperationMode(mode)
        self.state.scenario_id = scenario_id
        sim = self._ensure_simulator()
        if self.scenarios_path.exists():
            sim.setup_scenario(scenario_id, self.scenarios_path)
        else:
            sim.setup_scenario(scenario_id)
        self._running = True
        if mode == 0:
            self._loop_task = asyncio.create_task(self._shadow_loop())
        return self.get_status()

    async def _shadow_loop(self) -> None:
        sim = self._ensure_simulator()
        step = 2.0
        while self._running and self.state.mode == OperationMode.DIGITAL_SHADOW:
            await asyncio.to_thread(sim.step, step)
            kpis = self.kpi_service.compute(self.state)
            self._notify("state_update", {"kpis": kpis, "patients": self._patient_summary()})
            await asyncio.sleep(0.5)

    def _patient_summary(self) -> list[dict]:
        return [
            {
                "id": p.id,
                "stage": p.stage.value,
                "severity": p.severity,
                "start_level": p.start_level.value,
                "assigned_box": p.assigned_box,
            }
            for p in self.state.patients.values()
        ]

    async def stop(self) -> dict:
        self._running = False
        self.state.is_running = False
        if self._loop_task:
            self._loop_task.cancel()
            try:
                await self._loop_task
            except asyncio.CancelledError:
                pass
        return self.get_status()

    async def advance(self, delta: float = 1.0, horizon: float | None = None) -> dict:
        sim = self._ensure_simulator()
        if horizon:
            await asyncio.to_thread(sim.run_until, self.state.clock.current_time + horizon)
        else:
            await asyncio.to_thread(sim.step, delta)
        kpis = self.kpi_service.compute(self.state)
        self._notify("state_update", {"kpis": kpis})
        return self.get_status()

    async def set_mode(self, mode: int) -> dict:
        self.state.mode = OperationMode(mode)
        if mode == 0:
            await self.start(self.state.scenario_id, mode=0)
        elif mode == 1:
            sync_mode = SynchronisedMode(self.state, self.sync_manager)
            await asyncio.to_thread(sync_mode.predict, 60.0, 10.0)
        return self.get_status()

    async def observe_pt(self, snapshot: dict) -> dict:
        mode = DigitalShadowMode(self.state, self.sync_manager)
        await asyncio.to_thread(mode.observe_and_apply, snapshot)
        return self.get_status()

    async def run_monte_carlo(self, scenario_id: str, n: int = 100, horizon: float = 120.0) -> dict:
        exploratory = ExploratoryMode(self.state, str(self.config_path) if self.config_path.exists() else None)
        result = await asyncio.to_thread(exploratory.run_scenario, scenario_id, n, horizon)
        self._notify("monte_carlo_complete", result)
        return result

    def get_recommendations(self) -> list[dict]:
        allocs = self.allocation_service.generate_recommendations(self.state)
        return [
            {
                "id": a.id,
                "patient_id": a.patient_id,
                "resource_id": a.resource_id,
                "resource_type": a.resource_type,
                "score": a.score,
                "status": a.status.value,
            }
            for a in allocs
        ]

    def approve_allocation(self, allocation_id: str, approved: bool = True) -> dict | None:
        alloc = self.allocation_service.approve(allocation_id, approved)
        if alloc and approved:
            self.allocation_service.apply_approved(self.state)
        if not alloc:
            return None
        return {
            "id": alloc.id,
            "status": alloc.status.value,
            "patient_id": alloc.patient_id,
        }

    def get_status(self) -> dict:
        kpis = self.kpi_service.compute(self.state)
        return {
            "mode": int(self.state.mode),
            "is_running": self._running,
            "simulation_time": self.state.clock.current_time,
            "scenario_id": self.state.scenario_id,
            "active_patients": self.state.active_patient_count(),
            "kpis": kpis,
            "stage_counts": self.state.count_by_stage(),
        }

    def get_patients(self) -> list[dict]:
        return [
            {
                "id": p.id,
                "stage": p.stage.value,
                "start_level": p.start_level.value,
                "esi": p.esi,
                "severity": round(p.severity, 3),
                "arrival_time": p.arrival_time,
                "survival_probability": round(p.survival_probability, 3),
                "assigned_box": p.assigned_box,
            }
            for p in self.state.patients.values()
        ]

    def get_resources(self) -> list[dict]:
        return [
            {
                "id": r.id,
                "family": r.family.value,
                "resource_type": r.resource_type,
                "capacity": r.capacity,
                "in_use": r.in_use,
                "utilization": round(r.utilization, 3),
                "location": r.location,
            }
            for r in self.state.resources.values()
        ]


orchestrator = SimulationOrchestrator()
