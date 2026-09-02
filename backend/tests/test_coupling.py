"""Tests for ABS-SD coupling."""

from pathlib import Path

from simulation.core.state import SimState
from simulation.coupling import CouplingBridge
from simulation.hybrid_simulator import HybridSimulator

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "config"


def test_coupling_updates_saturation():
    state = SimState()
    sim = HybridSimulator(state=state, config_path=DATA_DIR / "simulation_params.yaml")
    sim.setup_scenario("default_mce", DATA_DIR / "mce_scenarios.yaml")
    bridge = CouplingBridge(sim.params)
    sim.step(5.0)
    bridge.couple(state, 1.0)
    assert state.sd_state.saturation_index >= 0.0
    assert state.sd_state.patients_waiting >= 0.0


def test_sync_manager_fork():
    from simulation.sync_manager import SyncManager

    state = SimState()
    mgr = SyncManager(primary_state=state)
    forked = mgr.sim_fork(rng_offset=10)
    assert forked.rng.seed == state.rng.seed + 10
    assert forked is not state
