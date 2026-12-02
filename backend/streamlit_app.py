"""Standalone view of Digital Twin's What-if engine."""
import asyncio
from uuid import uuid4

import streamlit as st
import yaml
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.config import settings
from app.core.database import init_db
from app.services.audit import record
from simulation.monte_carlo import MonteCarloRunner

st.set_page_config(page_title="MCEDT · Monte Carlo", layout="wide")
english = st.sidebar.selectbox("Idioma / Language", ["Español", "English"]) == "English"


def title(es, en):
    return en if english else es


async def audit_simulation(session, scenario):
    engine = create_async_engine(settings.database_url)
    try:
        await init_db(engine)
        await record(session, "monte_carlo", "streamlit", scenario,
                     session_factory=async_sessionmaker(engine))
    finally:
        await engine.dispose()


st.title(title("Motor de simulación de Digital Twin", "Digital Twin simulation engine"))
st.caption(title("Escenarios Monte Carlo con datos sintéticos.", "Monte Carlo scenarios with synthetic data."))
st.write(title(
    "El horizonte indica cuántos minutos simular en cada réplica. La tabla muestra la media de cada indicador y los límites del intervalo de confianza del 95 %.",
    "The horizon sets how many minutes each replication simulates. The table shows the mean of each metric and the limits of its 95% confidence interval.",
))
with settings.scenarios_path.open(encoding="utf-8") as file:
    scenarios = yaml.safe_load(file)["scenarios"]

names_es = {
    "default_mce": "IMV predeterminado",
    "surge_mce": "IMV de alta demanda",
    "moderate_mce": "IMV moderado",
}
with st.form("monte_carlo"):
    scenario = st.selectbox(title("Escenario", "Scenario"), list(scenarios),
                            format_func=lambda key: scenarios[key]["name"] if english else names_es.get(key, key))
    replications = st.number_input(title("Réplicas", "Replications"), min_value=1, max_value=100, value=10)
    horizon = st.number_input(title("Horizonte (min)", "Horizon (min)"), min_value=1, max_value=240, value=60)
    submitted = st.form_submit_button(title("Simular", "Simulate"), type="primary")

if submitted:
    runner = MonteCarloRunner(str(settings.simulation_params_path), str(settings.scenarios_path))
    with st.spinner(title("Simulando…", "Simulating…")):
        st.session_state.result = runner.run(scenario, replications, horizon, max_workers=2)
    if "audit_session" not in st.session_state:
        st.session_state.audit_session = uuid4()
    try:
        asyncio.run(audit_simulation(st.session_state.audit_session, scenario))
    except (SQLAlchemyError, OSError, TimeoutError):
        st.warning(title("No se pudo guardar el evento en PostgreSQL.", "Could not save the event in PostgreSQL."))

if "result" in st.session_state:
    result = st.session_state.result
    names = {
        "waiting_time": title("Tiempo de espera", "Waiting time"),
        "length_of_stay": title("Tiempo de estancia", "Length of stay"),
        "icu_occupancy_rate": title("Ocupación UCI", "ICU occupancy"),
        "time_to_triage": title("Tiempo hasta triaje", "Time to triage"),
        "resource_utilization": title("Utilización de recursos", "Resource utilization"),
        "adjusted_mortality_rate": title("Mortalidad ajustada", "Adjusted mortality"),
        "saturation_index": title("Índice de saturación", "Saturation index"),
    }
    st.write(f"{result['replications']} {title('réplicas completadas', 'replications completed')}")
    st.dataframe([
        {"KPI": names.get(key, key), title("Media", "Mean"): row["mean"],
         title("IC 95% inferior", "95% CI lower"): row["ci_lower"],
         title("IC 95% superior", "95% CI upper"): row["ci_upper"],
         "Min": row["min"], "Max": row["max"]}
        for key, row in result["kpis"].items()
    ], hide_index=True)
