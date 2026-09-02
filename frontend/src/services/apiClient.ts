import type { KPIs, MonteCarloResult, Patient, Scenario, SimulationStatus } from '@/types'

const API_URL = import.meta.env.VITE_API_URL || ''

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    throw new Error(`API error: ${res.status}`)
  }
  return res.json()
}

export const api = {
  getStatus: () => request<SimulationStatus>('/api/v1/simulation/status'),
  startSimulation: (scenarioId: string, mode: number, seed?: number) =>
    request<SimulationStatus>('/api/v1/simulation/start', {
      method: 'POST',
      body: JSON.stringify({ scenario_id: scenarioId, mode, seed }),
    }),
  stopSimulation: () =>
    request<SimulationStatus>('/api/v1/simulation/stop', { method: 'POST' }),
  setMode: (mode: number) =>
    request<SimulationStatus>(`/api/v1/simulation/mode/${mode}`, { method: 'POST' }),
  advance: (delta = 5) =>
    request<SimulationStatus>('/api/v1/simulation/advance', {
      method: 'POST',
      body: JSON.stringify({ delta }),
    }),
  getPatients: () => request<Patient[]>('/api/v1/patients'),
  getScenarios: () => request<Scenario[]>('/api/v1/scenarios'),
  getKPIs: () => request<KPIs>('/api/v1/kpis/current'),
  runMonteCarlo: (scenarioId: string, n = 10, horizon = 60) =>
    request<MonteCarloResult>('/api/v1/simulation/monte-carlo', {
      method: 'POST',
      body: JSON.stringify({
        scenario_id: scenarioId,
        n_replications: n,
        horizon,
      }),
    }),
  getRecommendations: () =>
    request<Array<{ id: string; patient_id: string; resource_type: string; score: number; status: string }>>(
      '/api/v1/allocations/recommendations',
    ),
}
