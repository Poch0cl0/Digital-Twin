import { useEffect } from 'react'
import { create } from 'zustand'

export type Language = 'es' | 'en'
export type Theme = 'light' | 'dark'

const english: Record<string, string> = {
  "Resumen": "Overview",
  "Panel de control": "Control panel",
  "Tiempo sim": "Simulation time",
  "Pacientes activos": "Active patients",
  "Evolución temporal": "Time series",
  "Pacientes": "Patients",
  "Etapa": "Stage",
  "Gravedad": "Severity",
  "Supervivencia": "Survival",
  "Box": "Treatment bay",
  "Recursos hospitalarios": "Hospital resources",
  "Utilización": "Utilization",
  "Recomendaciones de asignación (human-in-the-loop)": "Allocation recommendations (human-in-the-loop)",
  "Puntuación": "Score",
  "Escenarios What-If": "What-if scenarios",
  "Simulación Monte Carlo": "Monte Carlo simulation",
  "Réplicas": "Replications",
  "Ejecutando...": "Running...",
  "Ejecutar Monte Carlo": "Run Monte Carlo",
  "Media": "Mean",
  "IC 95%": "95% CI",
  "réplicas completadas": "replications completed",
  "Detener": "Stop",
  "Iniciar simulación": "Start simulation",
  "Tiempo de espera": "Waiting time",
  "Tiempo de estancia": "Length of stay",
  "Ocupación UCI": "ICU occupancy",
  "Tiempo hasta triaje": "Time to triage",
  "Utilización recursos": "Resource utilization",
  "Mortalidad ajustada": "Adjusted mortality",
  "Esperando datos de simulación...": "Waiting for simulation data...",
  "Espera (min)": "Wait (min)",
  "Saturación (%)": "Saturation (%)",
  "UCI (%)": "ICU (%)",
  "Cargando planta del ED...": "Loading emergency department floor plan...",
  "Saturación": "Saturation",
  "Escenarios": "Scenarios",
  "Recursos": "Resources",
  "Bitácora": "Audit log",
  "Tema": "Theme",
  "Oscuro": "Dark",
  "Claro": "Light",
  "Asistente": "Assistant",
  "Tu mensaje": "Your message",
  "Enviar": "Send",
  "Hablar": "Speak",
  "Escuchando…": "Listening…",
  "Prueba «Modo oscuro» o «Cambia a inglés».": "Try “Dark mode” or “Switch to Spanish”.",
  "No se pudo completar la solicitud.": "The request failed.",
  "El navegador bloqueó el acceso al micrófono.": "The browser blocked microphone access.",
  "No se pudo capturar audio. Revisa el micrófono seleccionado en Windows.": "Audio capture failed. Check the selected microphone in Windows.",
  "No se detectó voz. Habla después de pulsar el botón.": "No speech was detected. Speak after pressing the button.",
  "El navegador no pudo usar el servicio de transcripción.": "The browser could not use its transcription service.",
  "El servicio de transcripción no está disponible en este navegador.": "The transcription service is unavailable in this browser.",
  "El navegador no puede transcribir el idioma seleccionado.": "The browser cannot transcribe the selected language.",
  "No se pudo iniciar el reconocimiento de voz.": "Speech recognition could not start.",
  "Actualizar": "Refresh",
  "Fecha": "Date",
  "Evento": "Event",
  "Origen": "Source",
  "Valor": "Value",
  "Aún no hay eventos.": "No events yet.",
  "Visita": "Visit",
  "Idioma": "Language",
  "Voz": "Voice",
  "Texto": "Text",
  "Interfaz": "Interface",
  "Español": "Spanish",
  "Inglés": "English",
  "No se pudo registrar el evento.": "The event could not be recorded."
}

