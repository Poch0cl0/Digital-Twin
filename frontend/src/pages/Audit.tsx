import { useEffect, useState } from 'react'
import { api, type AuditRow } from '@/services/apiClient'
import { useLocale } from '@/store/preferences'

const labels: Record<string, string> = {
  visit: 'Visita', theme: 'Tema', language: 'Idioma', chat: 'Asistente',
  web: 'Interfaz', voice: 'Voz', text: 'Texto', dark: 'Oscuro', light: 'Claro',
  es: 'Español', en: 'Inglés', '/': 'Resumen', '/patients': 'Pacientes',
  '/resources': 'Recursos', '/scenarios': 'Escenarios', '/audit': 'Bitácora',
}

export function AuditPage() {
  const { t, language } = useLocale()
  const [rows, setRows] = useState<AuditRow[]>([])
  const [error, setError] = useState(false)
  const display = (value: string) => t(labels[value] ?? value)

  async function refresh() {
    setError(false)
    try {
      setRows(await api.audit())
    } catch {
      setError(true)
    }
  }

  useEffect(() => { void refresh() }, [])

  return <section className="space-y-4">
    <div className="flex items-center justify-between gap-2">
      <h2 className="text-lg font-semibold">{t('Bitácora')}</h2>
      <button className="rounded-lg border border-slate-700 px-3 py-2" onClick={refresh}>{t('Actualizar')}</button>
    </div>
    {error && <p role="alert">{t('No se pudo completar la solicitud.')}</p>}
    {!error && rows.length === 0 && <p className="text-slate-400">{t('Aún no hay eventos.')}</p>}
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
