"""Exploratory DT mode (2) - Monte Carlo what-if."""

from __future__ import annotations

from typing import Any

from pathlib import Path

from simulation.core.state import OperationMode, SimState
from simulation.monte_carlo import MonteCarloRunner


class ExploratoryMode:
    def __init__(self, state: SimState, config_path: str | None = None) -> None:
        self.state = state
        self.config_path = config_path
        self.runner = MonteCarloRunner(config_path, str(Path(config_path).parent / "mce_scenarios.yaml") if config_path else None)

    def run_scenario(
        self,
        scenario_id: str,
        n_replications: int = 100,
        horizon: float = 120.0,
    ) -> dict[str, Any]:
        self.state.mode = OperationMode.EXPLORATORY_DT
        return self.runner.run(scenario_id, n_replications, horizon)

    def compare_strategies(
        self,
        scenarios: list[str],
        n_replications: int = 50,
        horizon: float = 120.0,
    ) -> dict[str, Any]:
        comparison = {}
        for sid in scenarios:
            comparison[sid] = self.run_scenario(sid, n_replications, horizon)
        return comparison
