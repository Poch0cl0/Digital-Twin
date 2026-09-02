"""Synchronised DT mode (1) - predictive simulation."""

from __future__ import annotations

from simulation.core.state import OperationMode, SimState
from simulation.sync_manager import DivergenceReport, SyncManager


class SynchronisedMode:
    def __init__(self, state: SimState, sync_manager: SyncManager) -> None:
        self.state = state
        self.sync = sync_manager

    def predict(self, horizon: float, speed: float = 10.0) -> SimState:
        self.sync.sim_fork()
        return self.sync.sim_advance(horizon, speed, OperationMode.SYNCHRONISED_DT)

    def reconcile(self, pt_snapshot: dict) -> DivergenceReport:
        return self.sync.sim_reconcile(pt_snapshot)
