"""PT-DT synchronization manager (ds_* / sim_* transitions)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from simulation.core.state import OperationMode, SimState
from simulation.hybrid_simulator import HybridSimulator


@dataclass
class DivergenceReport:
    predicted: dict[str, float]
    observed: dict[str, float]
    deltas: dict[str, float]
    max_delta: float = 0.0


@dataclass
class SyncManager:
    primary_state: SimState
    forked_state: SimState | None = None
    config_path: str | None = None
    divergence_history: list[DivergenceReport] = field(default_factory=list)

    def ds_observe(self, pt_snapshot: dict[str, Any]) -> dict[str, Any]:
        """Ingest physical twin observation without advancing simulation."""
        observed = {
            "timestamp": pt_snapshot.get("timestamp", self.primary_state.clock.current_time),
            "patient_count": len(pt_snapshot.get("patients", [])),
            "resources": pt_snapshot.get("resources", {}),
        }
        return observed

    def ds_apply(self, pt_snapshot: dict[str, Any]) -> SimState:
        """Apply PT state to digital shadow (mode 0)."""
        self.primary_state.mode = OperationMode.DIGITAL_SHADOW
        self.primary_state.clock.current_time = pt_snapshot.get(
            "timestamp", self.primary_state.clock.current_time
        )
        from simulation.core.domain import CareStage

        for p_data in pt_snapshot.get("patients", []):
            pid = p_data["id"]
            if pid in self.primary_state.patients:
                patient = self.primary_state.patients[pid]
                if "stage" in p_data:
                    patient.stage = CareStage(p_data["stage"])
                patient.severity = p_data.get("severity", patient.severity)
        return self.primary_state

    def sim_fork(self, rng_offset: int = 1) -> SimState:
        """Clone state for predictive/exploratory simulation."""
        self.forked_state = self.primary_state.clone(rng_offset=rng_offset)
        return self.forked_state

    def sim_advance(
        self,
        horizon: float,
        speed: float = 1.0,
        mode: OperationMode = OperationMode.SYNCHRONISED_DT,
    ) -> SimState:
        """Advance forked simulation predictively."""
        state = self.forked_state or self.sim_fork()
        state.mode = mode
        sim = HybridSimulator.from_state(state, self.config_path)
        effective_horizon = state.clock.current_time + horizon
        sim.run_until(effective_horizon)
        if mode == OperationMode.SYNCHRONISED_DT:
            self.forked_state = sim.state
        return sim.state

    def sim_reconcile(self, pt_snapshot: dict[str, Any]) -> DivergenceReport:
        """Measure prediction vs reality divergence."""
        predicted = {
            "waiting": self.forked_state.sd_state.patients_waiting if self.forked_state else 0,
            "in_treatment": self.forked_state.sd_state.patients_in_treatment if self.forked_state else 0,
            "icu": self.forked_state.sd_state.icu_occupied if self.forked_state else 0,
            "saturation": self.forked_state.sd_state.saturation_index if self.forked_state else 0,
        }
        observed = {
            "waiting": float(len([p for p in pt_snapshot.get("patients", []) if p.get("stage") == "waiting_box"])),
            "in_treatment": float(len([p for p in pt_snapshot.get("patients", []) if p.get("stage") == "treatment"])),
            "icu": float(len([p for p in pt_snapshot.get("patients", []) if p.get("stage") == "icu"])),
            "saturation": pt_snapshot.get("saturation_index", 0.0),
        }
        deltas = {k: abs(predicted[k] - observed.get(k, 0)) for k in predicted}
        report = DivergenceReport(
            predicted=predicted,
            observed=observed,
            deltas=deltas,
            max_delta=max(deltas.values()) if deltas else 0.0,
        )
        self.divergence_history.append(report)
        self.primary_state = self.ds_apply(pt_snapshot)
        return report
