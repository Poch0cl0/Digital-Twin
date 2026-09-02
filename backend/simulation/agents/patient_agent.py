"""Patient agent with care pathway state machine."""

from __future__ import annotations

import simpy

from simulation.agents.base_agent import BaseAgent
from simulation.core.domain import CareStage, PatientRecord
from simulation.triage import triage_patient, triage_priority


class PatientAgent(BaseAgent):
    def __init__(self, agent_id: str, simulator, patient: PatientRecord) -> None:
        super().__init__(agent_id, simulator)
        self.patient = patient

    def run(self):
        state = self.simulator.state
        p = self.patient
        p.stage = CareStage.ARRIVAL
        yield self.env.timeout(0.1)

        # Triage
        p.stage = CareStage.TRIAGE
        p.wait_start = self.env.now
        with self.simulator.pools.triage_station.request(priority=triage_priority(p)) as req:
            yield req
            triage_duration = self.simulator.params.get("triage_duration", 3.0)
            yield self.env.timeout(triage_duration)
            triage_patient(p, state.sd_state.saturation_index, self.env.now)

        if p.start_level.value == "red":
            p.stage = CareStage.IMMEDIATE_RESUS
            resus_time = self.simulator.params.get("resus_duration", 15.0)
            with self.simulator.pools.doctors.request(priority=1) as doc_req:
                yield doc_req
                yield self.env.timeout(resus_time)
        else:
            p.stage = CareStage.WAITING_BOX
            box_id = yield self.env.process(self._wait_for_box())
            p.assigned_box = box_id

        # Treatment
        p.stage = CareStage.TREATMENT
        p.treatment_start = self.env.now
        treat_time = self._treatment_duration()
        with self.simulator.pools.doctors.request(priority=triage_priority(p)) as doc_req:
            with self.simulator.pools.nurses.request(priority=triage_priority(p)) as nurse_req:
                yield doc_req & nurse_req
                yield self.env.timeout(treat_time)

        # Possible imaging
        if p.severity > 0.5 and self.simulator.rng.random() < 0.4:
            p.stage = CareStage.IMAGING
            with self.simulator.pools.imaging.request() as img_req:
                yield img_req
                yield self.env.timeout(self.simulator.params.get("imaging_duration", 20.0))
            p.stage = CareStage.TREATMENT

        # Disposition
        if p.severity > 0.7 and p.start_level.value != "black":
            if self.simulator.rng.random() < 0.5:
                p.stage = CareStage.SURGERY
                with self.simulator.pools.or_rooms.request(priority=triage_priority(p)) as or_req:
                    yield or_req
                    yield self.env.timeout(self.simulator.params.get("surgery_duration", 60.0))
            p.stage = CareStage.ICU
            with self.simulator.pools.icu_beds.request(priority=triage_priority(p)) as icu_req:
                yield icu_req
                icu_time = self.simulator.params.get("icu_duration", 120.0)
                yield self.env.timeout(icu_time)
                if p.survival_probability < 0.3:
                    p.stage = CareStage.DEATH
                    p.death_time = self.env.now
                    state.completed_patient_ids.append(p.id)
                    self.simulator.event_bus.publish("patient_death", {"patient_id": p.id})
                    return

        if p.start_level.value == "black" or p.survival_probability < 0.1:
            p.stage = CareStage.DEATH
            p.death_time = self.env.now
        else:
            p.stage = CareStage.DISCHARGE
            p.discharge_time = self.env.now

        state.completed_patient_ids.append(p.id)
        self.simulator.event_bus.publish(
            "patient_completed",
            {"patient_id": p.id, "stage": p.stage.value},
        )

    def _wait_for_box(self):
        p = self.patient
        state = self.simulator.state
        while True:
            p.update_severity(self.env.now, 1.0 + state.sd_state.saturation_index)
            if p.survival_probability < 0.15:
                p.stage = CareStage.DEATH
                p.death_time = self.env.now
                state.completed_patient_ids.append(p.id)
                return None
            with self.simulator.pools.ed_boxes.request(priority=triage_priority(p)) as req:
                result = yield req
                if result is not None:
                    box_idx = self.simulator.pools.ed_boxes.count % max(
                        1, len(self.simulator.pools.ed_box_ids)
                    )
                    return self.simulator.pools.ed_box_ids[box_idx]
            yield self.env.timeout(1.0)

    def _treatment_duration(self) -> float:
        base = self.simulator.params.get("treatment_duration", 30.0)
        fatigue_factor = 1.0 + self.simulator.state.sd_state.stocks.get("staff_fatigue", 0.0) * 0.1
        return base * fatigue_factor * (0.5 + self.patient.severity)
