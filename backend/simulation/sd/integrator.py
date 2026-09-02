"""Numerical integrators for System Dynamics."""

from __future__ import annotations

from typing import Callable

import numpy as np

StockDerivatives = dict[str, Callable[[dict[str, float], float], float]]


def euler_step(
    stocks: dict[str, float],
    derivatives: StockDerivatives,
    t: float,
    dt: float,
) -> dict[str, float]:
    new_stocks = {}
    for key, value in stocks.items():
        deriv_fn = derivatives.get(key)
        if deriv_fn is None:
            new_stocks[key] = value
            continue
        new_stocks[key] = max(0.0, value + deriv_fn(stocks, t) * dt)
    return new_stocks


def rk4_step(
    stocks: dict[str, float],
    derivatives: StockDerivatives,
    t: float,
    dt: float,
) -> dict[str, float]:
    keys = list(stocks.keys())

    def compute_derivs(s: dict[str, float], time: float) -> np.ndarray:
        return np.array([derivatives[k](s, time) if k in derivatives else 0.0 for k in keys])

    s0 = np.array([stocks[k] for k in keys])
    k1 = compute_derivs(stocks, t)
    s1 = {k: max(0.0, s0[i] + 0.5 * dt * k1[i]) for i, k in enumerate(keys)}
    k2 = compute_derivs(s1, t + 0.5 * dt)
    s2 = {k: max(0.0, s0[i] + 0.5 * dt * k2[i]) for i, k in enumerate(keys)}
    k3 = compute_derivs(s2, t + 0.5 * dt)
    s3 = {k: max(0.0, s0[i] + dt * k3[i]) for i, k in enumerate(keys)}
    k4 = compute_derivs(s3, t + dt)

    new = s0 + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
    return {k: max(0.0, float(new[i])) for i, k in enumerate(keys)}


def integrate(
    stocks: dict[str, float],
    derivatives: StockDerivatives,
    t: float,
    dt: float,
    method: str = "rk4",
) -> dict[str, float]:
    if method == "euler":
        return euler_step(stocks, derivatives, t, dt)
    return rk4_step(stocks, derivatives, t, dt)
