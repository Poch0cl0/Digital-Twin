# Guía de usuario MCEDT

## Inicio

1. Inicia backend y frontend (ver README.md)
2. Abre http://localhost:5173
3. Selecciona un modo operativo y pulsa **Iniciar simulación**

## Modos operativos

### Digital Shadow (Modo 0)
Monitorea el estado actual del departamento de emergencias. Los KPIs se actualizan en tiempo real vía WebSocket. Usa este modo para observar la saturación actual.

### Synchronised DT (Modo 1)
Ejecuta una simulación predictiva a partir del estado actual. Permite proyectar KPIs a corto plazo y recibir alertas predictivas de saturación.

### Exploratory DT (Modo 2)
Configura escenarios "what-if" y ejecuta simulaciones Monte Carlo. Compara estrategias de asignación de recursos con intervalos de confianza del 95%.

## Dashboard

El panel principal muestra 6 KPIs clave:
- **Tiempo de espera**: minutos en cola
- **Tiempo de estancia**: duración total en el ED
- **Ocupación UCI**: porcentaje de camas UCI ocupadas
- **Tiempo hasta triaje**: minutos desde llegada hasta clasificación START
- **Utilización de recursos**: personal e infraestructura
- **Mortalidad ajustada**: tasa ajustada por gravedad

Las tarjetas en rojo indican umbrales críticos superados.

## Planta 2D

La vista de planta muestra:
- Zonas del ED coloreadas por área funcional
- Boxes de tratamiento con heatmap de ocupación (verde → amarillo → rojo)
- Camas UCI

## Escenarios

En la pestaña **Escenarios** puedes:
1. Seleccionar un escenario MCE predefinido
2. Configurar número de réplicas Monte Carlo
3. Ejecutar y comparar resultados con bandas de confianza

## Asignación de recursos

El sistema genera recomendaciones de asignación basadas en prioridad clínica. Cada recomendación requiere aprobación explícita (human-in-the-loop) antes de aplicarse.

## Alertas de saturación

Cuando el índice de saturación supera 70%, la planta 2D y las tarjetas de KPI muestran alertas visuales.
