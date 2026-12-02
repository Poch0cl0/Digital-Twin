import { useLocale } from '@/store/preferences'
import { useState } from 'react'
import { api } from '@/services/apiClient'
import { useAppStore } from '@/store/useAppStore'
import { useSimulation } from '@/hooks/useWebSocket'

export function ScenariosPage() {
  const { t, dataLabel } = useLocale()
  const { scenarios } = useSimulation()
  const monteCarloResult = useAppStore((s) => s.monteCarloResult)
  const setMonteCarloResult = useAppStore((s) => s.setMonteCarloResult)
  const [selected, setSelected] = useState('default_mce')
  const [loading, setLoading] = useState(false)
  const [replications, setReplications] = useState(10)

  const runMonteCarlo = async () => {
    setLoading(true)
    try {
      const result = await api.runMonteCarlo(selected, replications, 60)
      setMonteCarloResult(result)
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <h2 className="text-lg font-semibold text-white">{t("Escenarios What-If")}</h2>
      <p className="text-sm text-slate-400">{t('Elige un escenario y ejecuta varias réplicas para comparar resultados posibles. La media resume las réplicas y el intervalo del 95 % estima la incertidumbre de esa media.')}</p>

      <div className="grid md:grid-cols-3 gap-4">
        {scenarios.map((s) => (
          <button
            key={s.id}
            onClick={() => setSelected(s.id)}
            className={`text-left p-4 rounded-xl border transition-colors ${
              selected === s.id
                ? 'border-blue-500 bg-blue-500/10'
                : 'border-slate-700 bg-slate-800/50 hover:border-slate-600'
            }`}
          >
            <h3 className="font-medium text-white">{dataLabel(s.name)}</h3>
            <p className="text-sm text-slate-400 mt-1">{s.description && dataLabel(s.description)}</p>
          </button>
        ))}
      </div>

      <div className="bg-slate-800/30 rounded-xl p-6 border border-slate-700/50">
        <h3 className="text-sm font-medium text-slate-300 mb-4">{t("Simulación Monte Carlo")}</h3>
        <div className="flex flex-wrap items-end gap-4">
          <div>
            <label className="text-xs text-slate-400 block mb-1">{t("Réplicas")}</label>
            <input
              type="number"
              value={replications}
              onChange={(e) => setReplications(Number(e.target.value))}
              min={1}
              max={100}
              className="bg-slate-900 border border-slate-600 rounded-lg px-3 py-2 text-white w-24"
            />
          </div>
          <button
            onClick={runMonteCarlo}
            disabled={loading}
            className="px-4 py-2 bg-purple-600 hover:bg-purple-500 disabled:opacity-50 text-white rounded-lg text-sm font-medium"
          >
            {loading ? t("Ejecutando...") : t("Ejecutar Monte Carlo")}
          </button>
        </div>

        {monteCarloResult && (
          <div className="mt-6 overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-slate-400">
                  <th className="text-left py-2">KPI</th>
                  <th className="text-right py-2">{t("Media")}</th>
                  <th className="text-right py-2">{t("IC 95%")}</th>
                  <th className="text-right py-2">Min</th>
                  <th className="text-right py-2">Max</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(monteCarloResult.kpis).map(([key, val]) => (
                  <tr key={key} className="border-t border-slate-700/30">
                    <td className="py-2 text-slate-300">{dataLabel(key)}</td>
                    <td className="py-2 text-right text-white">{val.mean.toFixed(2)}</td>
                    <td className="py-2 text-right text-slate-400">
                      [{val.ci_lower.toFixed(2)}, {val.ci_upper.toFixed(2)}]
                    </td>
                    <td className="py-2 text-right text-slate-400">{val.min.toFixed(2)}</td>
                    <td className="py-2 text-right text-slate-400">{val.max.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p className="text-xs text-slate-500 mt-2">
              {monteCarloResult.replications} {t("réplicas completadas")}
            </p>
          </div>
        )}
      </div>
    </div>
  )
}