const spanishData: Record<string, string> = {
  "Default MCE": "IMV predeterminado",
  "Surge MCE": "IMV de alta demanda",
  "Moderate MCE": "IMV moderado",
  "60 victims arriving over 30 minutes": "60 víctimas en 30 minutos",
  "100 victims in 20 minutes - high severity": "100 víctimas en 20 minutos, gravedad alta",
  "40 victims over 45 minutes": "40 víctimas en 45 minutos",
  "Digital Shadow": "Sombra digital",
  "Synchronised DT": "Gemelo sincronizado",
  "Exploratory DT": "Gemelo exploratorio",
  "arrival": "Llegada",
  "triage": "Triaje",
  "waiting_box": "Espera de box",
  "immediate_resus": "Reanimación inmediata",
  "treatment": "Tratamiento",
  "imaging": "Imágenes diagnósticas",
  "surgery": "Cirugía",
  "icu": "UCI",
  "discharge": "Alta",
  "death": "Fallecimiento",
  "red": "Rojo",
  "yellow": "Amarillo",
  "green": "Verde",
  "black": "Negro",
  "pending": "Pendiente",
  "approved": "Aprobada",
  "rejected": "Rechazada",
  "applied": "Aplicada",
  "Emergency Department - Level 1 Trauma": "Urgencias - Trauma de nivel 1",
  "Entrance": "Entrada",
  "Triage": "Triaje",
  "Resuscitation": "Reanimación",
  "Treatment Zone A": "Zona de atención A",
  "Treatment Zone B": "Zona de atención B",
  "Imaging": "Imágenes diagnósticas",
  "ICU Access": "Acceso a UCI",
  "waiting_time": "Tiempo de espera",
  "length_of_stay": "Tiempo de estancia",
  "icu_occupancy_rate": "Ocupación UCI",
  "time_to_triage": "Tiempo hasta triaje",
  "resource_utilization": "Utilización de recursos",
  "adjusted_mortality_rate": "Mortalidad ajustada",
  "saturation_index": "Índice de saturación",
  "human": "Personal",
  "infrastructure": "Infraestructura",
  "equipment": "Equipos",
  "logistics": "Logística",
  "doctor": "Médico",
  "nurse": "Enfermería",
  "admin": "Administración",
  "ed_box": "Box de urgencias",
  "icu_bed": "Cama de UCI",
  "or_room": "Quirófano",
  "triage_station": "Puesto de triaje",
  "ventilator": "Ventilador",
  "monitor": "Monitor",
  "medication": "Medicamentos",
  "blood": "Sangre",
  "supplies": "Suministros"
}
const englishData: Record<string, string> = {
  waiting_box: 'Waiting for a bay',
  immediate_resus: 'Immediate resuscitation',
  ed_box: 'Emergency bay',
  icu_bed: 'ICU bed',
  or_room: 'Operating room',
}

const usePreferences = create<{ language: Language; theme: Theme }>(() => ({
  language: localStorage.getItem('mcedt-language') === 'en' ? 'en' : 'es',
  theme: localStorage.getItem('mcedt-theme') === 'light' ? 'light' : 'dark',
}))

export function setPreference(type: 'language' | 'theme', value: string) {
  if (type === 'language' && (value === 'es' || value === 'en')) {
    usePreferences.setState({ language: value })
    localStorage.setItem('mcedt-language', value)
  }
  if (type === 'theme' && (value === 'light' || value === 'dark')) {
    usePreferences.setState({ theme: value })
    localStorage.setItem('mcedt-theme', value)
  }
}

export function useLocale() {
  const { language, theme } = usePreferences()
  const t = (text: string) => language === 'en' ? english[text] ?? text : text
  const dataLabel = (text: string) => (language === 'es' ? spanishData : englishData)[text] ?? text.replaceAll('_', ' ')
  return { language, theme, t, dataLabel }
}

export function useDocumentPreferences() {
  const { language, theme } = usePreferences()
  useEffect(() => {
    document.documentElement.lang = language
    document.documentElement.dataset.theme = theme
  }, [language, theme])
}
