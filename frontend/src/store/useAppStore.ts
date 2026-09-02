import { create } from 'zustand'
import type { KPIs, MonteCarloResult, Patient, Scenario, SimulationStatus } from '@/types'

interface KPIHistoryPoint {
  time: number
  waiting_time: number
  saturation_index: number
  icu_occupancy_rate: number
}

interface AppState {
  status: SimulationStatus | null
  patients: Patient[]
  scenarios: Scenario[]
  kpiHistory: KPIHistoryPoint[]
  monteCarloResult: MonteCarloResult | null
  layout: Record<string, unknown> | null
  setStatus: (status: SimulationStatus) => void
  setPatients: (patients: Patient[]) => void
  setScenarios: (scenarios: Scenario[]) => void
  addKPIPoint: (kpis: KPIs) => void
  setMonteCarloResult: (result: MonteCarloResult) => void
  setLayout: (layout: Record<string, unknown>) => void
}

export const useAppStore = create<AppState>((set, get) => ({
  status: null,
  patients: [],
  scenarios: [],
  kpiHistory: [],
  monteCarloResult: null,
  layout: null,
  setStatus: (status) => {
    set({ status })
    if (status.kpis) {
      get().addKPIPoint(status.kpis)
    }
  },
  setPatients: (patients) => set({ patients }),
  setScenarios: (scenarios) => set({ scenarios }),
  addKPIPoint: (kpis) =>
    set((state) => ({
      kpiHistory: [
        ...state.kpiHistory.slice(-50),
        {
          time: kpis.simulation_time,
          waiting_time: kpis.waiting_time,
          saturation_index: kpis.saturation_index,
          icu_occupancy_rate: kpis.icu_occupancy_rate,
        },
      ],
    })),
  setMonteCarloResult: (result) => set({ monteCarloResult: result }),
  setLayout: (layout) => set({ layout }),
}))
