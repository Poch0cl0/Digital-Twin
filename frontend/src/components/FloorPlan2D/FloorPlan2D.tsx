import { useLocale } from '@/store/preferences'
import type { HospitalLayout } from '@/types'

interface FloorPlan2DProps {
  layout: HospitalLayout | null
  boxOccupancy: Record<string, number>
  saturation: number
}

function occupancyColor(rate: number): string {
  if (rate >= 0.8) return '#ef4444'
  if (rate >= 0.5) return '#f59e0b'
  if (rate > 0) return '#22c55e'
  return '#475569'
}

export function FloorPlan2D({ layout, boxOccupancy, saturation }: FloorPlan2DProps) {
  const { t, dataLabel, resourceName } = useLocale()
  if (!layout) {
    return (
      <div className="h-96 flex items-center justify-center text-slate-500 bg-slate-800/30 rounded-xl">
        {t("Cargando planta del ED...")}
      </div>
    )
  }

  return (
    <div className="relative bg-slate-900/50 rounded-xl p-4 border border-slate-700/50">
      <div className="flex justify-between items-center mb-3">
        <h3 className="text-sm font-medium text-slate-300">{dataLabel(layout.name)}</h3>
        <span
          className={`text-xs px-2 py-1 rounded-full ${
            saturation > 0.7 ? 'bg-red-500/20 text-red-400' : 'bg-slate-700 text-slate-300'
          }`}
        >
          {t("Saturación")}: {(saturation * 100).toFixed(0)}%
        </span>
      </div>
      <svg
        viewBox={`0 0 ${layout.width} ${layout.height}`}
        className="w-full h-auto max-h-96"
        style={{ background: 'var(--bg-primary)' }}
      >
        {layout.zones.map((zone) => (
          <g key={zone.id}>
            <rect
              x={zone.x}
              y={zone.y}
              width={zone.width}
              height={zone.height}
              fill={zone.color}
              fillOpacity={0.15}
              stroke={zone.color}
              strokeWidth={1}
              rx={4}
            />
            <text
              x={zone.x + zone.width / 2}
              y={zone.y + 16}
              textAnchor="middle"
              fill="var(--chart-label)"
              fontSize={11}
            >
              {dataLabel(zone.name)}
            </text>
          </g>
        ))}
        {layout.boxes.map((box) => {
          const occ = boxOccupancy[box.id] ?? 0
          return (
            <g key={box.id}>
              <title>{resourceName(box.id, 'ed_box')}</title>
              <rect
                x={box.x}
                y={box.y}
                width={60}
                height={50}
                fill={occupancyColor(occ)}
                fillOpacity={0.7}
                stroke="#64748b"
                strokeWidth={1}
                rx={3}
              />
              <text x={box.x + 30} y={box.y + 28} textAnchor="middle" fill="white" fontSize={10}>
                {box.id.replace(/^box_/, '')}
              </text>
            </g>
          )
        })}
        {layout.icu_beds.map((bed) => (
          <circle key={bed.id} cx={bed.x} cy={bed.y} r={12} fill="#dc2626" fillOpacity={0.6} stroke="#fca5a5">
            <title>{resourceName(bed.id, 'icu_bed')}</title>
          </circle>
        ))}
      </svg>
    </div>
  )
}
