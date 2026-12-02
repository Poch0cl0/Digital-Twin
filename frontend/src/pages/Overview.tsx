import { useLocale } from '@/store/preferences'
import { useEffect, useMemo, useState } from 'react'
import { Dashboard } from '@/components/Dashboard/Dashboard'
import { KPIChart } from '@/components/Charts/KPIChart'
import { FloorPlan2D } from '@/components/FloorPlan2D/FloorPlan2D'
import { FloorPlan3D } from '@/components/FloorPlan2D/FloorPlan3D'
import { ModeSelector } from '@/components/Controls/ModeSelector'
import { useWebSocket, useSimulation, useKpis } from '@/hooks/useWebSocket'
import { useAppStore } from '@/store/useAppStore'
import type { HospitalLayout } from '@/types'

export function OverviewPage() {
  const { t } = useLocale()
  const [view, setView] = useState<'2D' | '3D'>('3D')
  useWebSocket()
  const { status, scenarios, start, stop, changeMode } = useSimulation()
  const { kpis, history } = useKpis()
  const patients = useAppStore((s) => s.patients)
  const setLayout = useAppStore((s) => s.setLayout)
  const layout = useAppStore((s) => s.layout) as HospitalLayout | null

  useEffect(() => {
    fetch('/data/config/hospital_layout.json')
      .then((r) => r.json())
      .then(setLayout)
      .catch(console.error)
  }, [setLayout])

  const boxOccupancy = useMemo(() => {
    const occ: Record<string, number> = {}
    patients.forEach((p) => {
      if (p.assigned_box && p.stage === 'treatment') {
        occ[p.assigned_box] = 1
      }
    })
    return occ
  }, [patients])

  const handleStart = () => {
    const scenarioId = status?.scenario_id || scenarios[0]?.id || 'default_mce'
    start(scenarioId, status?.mode ?? 0)
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-lg font-semibold text-white">{t("Panel de control")}</h2>
          <p className="text-sm text-slate-400">
            {t("Tiempo sim")}: {status?.simulation_time?.toFixed(1) ?? '0'} min ·{' '}
            {t('Pacientes activos')}: {status?.active_patients ?? 0}
          </p>
        </div>
        <ModeSelector
          currentMode={status?.mode ?? 0}
          isRunning={status?.is_running ?? false}
          onModeChange={changeMode}
          onStart={handleStart}
          onStop={stop}
        />
      </div>

      <Dashboard kpis={kpis} />
      <p className="text-sm text-slate-400">{t('Inicia la simulación para ver cómo cambian las colas, la ocupación y el plano. La sombra digital muestra el estado actual, el modo sincronizado estima su evolución y el modo exploratorio permite probar escenarios.')}</p>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="bg-slate-800/30 rounded-xl p-4 border border-slate-700/50">
          <h3 className="text-sm font-medium text-slate-300 mb-4">{t("Evolución temporal")}</h3>
          <KPIChart data={history} />
        </div>
        <section aria-label={t('Plano hospitalario')} className="min-w-0 space-y-2">
          <div className="flex flex-wrap justify-between items-center gap-2">
            <h3 className="font-medium">{t('Plano hospitalario')}</h3>
            <div className="flex gap-2">
              {(['2D', '3D'] as const).map((mode) => (
                <button key={mode} type="button" aria-pressed={view === mode} onClick={() => setView(mode)}
                  className="rounded-md border border-slate-600 px-3 py-1.5 text-sm aria-pressed:bg-blue-600 aria-pressed:text-white">
                  {t(`Vista ${mode}`)}
                </button>
              ))}
            </div>
          </div>
          {view === '3D' && layout
            ? <FloorPlan3D layout={layout} boxOccupancy={boxOccupancy} icuRate={kpis?.icu_occupancy_rate ?? 0} />
            : <FloorPlan2D layout={layout} boxOccupancy={boxOccupancy} saturation={kpis?.saturation_index ?? 0} />}
        </section>
      </div>
    </div>
  )
}
