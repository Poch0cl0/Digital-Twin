# Arquitectura MCEDT

## Visión general

MCEDT implementa un Digital Twin híbrido para departamentos de emergencia durante eventos de víctimas masivas, siguiendo la arquitectura de tres modos de Moyaux et al. (2023).

## Componentes

### Núcleo de simulación (`backend/simulation/`)

| Módulo | Responsabilidad |
|--------|----------------|
| `core/` | Estado serializable (SimState), reloj, RNG, dominio |
| `agents/` | Agentes ABS: pacientes, médicos, enfermeras, admin |
| `resources/` | Pools SimPy y allocator con scoring clínico |
| `sd/` | System Dynamics: stocks, flujos, integrador RK4 |
| `coupling.py` | Acoplamiento bidireccional ABS ↔ SD |
| `sync_manager.py` | Transiciones ds_* / sim_* |
| `modes/` | Implementación de los 3 modos operativos |
| `monte_carlo.py` | Réplicas paralelas para modo exploratorio |

### Backend API (`backend/app/`)

- FastAPI con lifespan async
- WebSocket `/ws/state` para KPIs en tiempo real
- Repositorios SQLAlchemy y migraciones Alembic para PostgreSQL
- Bitácora de actividad por sesión de navegador
- Orquestador asyncio que coordina simulación y broadcast

### Frontend (`frontend/`)

- Dashboard de KPIs con alertas de saturación
- Planta 2D SVG con heatmap de ocupación
- Selector de modos 0/1/2
- Vista Monte Carlo con intervalos de confianza

## Flujo de datos

```
Physical Twin (sintético) → DataFeeder → SyncManager
                                              ↓
                                    HybridSimulator
                                    ↙            ↘
                              ABS (SimPy)    SD (RK4)
                                    ↘            ↙
                                      CouplingBridge
                                              ↓
                              Orchestrator → WebSocket → Dashboard
```

## Modos operativos

1. **Digital Shadow (0)**: Observa y refleja el PT sin simular futuro
2. **Synchronised DT (1)**: Fork + avance predictivo + reconciliación
3. **Exploratory DT (2)**: Monte Carlo con N réplicas independientes

## Decisiones de diseño

Ver `docs/adr/` para ADRs detallados sobre SimPy vs Mesa, integrador propio vs PySD, y SQLAlchemy vs supabase-py.
