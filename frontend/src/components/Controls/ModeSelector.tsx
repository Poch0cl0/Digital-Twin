import { useLocale } from '@/store/preferences'
const MODE_LABELS: Record<number, string> = {
  0: 'Digital Shadow',
  1: 'Synchronised DT',
  2: 'Exploratory DT',
}

interface ModeSelectorProps {
  currentMode: number
  isRunning: boolean
  onModeChange: (mode: number) => void
  onStart: () => void
  onStop: () => void
}

export function ModeSelector({
  currentMode,
  isRunning,
  onModeChange,
  onStart,
  onStop,
}: ModeSelectorProps) {
  const { t, dataLabel } = useLocale()
  return (
    <div className="flex flex-wrap items-center gap-3">
      <div className="flex rounded-lg overflow-hidden border border-slate-600">
        {[0, 1, 2].map((mode) => (
          <button
            key={mode}
            onClick={() => onModeChange(mode)}
            className={`px-4 py-2 text-sm font-medium transition-colors ${
              currentMode === mode
                ? 'bg-blue-600 text-white'
                : 'bg-slate-800 text-slate-300 hover:bg-slate-700'
            }`}
          >
            {dataLabel(MODE_LABELS[mode])}
          </button>
        ))}
      </div>
      {isRunning ? (
        <button
          onClick={onStop}
          className="px-4 py-2 bg-red-600 hover:bg-red-500 text-white rounded-lg text-sm font-medium"
        >
          {t("Detener")}
        </button>
      ) : (
        <button
          onClick={onStart}
          className="px-4 py-2 bg-green-600 hover:bg-green-500 text-white rounded-lg text-sm font-medium"
        >
          {t("Iniciar simulación")}
        </button>
      )}
    </div>
  )
}
