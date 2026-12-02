import { useState } from 'react'
import { api } from '@/services/apiClient'
import { setPreference, useLocale, type Language } from '@/store/preferences'

interface Recognition {
  lang: string
  onresult: (event: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void
  onerror: (event: { error: string }) => void
  onend: () => void
  start: () => void
}

const browser = window as Window & {
  SpeechRecognition?: new () => Recognition
  webkitSpeechRecognition?: new () => Recognition
}
const Voice = browser.SpeechRecognition ?? browser.webkitSpeechRecognition
const voiceErrors: Record<string, string> = {
  'not-allowed': 'El navegador bloqueó el acceso al micrófono.',
  'audio-capture': 'No se pudo capturar audio. Revisa el micrófono seleccionado en Windows.',
  'no-speech': 'No se detectó voz. Habla después de pulsar el botón.',
  'network': 'El navegador no pudo usar el servicio de transcripción.',
  'service-not-allowed': 'El servicio de transcripción no está disponible en este navegador.',
  'language-not-supported': 'El navegador no puede transcribir el idioma seleccionado.',
}
const voiceError = 'No se pudo iniciar el reconocimiento de voz.'

export function Assistant({ open }: { open: boolean }) {
  const { t, language } = useLocale()
  const [message, setMessage] = useState('')
  const [history, setHistory] = useState<{ prompt: string; reply: string; language: Language }[]>([])
  const [pending, setPending] = useState(false)
  const [listening, setListening] = useState(false)
  const [error, setError] = useState('')

  async function send(prompt: string, source: 'text' | 'voice') {
    if (!prompt.trim()) return
    setPending(true)
    setError('')
    try {
      const result = await api.chat(prompt, language, source)
      if (result.action) setPreference(result.action.type, result.action.value)
      setHistory((previous) => [...previous, { prompt, reply: result.reply, language: result.language }])
      setMessage('')
      if (source === 'voice' && 'speechSynthesis' in window) {
        const reply = new SpeechSynthesisUtterance(result.reply)
        reply.lang = result.language === 'es' ? 'es-CO' : 'en-US'
        window.speechSynthesis.speak(reply)
      }
    } catch {
      setError('No se pudo completar la solicitud.')
    } finally {
      setPending(false)
    }
  }

  function listen() {
    if (!Voice) return
    const speech = new Voice()
    speech.lang = language === 'es' ? 'es-CO' : 'en-US'
    speech.onresult = (event) => void send(event.results[0][0].transcript.slice(0, 500), 'voice')
    speech.onerror = ({ error }) => {
      setListening(false)
      if (error !== 'aborted') setError(voiceErrors[error] ?? voiceError)
    }
    speech.onend = () => setListening(false)
    setError('')
    try {
      setListening(true)
      speech.start()
    } catch {
      setListening(false)
      setError(voiceError)
    }
  }

  if (!open) return null
  return (
    <section aria-label={t('Asistente')} className="mb-6 rounded-xl border border-slate-700/50 bg-slate-800/30 p-4">
      <h2 className="font-medium">{t('Asistente')}</h2>
      <p className="mt-1 text-sm text-slate-400">{t('Escribe o usa el micrófono para preguntar cómo funciona un módulo o cambiar el tema y el idioma.')}</p>
      <p className="mt-1 text-sm text-slate-400">{t('Prueba «Modo oscuro» o «Cambia a inglés».')}</p>
      <div aria-live="polite" className="max-h-64 overflow-auto break-words">
        {history.map((turn, index) => <div key={index} className="mt-3 rounded-lg bg-slate-900/50 px-3 py-2">
          <p className="text-sm text-slate-400">{turn.prompt}</p>
          <p lang={turn.language}>{turn.reply}</p>
        </div>)}
      </div>
      {error && <p role="alert" className="mt-2 text-red-400">{t(error)}</p>}
      <form onSubmit={(event) => { event.preventDefault(); void send(message, 'text') }} className="mt-3 flex flex-wrap gap-2">
        <input aria-label={t('Tu mensaje')} placeholder={t('Tu mensaje')} value={message} onChange={(event) => setMessage(event.target.value)} maxLength={500} required className="min-w-40 flex-1 rounded-lg border border-slate-600 bg-slate-900 px-3 py-2" />
        <button disabled={pending || listening} className="rounded-lg bg-blue-600 px-3 py-2 text-white disabled:opacity-50">{t('Enviar')}</button>
        {Voice && <button type="button" disabled={pending || listening} onClick={listen} className="rounded-lg border border-slate-600 px-3 py-2 disabled:opacity-50">{t(listening ? 'Escuchando…' : 'Hablar')}</button>}
      </form>
    </section>
  )
}
