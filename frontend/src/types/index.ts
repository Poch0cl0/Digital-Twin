export interface KPIs {
  waiting_time: number
  length_of_stay: number
  icu_occupancy_rate: number
  time_to_triage: number
  resource_utilization: number
  adjusted_mortality_rate: number
  saturation_index: number
  active_patients: number
  simulation_time: number
}

export interface SimulationStatus {
  mode: number
  is_running: boolean
  simulation_time: number
  scenario_id: string
  active_patients: number
  kpis: KPIs
  stage_counts?: Record<string, number>
}

export interface Patient {
  id: string
  stage: string
  start_level: string
  esi: number
  severity: number
  arrival_time: number
  survival_probability: number
  assigned_box?: string | null
}

export interface Scenario {
  id: string
  name: string
  description?: string
}

export interface MonteCarloResult {
  replications: number
  kpis: Record<string, {
    mean: number
    std: number
    ci_lower: number
    ci_upper: number
    min: number
    max: number
  }>
}

export interface HospitalLayout {
  name: string
  width: number
  height: number
  zones: Array<{
    id: string
    name: string
    x: number
    y: number
    width: number
    height: number
    color: string
  }>
  boxes: Array<{
    id: string
    zone: string
    x: number
    y: number
    label: string
  }>
  icu_beds: Array<{ id: string; x: number; y: number }>
}
