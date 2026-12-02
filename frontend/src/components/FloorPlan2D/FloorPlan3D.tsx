import { useId, useState } from 'react'
import { useLocale } from '@/store/preferences'
import type { HospitalLayout } from '@/types'

type Point = [number, number, number]
type Solid = { id: string; x: number; y: number; w: number; d: number; h: number; color: string; label?: string }

export function FloorPlan3D({ layout, boxOccupancy, icuRate }: {
  layout: HospitalLayout; boxOccupancy: Record<string, number>; icuRate: number
}) {
  const { t, dataLabel, resourceName } = useLocale()
  const [angle, setAngle] = useState(-25)
  const [zoom, setZoom] = useState(100)
  const titleId = useId()
  const radians = angle * Math.PI / 180
  const cos = Math.cos(radians)
  const sin = Math.sin(radians)
  const scale = 560 * zoom / 100 / Math.hypot(layout.width, layout.height)
  const button = 'rounded-md border border-slate-600 px-3 py-1.5 text-sm'

  function project([x, y, z]: Point): Point {
    const dx = x - layout.width / 2
    const dy = y - layout.height / 2
    const depth = sin * dx + cos * dy
    return [320 + (cos * dx - sin * dy) * scale, 195 + (depth * 0.63 - z * 0.78) * scale,
      depth * 0.78 + z * 0.63]
  }

  function draw(solid: Solid) {
    const { x, y, w, d, h, color, label } = solid
    const vertices: Point[] = [
      [x, y, 0], [x + w, y, 0], [x + w, y + d, 0], [x, y + d, 0],
      [x, y, h], [x + w, y, h], [x + w, y + d, h], [x, y + d, h],
    ]
    const points = vertices.map(project)
    const faces = [
      [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7],
    ]
    const top = project([x + w / 2, y + d / 2, h])
    return <g key={solid.id}>
      {label && <title>{label}</title>}
      {faces.map((face) => ({ face, depth: face.reduce((sum, i) => sum + points[i][2], 0) }))
        .sort((a, b) => a.depth - b.depth)
        .map(({ face }) => (
          <polygon key={face[0] + ':' + face[1]} points={face.map((i) => points[i].slice(0, 2).join(',')).join(' ')}
            fill={color} stroke="var(--chart-grid)" strokeWidth="1"
            style={{ filter: face[0] === 4 ? undefined : 'brightness(.68)' }} />
        ))}
      {label && <text x={top[0]} y={top[1] - 4} textAnchor="middle" className="floor-3d-label">
        {solid.id.replace(/^.*_/, '')}
      </text>}
    </g>
  }

  const solids: Solid[] = [
    ...layout.boxes.map((box) => ({
      id: box.id, x: box.x, y: box.y, w: 56, d: 38, h: 30,
      color: boxOccupancy[box.id] ? '#dc614e' : '#3a938b',
      label: resourceName(box.id, 'ed_box'),
    })),
    ...layout.icu_beds.map((bed) => ({
      id: bed.id, x: bed.x - 16, y: bed.y - 8, w: 32, d: 18, h: 26, color: '#7556bf',
      label: resourceName(bed.id, 'icu_bed'),
    })),
  ]
  solids.sort((a, b) => project([a.x + a.w / 2, a.y + a.d / 2, 0])[2]
    - project([b.x + b.w / 2, b.y + b.d / 2, 0])[2])
  const occupied = layout.boxes.filter((box) => boxOccupancy[box.id]).length

  return <div className="rounded-xl border border-slate-700/50 bg-slate-900/50 p-4 space-y-3">
    <div className="flex flex-wrap items-center justify-between gap-2">
      <h3 className="text-sm font-medium text-slate-300">{dataLabel(layout.name)}</h3>
      <div className="flex flex-wrap gap-2">
        <button className={button} type="button" aria-label={t('Girar a la izquierda')} onClick={() => setAngle((a) => a - 30)}>↶</button>
        <button className={button} type="button" aria-label={t('Girar a la derecha')} onClick={() => setAngle((a) => a + 30)}>↷</button>
        <button className={button} type="button" aria-label={t('Alejar')} disabled={zoom <= 70} onClick={() => setZoom((z) => z - 15)}>−</button>
        <button className={button} type="button" aria-label={t('Acercar')} disabled={zoom >= 130} onClick={() => setZoom((z) => z + 15)}>+</button>
        <button className={button} type="button" onClick={() => { setAngle(-25); setZoom(100) }}>{t('Restablecer vista')}</button>
      </div>
    </div>
    <svg viewBox="0 0 640 390" role="img" aria-labelledby={titleId} className="w-full rounded-lg" style={{ background: 'var(--bg-primary)' }}>
      <title id={titleId}>{t('Plano 3D de urgencias')}</title>
      <polygon points={([[0, 0, 0], [layout.width, 0, 0], [layout.width, layout.height, 0], [0, layout.height, 0]] as Point[])
        .map((p) => project(p).slice(0, 2).join(',')).join(' ')} fill="var(--bg-secondary)" stroke="var(--chart-grid)" />
      {layout.zones.map((zone) => {
        const { x, y, width, height } = zone
        const corners: Point[] = [[x, y, 1], [x + width, y, 1], [x + width, y + height, 1], [x, y + height, 1]]
        const label = project([x + width / 2, y + height - 16, 2])
        return <g key={zone.id}>
          <polygon points={corners.map((p) => project(p).slice(0, 2).join(',')).join(' ')} fill={zone.color} fillOpacity=".22" stroke={zone.color} />
          <text x={label[0]} y={label[1]} textAnchor="middle" fill="var(--app-text)" fontSize="12">{dataLabel(zone.name)}</text>
        </g>
      })}
      {solids.map(draw)}
    </svg>
    <div className="flex flex-wrap gap-x-4 gap-y-1 text-sm text-slate-300">
      <span>🟩 {t('Puestos sin paciente asignado')} {layout.boxes.length - occupied}</span>
      <span>🟥 {t('Puestos con pacientes asignados')} {occupied}</span>
      <span>🟪 {t('Ocupación total de UCI')} {Math.round(icuRate * 100)}%</span>
    </div>
  </div>
}
