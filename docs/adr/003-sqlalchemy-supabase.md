# ADR-003: SQLAlchemy async con DATABASE_URL conmutable

## Estado
Aceptado

## Contexto
Supabase no está configurado aún. Se necesita desarrollo local inmediato y migración futura sin reescribir código.

## Decisión
SQLAlchemy 2.0 async + Alembic + patrón repositorio. SQLite local por defecto; Postgres (Supabase) cambiando solo DATABASE_URL.

## Consecuencias
- Desarrollo local sin credenciales externas
- Migración a Supabase en 2 pasos (env + alembic upgrade)
- Esquema versionado en el repositorio
