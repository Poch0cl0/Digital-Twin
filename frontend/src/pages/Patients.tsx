import { useLocale } from '@/store/preferences'
import { useEffect } from 'react'
import { api } from '@/services/apiClient'
import { useAppStore } from '@/store/useAppStore'

const STAGE_COLORS: Record<string, string> = {
  arrival: 'bg-slate-600',
  triage: 'bg-yellow-600',
  waiting_box: 'bg-orange-600',
  treatment: 'bg-blue-600',
  icu: 'bg-red-600',
  discharge: 'bg-green-600',
  death: 'bg-gray-800',
}

const START_COLORS: Record<string, string> = {
  red: 'text-red-400',
  yellow: 'text-yellow-400',
  green: 'text-green-400',
  black: 'text-gray-500',
}

export function PatientsPage() {
  const { t, dataLabel, resourceName } = useLocale()
  const patients = useAppStore((s) => s.patients)
  const setPatients = useAppStore((s) => s.setPatients)

  useEffect(() => {
    api.getPatients().then(setPatients).catch(console.error)
    const interval = setInterval(() => {
      api.getPatients().then(setPatients).catch(console.error)
    }, 3000)
    return () => clearInterval(interval)
  }, [setPatients])

  return (
    <div>
      <h2 className="text-lg font-semibold text-white mb-4">
        {t("Pacientes")} ({patients.length})
      </h2>
      <p className="mb-4 text-sm text-slate-400">{t('Sigue a los pacientes simulados desde la llegada hasta el alta. START y ESI indican la prioridad de triaje. La gravedad y la supervivencia son estimaciones del modelo.')}</p>
      {patients.length === 0 && <p className="mb-4 text-sm text-slate-400">{t('Inicia una simulación en Resumen para ver pacientes aquí.')}</p>}
      <div className="overflow-x-auto rounded-xl border border-slate-700/50">
        <table className="w-full text-sm">
          <thead className="bg-slate-800/80">
            <tr>
              <th className="px-4 py-3 text-left text-slate-400">ID</th>
              <th className="px-4 py-3 text-left text-slate-400">{t("Etapa")}</th>
              <th className="px-4 py-3 text-left text-slate-400">START</th>
              <th className="px-4 py-3 text-left text-slate-400">ESI</th>
              <th className="px-4 py-3 text-left text-slate-400">{t("Gravedad")}</th>
              <th className="px-4 py-3 text-left text-slate-400">{t("Supervivencia")}</th>
              <th className="px-4 py-3 text-left text-slate-400">{t('Puesto de atención')}</th>
            </tr>
          </thead>
          <tbody>
            {patients.map((p) => (
              <tr key={p.id} className="border-t border-slate-700/30 hover:bg-slate-800/30">
                <td className="px-4 py-2 font-mono text-slate-300">{p.id}</td>
                <td className="px-4 py-2">
                  <span className={`px-2 py-0.5 rounded text-xs text-white ${STAGE_COLORS[p.stage] || 'bg-slate-600'}`}>
                    {dataLabel(p.stage)}
                  </span>
                </td>
                <td className={`px-4 py-2 font-medium ${START_COLORS[p.start_level]}`}>
                  {dataLabel(p.start_level)}
                </td>
                <td className="px-4 py-2 text-slate-300">{p.esi}</td>
                <td className="px-4 py-2 text-slate-300">{(p.severity * 100).toFixed(0)}%</td>
                <td className="px-4 py-2 text-slate-300">{(p.survival_probability * 100).toFixed(0)}%</td>
                <td className="px-4 py-2 text-slate-400">{p.assigned_box ? resourceName(p.assigned_box) : '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
