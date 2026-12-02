import { useEffect, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { Assistant } from './Assistant'
import { api } from '@/services/apiClient'
import { setPreference, useDocumentPreferences, useLocale } from '@/store/preferences'

const NAV = [
  { path: '/', label: 'Resumen' },
  { path: '/patients', label: 'Pacientes' },
  { path: '/scenarios', label: 'Escenarios' },
  { path: '/resources', label: 'Recursos' },
  { path: '/audit', label: 'Bitácora' },
]

export function Layout({ children }: { children: React.ReactNode }) {
  const location = useLocation()
  const { t, language, theme } = useLocale()
  const [assistantOpen, setAssistantOpen] = useState(false)
  const [auditError, setAuditError] = useState(false)
  useDocumentPreferences()

  useEffect(() => {
    api.preference('visit', location.pathname).catch(() => setAuditError(true))
  }, [location.pathname])

  function change(type: 'language' | 'theme', value: string) {
    setPreference(type, value)
    setAuditError(false)
    api.preference(type, value).catch(() => setAuditError(true))
  }

  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-slate-900 border-b border-slate-700/50 px-6 py-4">
        <div className="max-w-7xl mx-auto flex flex-wrap gap-3 items-center justify-between">
          <div>
            <h1 className="text-xl font-bold text-white">MCEDT</h1>
            <p className="text-xs text-slate-400">Mass Casualty Event Digital Twin</p>
          </div>
          <nav className="flex flex-wrap gap-1">
            {NAV.map((item) => (
              <Link
                key={item.path}
                to={item.path}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  location.pathname === item.path
                    ? 'bg-blue-600/20 text-blue-400'
                    : 'text-slate-400 hover:text-white hover:bg-slate-800'
                }`}
              >
                {t(item.label)}
              </Link>
            ))}
          </nav>
          <div className="flex flex-wrap items-center gap-2 text-sm">
            <select aria-label={t('Idioma')} value={language} onChange={(e) => change('language', e.target.value)} className="rounded-lg border border-slate-700 bg-slate-800 p-2">
              <option value="es" lang="es">Español</option>
              <option value="en" lang="en">English</option>
            </select>
            <select aria-label={t('Tema')} value={theme} onChange={(e) => change('theme', e.target.value)} className="rounded-lg border border-slate-700 bg-slate-800 p-2">
              <option value="dark">{t('Oscuro')}</option>
              <option value="light">{t('Claro')}</option>
            </select>
            <button aria-expanded={assistantOpen} onClick={() => setAssistantOpen(!assistantOpen)} className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-2">{t('Asistente')}</button>
          </div>
        </div>
      </header>
      <main className="flex-1 max-w-7xl mx-auto w-full px-6 py-6">
        {auditError && <p role="status" className="mb-4 text-sm text-red-400">{t('No se pudo registrar el evento.')}</p>}
        <Assistant open={assistantOpen} />
        {children}
      </main>
    </div>
  )
}
