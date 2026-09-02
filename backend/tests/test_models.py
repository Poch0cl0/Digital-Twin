"""Tests for simulation domain and state."""

from simulation.core.domain import CareStage, PatientRecord, StartTriage
from simulation.core.rng import SimulationRNG
from simulation.core.state import SimState


def test_patient_deterioration():
    p = PatientRecord(id="P1", arrival_time=0.0, severity=0.3)
    p.wait_start = 0.0
    p.update_severity(10.0, saturation_factor=1.5)
    assert p.severity > 0.3
    assert p.survival_probability < 0.9


def test_sim_state_clone():
    state = SimState()
    state.patients["P1"] = PatientRecord(
        id="P1", arrival_time=0.0, start_level=StartTriage.RED, severity=0.8
    )
    cloned = state.clone(rng_offset=5)
    assert cloned.patients["P1"].severity == 0.8
    assert cloned.rng.seed == state.rng.seed + 5


def test_active_patient_count():
    state = SimState()
    state.patients["P1"] = PatientRecord(id="P1", arrival_time=0.0, stage=CareStage.TREATMENT)
    state.patients["P2"] = PatientRecord(id="P2", arrival_time=0.0, stage=CareStage.DISCHARGE)
    assert state.active_patient_count() == 1
