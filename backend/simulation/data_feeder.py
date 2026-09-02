"""Physical Twin data feeder - synthetic MCE arrivals."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from simulation.core.domain import PatientRecord, StartTriage
from simulation.core.rng import SimulationRNG


class DataFeeder:
    def __init__(self, config_path: str | Path | None = None) -> None:
        self.config_path = Path(config_path) if config_path else None
        self._scenarios: dict[str, Any] = {}

    def load_scenarios(self, path: str | Path) -> dict[str, Any]:
        with open(path, encoding="utf-8") as f:
            data = yaml.safe_load(f)
        self._scenarios = data.get("scenarios", {})
        return self._scenarios

    def generate_arrivals(
        self,
        scenario_id: str,
        rng: SimulationRNG,
        params: dict | None = None,
    ) -> list[dict[str, Any]]:
        params = params or {}
        scenario = self._scenarios.get(scenario_id, {})
        total = scenario.get("total_victims", params.get("total_victims", 60))
        duration = scenario.get("arrival_window_minutes", params.get("arrival_window", 30))
        severity_dist = scenario.get("severity_distribution", {"low": 0.3, "medium": 0.4, "high": 0.3})

        arrivals = []
        for i in range(total):
            t = rng.uniform(0, duration)
            sev_roll = rng.random()
            if sev_roll < severity_dist.get("high", 0.3):
                severity = rng.uniform(0.65, 0.95)
                start = StartTriage.RED if severity > 0.8 else StartTriage.YELLOW
            elif sev_roll < severity_dist.get("high", 0.3) + severity_dist.get("medium", 0.4):
                severity = rng.uniform(0.35, 0.65)
                start = StartTriage.YELLOW
            else:
                severity = rng.uniform(0.1, 0.35)
                start = StartTriage.GREEN

            arrivals.append({
                "id": f"P{i+1:04d}",
                "arrival_time": t,
                "severity": severity,
                "start_level": start.value,
                "injury_type": rng.choice(["trauma", "burn", "crush", "penetrating"]),
            })
        arrivals.sort(key=lambda a: a["arrival_time"])
        return arrivals

    def create_patient_records(self, arrivals: list[dict[str, Any]]) -> dict[str, PatientRecord]:
        patients = {}
        for a in arrivals:
            p = PatientRecord(
                id=a["id"],
                arrival_time=a["arrival_time"],
                severity=a["severity"],
                start_level=StartTriage(a["start_level"]),
                injury_type=a["injury_type"],
                deterioration_rate=0.01 + a["severity"] * 0.02,
                survival_probability=max(0.1, 1.0 - a["severity"] * 0.5),
            )
            patients[p.id] = p
        return patients

    def observe_pt_state(self, state_snapshot: dict[str, Any]) -> dict[str, Any]:
        """ds_observe: ingest physical twin observation."""
        return {
            "timestamp": state_snapshot.get("timestamp", 0.0),
            "patients": state_snapshot.get("patients", []),
            "resources": state_snapshot.get("resources", []),
        }
