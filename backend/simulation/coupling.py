"""Bidirectional ABS <-> SD coupling."""

from __future__ import annotations

from simulation.core.state import SimState
from simulation.sd.ed_dynamics import EDDynamicsModel


class CouplingBridge:
    def __init__(self, params: dict | None = None) -> None:
        self.params = params or {}
        self.sd_model = EDDynamicsModel(params)
        self.last_coupling_time: float = 0.0

    def should_couple(self, current_time: float) -> bool:
        interval = self.params.get("coupling_interval", 1.0)
        if current_time - self.last_coupling_time >= interval:
            self.last_coupling_time = current_time
            return True
        return False

    def abs_to_sd(self, state: SimState, dt: float) -> None:
        state.sd_state = self.sd_model.sync_from_abs(state)
        state.sd_state = self.sd_model.step(
            state.sd_state, dt, state.clock.current_time
        )

    def sd_to_abs(self, state: SimState) -> None:
        self.sd_model.apply_to_abs(state)

    def couple(self, state: SimState, dt: float) -> None:
        self.abs_to_sd(state, dt)
        self.sd_to_abs(state)
