"""SimPy resource pools for hospital assets."""

from __future__ import annotations

import simpy


class ResourcePools:
    def __init__(self, env: simpy.Environment, config: dict) -> None:
        self.env = env
        infra = config.get("infrastructure", {})
        staff = config.get("staff", {})
        equipment = config.get("equipment", {})

        self.ed_box_ids = [f"box_{i+1}" for i in range(infra.get("ed_boxes", 8))]
        self.ed_boxes = simpy.PriorityResource(env, capacity=infra.get("ed_boxes", 8))
        self.icu_beds = simpy.PriorityResource(env, capacity=infra.get("icu_beds", 4))
        self.or_rooms = simpy.PriorityResource(env, capacity=infra.get("or_rooms", 2))
        self.triage_station = simpy.PriorityResource(env, capacity=infra.get("triage_stations", 2))

        self.doctors = simpy.PriorityResource(env, capacity=staff.get("doctors", 4))
        self.nurses = simpy.PriorityResource(env, capacity=staff.get("nurses", 8))
        self.admins = simpy.Resource(env, capacity=staff.get("admins", 2))

        self.ventilators = simpy.Resource(env, capacity=equipment.get("ventilators", 6))
        self.monitors = simpy.Resource(env, capacity=equipment.get("monitors", 12))
        self.imaging = simpy.Resource(env, capacity=equipment.get("imaging", 2))
