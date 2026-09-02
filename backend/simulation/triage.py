"""START/ESI triage logic."""

from __future__ import annotations

from simulation.core.domain import ESI, PatientRecord, StartTriage, START_TO_ESI


def assign_start_level(severity: float, rng_value: float) -> StartTriage:
    if severity >= 0.85 or rng_value < 0.1:
        return StartTriage.RED
    if severity >= 0.6:
        return StartTriage.YELLOW
    if severity >= 0.3:
        return StartTriage.GREEN
    return StartTriage.BLACK if severity < 0.05 else StartTriage.GREEN


def triage_patient(patient: PatientRecord, saturation_index: float, current_time: float) -> None:
    """Apply triage with saturation-modulated strictness."""
    adjusted_severity = min(1.0, patient.severity + saturation_index * 0.05)
    start = assign_start_level(adjusted_severity, adjusted_severity)
    patient.start_level = start
    patient.esi = int(START_TO_ESI[start])
    patient.triage_time = current_time
    patient.stage = patient.stage  # caller sets next stage


def triage_priority(patient: PatientRecord) -> int:
    """Lower number = higher priority for SimPy PriorityResource."""
    return patient.esi
