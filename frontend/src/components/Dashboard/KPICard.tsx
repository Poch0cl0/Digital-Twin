interface KPICardProps {
  label: string
  value: string | number
  unit?: string
  alert?: boolean
}

export function KPICard({ label, value, unit, alert }: KPICardProps) {
  return (
    <div
      className={`rounded-xl p-4 border ${
        alert
          ? 'bg-red-950/50 border-red-500/50'
          : 'bg-slate-800/80 border-slate-700/50'
      }`}
    >
      <p className="text-xs text-slate-400 uppercase tracking-wide">{label}</p>
      <p className={`text-2xl font-bold mt-1 ${alert ? 'text-red-400' : 'text-white'}`}>
        {value}
        {unit && <span className="text-sm text-slate-400 ml-1">{unit}</span>}
      </p>
    </div>
  )
}
