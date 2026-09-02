"""Monte Carlo exploratory simulations."""

from __future__ import annotations

import statistics
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from simulation.core.rng import SimulationRNG
from simulation.core.state import OperationMode, SimState
from simulation.hybrid_simulator import HybridSimulator


def _run_replication(args: tuple) -> dict[str, Any]:
    """Worker function for ProcessPoolExecutor."""
    seed, scenario_id, config_path, scenarios_path, horizon = args
    state = SimState()
    state.rng = SimulationRNG(seed)
    state.mode = OperationMode.EXPLORATORY_DT
    state.scenario_id = scenario_id

    sim = HybridSimulator(
        state=state,
        config_path=config_path if config_path and Path(config_path).exists() else None,
    )
    scenarios = scenarios_path if scenarios_path and Path(scenarios_path).exists() else None
    sim.setup_scenario(scenario_id, scenarios)
    sim.run_until(horizon)

    from app.services.kpi_service import KPIService

    kpis = KPIService().compute(sim.state)
    return {"seed": seed, "kpis": kpis}


class MonteCarloRunner:
    def __init__(self, config_path: str | None = None, scenarios_path: str | None = None) -> None:
        self.config_path = config_path
        self.scenarios_path = scenarios_path

    def run(
        self,
        scenario_id: str,
        n_replications: int = 100,
        horizon: float = 120.0,
        base_seed: int = 42,
        max_workers: int = 4,
    ) -> dict[str, Any]:
        tasks = [
            (base_seed + i, scenario_id, self.config_path, self.scenarios_path, horizon)
            for i in range(n_replications)
        ]
        results = []
        if n_replications <= 10:
            for task in tasks:
                results.append(_run_replication(task))
        else:
            try:
                with ProcessPoolExecutor(max_workers=max_workers) as executor:
                    futures = [executor.submit(_run_replication, t) for t in tasks]
                    for future in as_completed(futures):
                        results.append(future.result())
            except Exception:
                for task in tasks:
                    results.append(_run_replication(task))

        return self._aggregate(results, n_replications)

    def _aggregate(self, results: list[dict], n: int) -> dict[str, Any]:
        if not results:
            return {"replications": 0, "kpis": {}}
        kpi_keys = results[0]["kpis"].keys()
        aggregated = {}
        for key in kpi_keys:
            values = [r["kpis"][key] for r in results if key in r["kpis"]]
            if not values:
                continue
            mean = statistics.mean(values)
            stdev = statistics.stdev(values) if len(values) > 1 else 0.0
            ci_half = 1.96 * stdev / (len(values) ** 0.5) if len(values) > 1 else 0.0
            aggregated[key] = {
                "mean": mean,
                "std": stdev,
                "ci_lower": mean - ci_half,
                "ci_upper": mean + ci_half,
                "min": min(values),
                "max": max(values),
            }
        return {"replications": n, "kpis": aggregated, "raw_count": len(results)}
