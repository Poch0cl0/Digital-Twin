import { useLocale } from '@/store/preferences'
import { useEffect, useState } from 'react'
import { api } from '@/services/apiClient'

interface Resource {
  id: string
  family: string
  resource_type: string
  capacity: number
}

export function ResourcesPage() {
  const { t, dataLabel, resourceName } = useLocale()
  const [resources, setResources] = useState<Resource[]>([])
  const [icuRate, setIcuRate] = useState(0)
  const [assigned, setAssigned] = useState(new Set<string>())
  const [recommendations, setRecommendations] = useState<
    Array<{ id: string; patient_id: string; resource_type: string; score: number; status: string }>
  >([])

  useEffect(() => {
    fetch('/api/v1/resources')
      .then((r) => r.json())
      .then(setResources)
      .catch(console.error)
    fetch('/api/v1/allocations/recommendations')
      .then((r) => r.json())
      .then(setRecommendations)
      .catch(console.error)
  }, [])

  useEffect(() => {
    let active = true
    const refresh = () => Promise.all([api.getPatients(), api.getStatus()]).then(([patients, status]) => {
      if (!active) return
      setAssigned(new Set(patients.flatMap((p) => p.assigned_box && p.stage === 'treatment' ? [p.assigned_box] : [])))
      setIcuRate(status.kpis.icu_occupancy_rate)
    }).catch(console.error)
    void refresh()
    const interval = setInterval(refresh, 3000)
    return () => { active = false; clearInterval(interval) }
  }, [])

  return (
    <div className="space-y-6">
      <h2 className="text-lg font-semibold text-white">{t("Recursos hospitalarios")}</h2>
      <p className="text-sm text-slate-400">{t('Consulta los puestos de atención y las camas de cuidados intensivos (UCI). Los puestos muestran la asignación actual y la ocupación de UCI se muestra para toda la unidad.')}</p>
      {resources.length === 0 && <p className="text-sm text-slate-400">{t('Inicia una simulación en Resumen para cargar los recursos.')}</p>}
      {resources.some((r) => r.resource_type === 'icu_bed') && <p className="text-sm font-medium">{t('Ocupación total de UCI')}: {Math.round(icuRate * 100)}%</p>}

      <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
        {resources.map((r) => (
          <div key={r.id} className="bg-slate-800/50 rounded-xl p-4 border border-slate-700/50">
            <p className="text-xs text-slate-400 uppercase">{dataLabel(r.family)}</p>
            <p className="font-medium text-white mt-1">{resourceName(r.id, r.resource_type)}</p>
            <p className="text-sm text-slate-400">{t('Capacidad')}: {r.capacity}</p>
            {r.resource_type === 'ed_box' && <p className="mt-2 text-sm">
              {t(assigned.has(r.id) ? 'Paciente asignado' : 'Sin paciente asignado')}
            </p>}
          </div>
        ))}
      </div>

      {recommendations.length > 0 && (
        <div className="bg-slate-800/30 rounded-xl p-4 border border-slate-700/50">
          <h3 className="text-sm font-medium text-slate-300 mb-3">
            {t("Recomendaciones de asignación (human-in-the-loop)")}
          </h3>
          <div className="space-y-2">
            {recommendations.map((rec) => (
              <div
                key={rec.id}
                className="flex items-center justify-between bg-slate-900/50 rounded-lg px-4 py-2"
              >
                <span className="text-sm text-slate-300">
                  {rec.patient_id} → {dataLabel(rec.resource_type)}
                </span>
                <span className="text-xs text-slate-400">{t('Puntuación')}: {rec.score.toFixed(1)}</span>
                <span className="text-xs px-2 py-0.5 rounded bg-yellow-500/20 text-yellow-400">
                  {dataLabel(rec.status)}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
