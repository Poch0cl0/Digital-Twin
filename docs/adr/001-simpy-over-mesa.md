# ADR-001: SimPy en lugar de Mesa para ABS

## Estado
Aceptado

## Contexto
Mesa 3.4+ requiere Python 3.12+. El entorno de desarrollo usa Python 3.11. Además, el modelo de urgencias se basa en contención de recursos y colas con prioridad, no en grillas espaciales.

## Decisión
Usar SimPy 4.1.2 con agentes propios y máquina de estados.

## Consecuencias
- Compatibilidad con Python 3.11
- Un solo motor de eventos discretos para ABS y sincronización PT-DT
- Mayor control sobre fork de estado y Monte Carlo
- Sin visualización integrada de Mesa (se usa frontend React)
