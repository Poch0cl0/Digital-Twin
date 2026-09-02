"""Digital Shadow mode (0) - observe only."""

from __future__ import annotations

from typing import Any

from simulation.core.state import OperationMode, SimState
from simulation.sync_manager import SyncManager


class DigitalShadowMode:
    def __init__(self, state: SimState, sync_manager: SyncManager) -> None:
        self.state = state
        self.sync = sync_manager

    def observe_and_apply(self, pt_snapshot: dict[str, Any]) -> SimState:
        self.sync.ds_observe(pt_snapshot)
        return self.sync.ds_apply(pt_snapshot)

    def get_status(self) -> dict[str, Any]:
        return {
            "mode": OperationMode.DIGITAL_SHADOW,
            "time": self.state.clock.current_time,
            "active_patients": self.state.active_patient_count(),
            "saturation": self.state.sd_state.saturation_index,
        }
