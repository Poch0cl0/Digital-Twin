"""Tests for SD integrator stability."""

from simulation.sd.integrator import integrate, rk4_step
from simulation.sd.stocks_flows import build_flows, default_stocks


def test_integrator_non_negative():
    stocks = default_stocks()
    stocks["patients_waiting"] = 5.0
    derivatives = build_flows({"capacity_normalizer": 20.0})
    new_stocks = integrate(stocks, derivatives, t=0.0, dt=0.5, method="rk4")
    for value in new_stocks.values():
        assert value >= 0.0


def test_rk4_step_stable():
    stocks = default_stocks()
    stocks["saturation_index"] = 0.5
    derivatives = build_flows({})
    for _ in range(100):
        stocks = rk4_step(stocks, derivatives, 0.0, 0.1)
    assert stocks["saturation_index"] <= 1.0
