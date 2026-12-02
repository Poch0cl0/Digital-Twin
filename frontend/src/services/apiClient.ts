import type { KPIs, MonteCarloResult, Patient, Scenario, SimulationStatus } from '@/types'
import type { Language } from '@/store/preferences'

const API_URL = import.meta.env.VITE_API_URL || ''
const DEMO_AUDIT_SESSION = '59dd1e53-6b4c-4e68-8c8d-a6bffb744e15'

function sessionId() {
  const stored = localStorage.getItem('mcedt-session')
  if (stored) return stored
  const id = crypto.randomUUID()
  localStorage.setItem('mcedt-session', id)
  return id
}

export interface AuditRow {
  id: number
  occurred_at: string
  action: string
  source: string
  value: string | null
}

interface ChatReply {
  reply: string
  language: Language
  action: { type: 'theme' | 'language'; value: string } | null
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: { 'Content-Type': 'application/json', 'X-Session-Id': sessionId(), ...options?.headers },
  })
  if (!res.ok) {
    throw new Error(`API error: ${res.status}`)
  }
  return res.json()
}

export const api = {
  audit: (demo = false) => request<AuditRow[]>('/api/v1/lab/audit', demo
    ? { headers: { 'X-Session-Id': DEMO_AUDIT_SESSION } } : undefined),
  preference: (action: 'visit' | 'theme' | 'language', value: string) =>
    request('/api/v1/lab/preferences', { method: 'POST', body: JSON.stringify({ action, value }) }),
  chat: (message: string, language: Language, source: 'text' | 'voice') =>
    request<ChatReply>('/api/v1/lab/chat', { method: 'POST', body: JSON.stringify({ message, language, source }) }),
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
