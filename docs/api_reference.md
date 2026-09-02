# Referencia API

Base URL: `http://localhost:8000/api/v1`

## Simulación

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/simulation/start` | Iniciar simulación |
| POST | `/simulation/stop` | Detener simulación |
| GET | `/simulation/status` | Estado actual |
| POST | `/simulation/advance` | Avanzar N minutos |
| POST | `/simulation/mode/{mode}` | Cambiar modo (0/1/2) |
| POST | `/simulation/observe` | Aplicar snapshot del PT |
| POST | `/simulation/monte-carlo` | Ejecutar Monte Carlo |

### POST /simulation/start

```json
{
  "scenario_id": "default_mce",
  "mode": 0,
  "seed": 42
}
```

### POST /simulation/monte-carlo

```json
{
  "scenario_id": "default_mce",
  "n_replications": 100,
  "horizon": 120.0
}
```

## Pacientes

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/patients` | Listar pacientes |

## Recursos

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/resources` | Listar recursos |

## KPIs

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/kpis/current` | KPIs actuales |
| POST | `/kpis/snapshot` | Guardar snapshot en BD |

## Escenarios

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/scenarios` | Listar escenarios MCE |

## Asignaciones

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/allocations/recommendations` | Recomendaciones pendientes |
| POST | `/allocations/{id}/approve` | Aprobar/rechazar asignación |

## WebSocket

`ws://localhost:8000/ws/state`

Mensajes entrantes:
- `{"type": "ping"}` → responde `pong`
- `{"type": "get_status"}` → envía estado actual

Mensajes salientes:
- `connected` — al conectar
- `state_update` — KPIs y pacientes actualizados
- `monte_carlo_complete` — resultados Monte Carlo
