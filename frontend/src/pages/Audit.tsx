import { useEffect, useState } from 'react'
import { api, type AuditRow } from '@/services/apiClient'
import { useLocale } from '@/store/preferences'

const labels: Record<string, string> = {
  visit: 'Visita', theme: 'Tema', language: 'Idioma', chat: 'Asistente',
  web: 'Interfaz', voice: 'Voz', text: 'Texto', dark: 'Oscuro', light: 'Claro',
  es: 'Español', en: 'Inglés', '/': 'Resumen', '/patients': 'Pacientes',
  '/resources': 'Recursos', '/scenarios': 'Escenarios', '/audit': 'Bitácora',
  '/simulation/start': 'Inicio de simulación', '/simulation/stop': 'Fin de simulación',
  '/simulation/monte-carlo': 'Ejecución Monte Carlo', '/simulation/advance': 'Avance de simulación',
  '/simulation/mode/{mode}': 'Cambio de modo', '/simulation/observe': 'Observación del gemelo físico',
  '/kpis/snapshot': 'Captura de indicadores', '/allocations/{allocation_id}/approve': 'Decisión de asignación',
  monte_carlo: 'Ejecución Monte Carlo', surge_mce: 'Escenario de alta demanda',
  '200': 'Correcto (200)',
}

export function AuditPage() {
  const { t, language } = useLocale()
  const [rows, setRows] = useState<AuditRow[]>([])
  const [error, setError] = useState(false)
  const [demo, setDemo] = useState(false)
  const [revision, setRevision] = useState(0)
  const [loading, setLoading] = useState(true)
  const display = (value: string) => t(labels[value] ?? value)

  useEffect(() => {
    let current = true
    setLoading(true)
    setRows([])
    setError(false)
    api.audit(demo).then((events) => {
      if (current) setRows(events)
    }).catch(() => {
      if (current) setError(true)
    }).finally(() => {
      if (current) setLoading(false)
    })
    return () => { current = false }
  }, [demo, revision])

  return <section className="space-y-4">
    <div className="flex items-center justify-between gap-2">
      <h2 className="text-lg font-semibold">{t('Bitácora')}</h2>
      <button className="rounded-lg border border-slate-700 px-3 py-2" disabled={loading} onClick={() => setRevision(revision + 1)}>{t('Actualizar')}</button>
    </div>
    <p className="text-sm text-slate-400">{t('Consulta qué pasó, cuándo ocurrió y desde dónde se registró cada acción. El valor muestra el ajuste aplicado o el resultado de la operación.')}</p>
    <div className="flex flex-wrap gap-2">
      <button aria-pressed={!demo} onClick={() => { if (demo) { setRows([]); setLoading(true); setDemo(false) } }} className="rounded-lg border border-slate-700 px-3 py-2 aria-pressed:bg-blue-600 aria-pressed:text-white">{t('Mi actividad')}</button>
      <button aria-pressed={demo} onClick={() => { if (!demo) { setRows([]); setLoading(true); setDemo(true) } }} className="rounded-lg border border-slate-700 px-3 py-2 aria-pressed:bg-blue-600 aria-pressed:text-white">{t('Datos de demostración')}</button>
    </div>
    <p className="text-sm text-slate-400">{t(demo ? 'Eventos ficticios cargados en PostgreSQL para mostrar cómo se usa el sistema.' : 'Aquí aparece la actividad de este navegador.')}</p>
    {loading && <p role="status" className="text-slate-400">{t('Cargando eventos…')}</p>}
    {error && <p role="alert">{t('No se pudo completar la solicitud.')}</p>}
    {!loading && !error && rows.length === 0 && <p className="text-slate-400">{t('Aún no hay eventos.')}</p>}
    {rows.length > 0 && <div className="overflow-x-auto rounded-xl border border-slate-700/50">
      <table className="w-full text-sm">
        <thead className="bg-slate-800/80"><tr>
          {['Fecha', 'Evento', 'Origen', 'Valor'].map((label) => <th key={label} className="px-4 py-3 text-left">{t(label)}</th>)}
        </tr></thead>
        <tbody>{rows.map((row) => <tr key={row.id} className="border-t border-slate-700/30">
          <td className="px-4 py-2">{new Date(row.occurred_at).toLocaleString(language === 'es' ? 'es-CO' : 'en-US')}</td>
          <td className="px-4 py-2">{display(row.action)}</td>
          <td className="px-4 py-2">{display(row.source)}</td>
          <td className="px-4 py-2">{row.value === null ? '—' : display(row.value)}</td>
        </tr>)}</tbody>
      </table>
    </div>}
  </section>
}
