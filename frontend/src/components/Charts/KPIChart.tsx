import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts'

interface KPIChartProps {
  data: Array<{
    time: number
    waiting_time: number
    saturation_index: number
    icu_occupancy_rate: number
  }>
}

export function KPIChart({ data }: KPIChartProps) {
  if (data.length === 0) {
    return (
      <div className="h-64 flex items-center justify-center text-slate-500">
        Esperando datos de simulación...
      </div>
    )
  }

  const chartData = data.map((d) => ({
    ...d,
    saturation: +(d.saturation_index * 100).toFixed(1),
    icu: +(d.icu_occupancy_rate * 100).toFixed(1),
  }))

  return (
    <ResponsiveContainer width="100%" height={280}>
      <LineChart data={chartData}>
        <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
        <XAxis dataKey="time" stroke="#94a3b8" fontSize={12} label={{ value: 'min', position: 'insideBottom', offset: -5 }} />
        <YAxis stroke="#94a3b8" fontSize={12} />
        <Tooltip
          contentStyle={{ background: '#1e293b', border: '1px solid #475569', borderRadius: 8 }}
        />
        <Legend />
        <Line type="monotone" dataKey="waiting_time" stroke="#3b82f6" name="Espera (min)" dot={false} />
        <Line type="monotone" dataKey="saturation" stroke="#f59e0b" name="Saturación (%)" dot={false} />
        <Line type="monotone" dataKey="icu" stroke="#ef4444" name="UCI (%)" dot={false} />
      </LineChart>
    </ResponsiveContainer>
  )
}
