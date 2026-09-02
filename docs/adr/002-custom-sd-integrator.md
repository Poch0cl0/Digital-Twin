# ADR-002: Integrador SD propio en lugar de PySD

## Estado
Aceptado

## Contexto
PySD está diseñado para cargar modelos Vensim/XMILE existentes. MCEDT necesita acoplamiento bidireccional ABS↔SD en cada paso de simulación.

## Decisión
Implementar integrador RK4/Euler sobre diccionario de stocks en ~150 líneas de NumPy.

## Consecuencias
- Control total sobre ecuaciones y acoplamiento
- Sin dependencia de archivos .mdl externos
- Fácil de testear (estabilidad numérica verificada)
