"""System Dynamics stocks and flows definitions."""

from __future__ import annotations

from typing import Callable

StockDerivatives = dict[str, Callable[[dict[str, float], float], float]]


def default_stocks() -> dict[str, float]:
    return {
        "patients_waiting": 0.0,
        "patients_in_treatment": 0.0,
        "icu_occupied": 0.0,
        "staff_fatigue": 0.0,
        "saturation_index": 0.0,
    }


def build_flows(params: dict) -> StockDerivatives:
    """Return derivative functions for each stock."""
    arrival_rate = params.get("sd_arrival_rate", 0.5)
    treatment_rate = params.get("sd_treatment_rate", 0.3)
    discharge_rate = params.get("sd_discharge_rate", 0.2)
    icu_inflow = params.get("sd_icu_inflow", 0.05)
    icu_outflow = params.get("sd_icu_outflow", 0.03)
    fatigue_build = params.get("sd_fatigue_build", 0.01)
    fatigue_recovery = params.get("sd_fatigue_recovery", 0.005)

    def d_waiting(s: dict[str, float], _t: float) -> float:
        return arrival_rate - treatment_rate * min(s["patients_waiting"], 1.0 + s["saturation_index"])

    def d_treatment(s: dict[str, float], _t: float) -> float:
        inflow = treatment_rate * s["patients_waiting"]
        outflow = discharge_rate * s["patients_in_treatment"]
        return inflow - outflow - icu_inflow * s["patients_in_treatment"]

    def d_icu(s: dict[str, float], _t: float) -> float:
        return icu_inflow * s["patients_in_treatment"] - icu_outflow * s["icu_occupied"]

    def d_fatigue(s: dict[str, float], _t: float) -> float:
        return fatigue_build * s["saturation_index"] - fatigue_recovery * s["staff_fatigue"]

    def d_saturation(s: dict[str, float], _t: float) -> float:
        load = (
            s["patients_waiting"] * 0.3
            + s["patients_in_treatment"] * 0.4
            + s["icu_occupied"] * 0.3
        )
        target = min(1.0, load / max(params.get("capacity_normalizer", 20.0), 1.0))
        return (target - s["saturation_index"]) * 2.0

    return {
        "patients_waiting": d_waiting,
        "patients_in_treatment": d_treatment,
        "icu_occupied": d_icu,
        "staff_fatigue": d_fatigue,
        "saturation_index": d_saturation,
    }
