import { useLocale } from '@/store/preferences'
import { KPICard } from './KPICard'
import type { KPIs } from '@/types'

interface DashboardProps {
  kpis: KPIs | undefined
}

export function Dashboard({ kpis }: DashboardProps) {
  const { t } = useLocale()
  if (!kpis) {
    return (
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
        {Array.from({ length: 6 }).map((_, i) => (
          <div key={i} className="h-20 bg-slate-800/50 rounded-xl animate-pulse" />
        ))}
      </div>
    )
  }

  return (
    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
      <KPICard
        label={t("Tiempo de espera")}
        value={kpis.waiting_time.toFixed(1)}
        unit="min"
        alert={kpis.waiting_time > 30}
      />
      <KPICard
        label={t("Tiempo de estancia")}
        value={kpis.length_of_stay.toFixed(1)}
        unit="min"
      />
      <KPICard
        label={t("Ocupación UCI")}
        value={`${(kpis.icu_occupancy_rate * 100).toFixed(0)}`}
        unit="%"
        alert={kpis.icu_occupancy_rate > 0.85}
      />
      <KPICard
        label={t("Tiempo hasta triaje")}
        value={kpis.time_to_triage.toFixed(1)}
        unit="min"
        alert={kpis.time_to_triage > 10}
      />
      <KPICard
        label={t("Utilización recursos")}
        value={`${(kpis.resource_utilization * 100).toFixed(0)}`}
        unit="%"
      />
      <KPICard
        label={t("Mortalidad ajustada")}
        value={`${(kpis.adjusted_mortality_rate * 100).toFixed(1)}`}
        unit="%"
        alert={kpis.adjusted_mortality_rate > 0.1}
      />
    </div>
  )
}
