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
  "No se pudo registrar el evento.": "The event could not be recorded.",
  "Inicio de simulación": "Simulation started",
  "Fin de simulación": "Simulation stopped",
  "Ejecución Monte Carlo": "Monte Carlo run",
  "Avance de simulación": "Simulation advanced",
  "Cambio de modo": "Mode changed",
  "Observación del gemelo físico": "Physical twin observation",
  "Captura de indicadores": "KPI snapshot",
  "Decisión de asignación": "Allocation decision",
  "Escenario de alta demanda": "High-demand scenario",
  "Vista 2D": "2D view",
  "Vista 3D": "3D view",
  "Plano hospitalario": "Hospital floor plan",
  "Plano 3D de urgencias": "3D emergency department floor plan",
  "Girar a la izquierda": "Rotate left",
  "Girar a la derecha": "Rotate right",
  "Alejar": "Zoom out",
  "Acercar": "Zoom in",
  "Restablecer vista": "Reset view",
  "Puesto de atención": "Treatment bay",
  "Cama de UCI": "ICU bed",
  "Puestos sin paciente asignado": "Bays without an assigned patient",
  "Puestos con pacientes asignados": "Bays with assigned patients",
  "Ocupación total de UCI": "Overall ICU occupancy",
  "Capacidad": "Capacity",
  "Paciente asignado": "Patient assigned",
  "Sin paciente asignado": "No patient assigned",
  "Correcto (200)": "Success (200)",
  "Mi actividad": "My activity",
  "Escribe o usa el micrófono para preguntar cómo funciona un módulo o cambiar el tema y el idioma.": "Type or use the microphone to ask how a module works or change the theme and language.",
  "Datos de demostración": "Demo data",
  "Cargando eventos…": "Loading events…",
  "Consulta qué pasó, cuándo ocurrió y desde dónde se registró cada acción. El valor muestra el ajuste aplicado o el resultado de la operación.": "See what happened, when it happened, and where each action was recorded. The value shows the setting applied or the result of the operation.",
  "Eventos ficticios cargados en PostgreSQL para mostrar cómo se usa el sistema.": "Fictional events loaded into PostgreSQL to demonstrate how the system is used.",
  "Aquí aparece la actividad de este navegador.": "This shows activity from this browser.",
  "Inicia la simulación para ver cómo cambian las colas, la ocupación y el plano. La sombra digital muestra el estado actual, el modo sincronizado estima su evolución y el modo exploratorio permite probar escenarios.": "Start the simulation to see queues, occupancy, and the floor plan change. Digital Shadow shows the current state, Synchronised DT estimates how it could evolve, and Exploratory DT lets you test scenarios.",
  "Sigue a los pacientes simulados desde la llegada hasta el alta. START y ESI indican la prioridad de triaje. La gravedad y la supervivencia son estimaciones del modelo.": "Follow simulated patients from arrival to discharge. START and ESI indicate triage priority. Severity and survival are model estimates.",
  "Inicia una simulación en Resumen para ver pacientes aquí.": "Start a simulation in Overview to see patients here.",
  "Consulta los puestos de atención y las camas de cuidados intensivos (UCI). Los puestos muestran la asignación actual y la ocupación de UCI se muestra para toda la unidad.": "Review treatment bays and intensive care unit (ICU) beds. Bays show current assignments, and ICU occupancy is shown for the entire unit.",
  "Inicia una simulación en Resumen para cargar los recursos.": "Start a simulation in Overview to load resources.",
  "Elige un escenario y ejecuta varias réplicas para comparar resultados posibles. La media resume las réplicas y el intervalo del 95 % estima la incertidumbre de esa media.": "Choose a scenario and run several replications to compare possible outcomes. The mean summarises the runs, and the 95% interval estimates uncertainty around that mean."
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
  const resourceName = (id: string, type?: string) => {
    const match = /^(box|icu)_(\d+)$/.exec(id)
    if (match) return `${t(match[1] === 'box' ? 'Puesto de atención' : 'Cama de UCI')} ${match[2]}`
    return type ? `${dataLabel(type)} · ${id}` : dataLabel(id)
  }
  return { language, theme, t, dataLabel, resourceName }
}

export function useDocumentPreferences() {
  const { language, theme } = usePreferences()
  useEffect(() => {
    document.documentElement.lang = language
    document.documentElement.dataset.theme = theme
  }, [language, theme])
}
