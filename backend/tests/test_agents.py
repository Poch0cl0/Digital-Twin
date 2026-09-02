"""Tests for hybrid simulator and patient conservation."""

from pathlib import Path

from simulation.core.state import SimState
from simulation.hybrid_simulator import HybridSimulator

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "config"


def test_patient_conservation():
    state = SimState()
    sim = HybridSimulator(
        state=state,
        config_path=DATA_DIR / "simulation_params.yaml",
    )
    sim.setup_scenario("default_mce", DATA_DIR / "mce_scenarios.yaml")
    initial_count = len(state.patients)
    sim.run_until(60.0)
    terminal = sum(
        1 for p in state.patients.values()
        if p.stage.value in ("discharge", "death")
    )
    active = state.active_patient_count()
    assert initial_count == len(state.patients)
    assert terminal + active == initial_count


def test_reproducibility():
    sim1 = HybridSimulator(state=SimState())
    sim1.setup_scenario("default_mce", DATA_DIR / "mce_scenarios.yaml")
    sim1.run_until(30.0)
    kpi1 = sim1.state.sd_state.saturation_index

    sim2 = HybridSimulator(state=SimState())
    sim2.setup_scenario("default_mce", DATA_DIR / "mce_scenarios.yaml")
    sim2.run_until(30.0)
    kpi2 = sim2.state.sd_state.saturation_index

    assert kpi1 == kpi2
