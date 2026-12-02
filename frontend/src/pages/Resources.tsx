import { useLocale } from '@/store/preferences'
import { useEffect, useState } from 'react'

interface Resource {
  id: string
  family: string
  resource_type: string
  capacity: number
  in_use: number
  utilization: number
}

export function ResourcesPage() {
  const { t, dataLabel } = useLocale()
  const [resources, setResources] = useState<Resource[]>([])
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

  return (
    <div className="space-y-6">
      <h2 className="text-lg font-semibold text-white">{t("Recursos hospitalarios")}</h2>
      <p className="text-sm text-slate-400">{t('Revisa la ocupación de los recursos durante la simulación. La barra indica la proporción de capacidad en uso y las recomendaciones muestran posibles asignaciones.')}</p>
      {resources.length === 0 && <p className="text-sm text-slate-400">{t('Inicia una simulación en Resumen para cargar los recursos.')}</p>}

      <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
        {resources.map((r) => (
          <div key={r.id} className="bg-slate-800/50 rounded-xl p-4 border border-slate-700/50">
            <p className="text-xs text-slate-400 uppercase">{dataLabel(r.family)}</p>
            <p className="font-medium text-white mt-1">{r.id}</p>
            <p className="text-sm text-slate-400">{dataLabel(r.resource_type)}</p>
            <div className="mt-3">
              <div className="flex justify-between text-xs text-slate-400 mb-1">
                <span>{t("Utilización")}</span>
                <span>{(r.utilization * 100).toFixed(0)}%</span>
              </div>
              <div className="h-2 bg-slate-700 rounded-full overflow-hidden">
                <div
                  className="h-full bg-blue-500 rounded-full transition-all"
                  style={{ width: `${Math.min(100, r.utilization * 100)}%` }}
                />
              </div>
            </div>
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
