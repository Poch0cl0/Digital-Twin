import { useEffect } from 'react'
import { api } from '@/services/apiClient'
import { wsClient } from '@/services/wsClient'
import { useAppStore } from '@/store/useAppStore'
import type { SimulationStatus } from '@/types'

export function useWebSocket() {
  const setStatus = useAppStore((s) => s.setStatus)
  const setPatients = useAppStore((s) => s.setPatients)

  useEffect(() => {
    wsClient.connect()
    const unsub = wsClient.subscribe((payload) => {
      setStatus(payload as SimulationStatus)
      if ('patients' in payload && Array.isArray(payload.patients)) {
        setPatients(payload.patients as never)
      }
    })
    return () => {
      unsub()
      wsClient.disconnect()
    }
  }, [setStatus, setPatients])
}

export function useSimulation() {
  const status = useAppStore((s) => s.status)
  const setStatus = useAppStore((s) => s.setStatus)
  const scenarios = useAppStore((s) => s.scenarios)
  const setScenarios = useAppStore((s) => s.setScenarios)

  useEffect(() => {
    api.getScenarios().then(setScenarios).catch(console.error)
    api.getStatus().then(setStatus).catch(console.error)
  }, [setStatus, setScenarios])

  const start = async (scenarioId: string, mode: number) => {
    const result = await api.startSimulation(scenarioId, mode)
    setStatus(result)
  }

  const stop = async () => {
    const result = await api.stopSimulation()
    setStatus(result)
  }

  const changeMode = async (mode: number) => {
    const result = await api.setMode(mode)
    setStatus(result)
  }

  return { status, scenarios, start, stop, changeMode }
}

export function useKpis() {
  const status = useAppStore((s) => s.status)
  const kpiHistory = useAppStore((s) => s.kpiHistory)
  return { kpis: status?.kpis, history: kpiHistory }
}
