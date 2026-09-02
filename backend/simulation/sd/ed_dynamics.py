"""Emergency Department System Dynamics model."""

from __future__ import annotations

from simulation.core.state import SDState, SimState
from simulation.sd.integrator import integrate
from simulation.sd.stocks_flows import build_flows, default_stocks


class EDDynamicsModel:
    def __init__(self, params: dict | None = None) -> None:
        self.params = params or {}
        self.derivatives = build_flows(self.params)

    def step(self, sd_state: SDState, dt: float, current_time: float) -> SDState:
        if not sd_state.stocks:
            sd_state.stocks = default_stocks()
        sd_state.stocks = integrate(
            sd_state.stocks,
            self.derivatives,
            current_time,
            dt,
            method=self.params.get("integrator", "rk4"),
        )
        sd_state.patients_waiting = sd_state.stocks.get("patients_waiting", 0.0)
        sd_state.patients_in_treatment = sd_state.stocks.get("patients_in_treatment", 0.0)
        sd_state.icu_occupied = sd_state.stocks.get("icu_occupied", 0.0)
        sd_state.saturation_index = sd_state.stocks.get("saturation_index", 0.0)
        return sd_state

    def sync_from_abs(self, state: SimState) -> SDState:
        """ABS -> SD aggregation."""
        counts = state.count_by_stage()
        sd = state.sd_state
        sd.patients_waiting = float(
            counts.get("waiting_box", 0) + counts.get("triage", 0) + counts.get("arrival", 0)
        )
        sd.patients_in_treatment = float(
            counts.get("treatment", 0)
            + counts.get("imaging", 0)
            + counts.get("immediate_resus", 0)
        )
        sd.icu_occupied = float(counts.get("icu", 0) + counts.get("surgery", 0))
        sd.staff_available = float(sum(1 for s in state.staff.values() if s.available))
        sd.stocks["patients_waiting"] = sd.patients_waiting
        sd.stocks["patients_in_treatment"] = sd.patients_in_treatment
        sd.stocks["icu_occupied"] = sd.icu_occupied
        sd.stocks["staff_fatigue"] = max(s.fatigue for s in state.staff.values()) if state.staff else 0.0
        load = sd.patients_waiting + sd.patients_in_treatment + sd.icu_occupied
        sd.saturation_index = min(1.0, load / max(self.params.get("capacity_normalizer", 20.0), 1.0))
        sd.stocks["saturation_index"] = sd.saturation_index
        return sd

    def apply_to_abs(self, state: SimState) -> None:
        """SD -> ABS feedback: modulate deterioration and staff fatigue."""
        saturation = state.sd_state.saturation_index
        for patient in state.patients.values():
            if patient.stage.value not in ("discharge", "death"):
                patient.deterioration_rate = 0.01 * (1.0 + saturation)
        for staff in state.staff.values():
            staff.fatigue = min(1.0, staff.fatigue + state.sd_state.stocks.get("staff_fatigue", 0.0) * 0.001)
