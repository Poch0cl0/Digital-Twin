"""KPI computation service."""

from __future__ import annotations

from simulation.core.state import SimState
from app.schemas.simulation import KPIResponse


class KPIService:
    def compute(self, state: SimState) -> dict:
        patients = list(state.patients.values())
        current_time = state.clock.current_time

        waiting_times = []
        los_times = []
        triage_times = []
        deaths = 0
        severity_at_death = []

        for p in patients:
            if p.triage_time is not None:
                triage_times.append(p.triage_time - p.arrival_time)
            if p.stage.value == "waiting_box" and p.wait_start:
                waiting_times.append(current_time - p.wait_start)
            if p.discharge_time:
                los_times.append(p.discharge_time - p.arrival_time)
            if p.death_time:
                deaths += 1
                severity_at_death.append(p.severity)

        icu_count = sum(1 for p in patients if p.stage.value in ("icu", "surgery"))
        icu_capacity = sum(
            1 for r in state.resources.values() if r.resource_type == "icu_bed"
        ) or 4

        total_resource_capacity = sum(r.capacity for r in state.resources.values()) or 1
        total_in_use = sum(r.in_use for r in state.resources.values())
        staff_busy = sum(1 for s in state.staff.values() if not s.available)

        total_patients = len(patients) or 1
        adjusted_mortality = deaths / total_patients
        if severity_at_death:
            avg_sev = sum(severity_at_death) / len(severity_at_death)
            adjusted_mortality *= (0.5 + avg_sev * 0.5)

        response = KPIResponse(
            waiting_time=sum(waiting_times) / len(waiting_times) if waiting_times else 0.0,
            length_of_stay=sum(los_times) / len(los_times) if los_times else 0.0,
            icu_occupancy_rate=icu_count / icu_capacity,
            time_to_triage=sum(triage_times) / len(triage_times) if triage_times else 0.0,
            resource_utilization=(total_in_use + staff_busy) / (total_resource_capacity + len(state.staff)),
            adjusted_mortality_rate=adjusted_mortality,
            saturation_index=state.sd_state.saturation_index,
            active_patients=state.active_patient_count(),
            simulation_time=current_time,
        )
        return response.model_dump()

    def snapshot(self, state: SimState) -> KPIResponse:
        data = self.compute(state)
        return KPIResponse(**data)
