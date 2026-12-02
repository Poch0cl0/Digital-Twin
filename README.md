# MCEDT · Mass Casualty Event Digital Twin

Gemelo digital hospitalario híbrido (ABS + dinámica de sistemas). El panel conserva el plano, las métricas en tiempo real, los pacientes, los recursos y los escenarios What-If. Los tres modos del motor son Sombra digital, Gemelo sincronizado y Gemelo exploratorio.

## Inicio local en Windows

Necesitas Python 3.11 o superior, Node.js 22.12 o superior y PostgreSQL. En tu servidor PostgreSQL, crea un usuario y una base de datos para la aplicación. La configuración local de ejemplo usa el usuario y la base `mcedt`. Configura `DATABASE_URL` en `.env` con los datos de tu servidor. Usa una URL PostgreSQL normal o con `postgresql+asyncpg://`.

Desde la raíz de **Digital-Twin**, en PowerShell:

```powershell
# Crea .env solo si aún no existe y luego edita DATABASE_URL.
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e "./backend[dev,streamlit]"
npm.cmd ci --prefix frontend
```

Abre estas terminales desde la raíz. Cada servidor debe quedar en su propia terminal.

| Servicio | Comando en PowerShell | URL |
| --- | --- | --- |
| FastAPI | `cd backend; ..\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000 --no-access-log` | [OpenAPI](http://localhost:8000/docs) |
| React | `npm.cmd run dev --prefix frontend` | [Panel MCEDT](http://localhost:5173) |
| Streamlit | `cd backend; ..\.venv\Scripts\python.exe -m streamlit run streamlit_app.py` | [Motor Monte Carlo](http://localhost:8501) |

FastAPI aplica las migraciones al iniciar. Los datos de la sesión de simulación activa viven en memoria. Los registros de uso y los registros guardados por la API, como las capturas de indicadores, se almacenan en PostgreSQL.

### Datos de una instalación SQLite anterior

Si tienes un archivo histórico `mcedt.db`, detén la aplicación anterior y ejecuta el importador contra una base PostgreSQL nueva. Lee el archivo en modo de solo lectura y conserva las claves y marcas de tiempo. La importación se revierte si una tabla de destino ya contiene registros.

```powershell
cd backend
..\.venv\Scripts\python.exe -m app.import_sqlite "C:\ruta\mcedt.db"
```

### Arranque con Docker

```powershell
docker compose up --build
```

Compose arranca PostgreSQL, el backend, el panel y Streamlit. El volumen `postgres_data` conserva la base al reiniciar los contenedores.

## Preferencias, asistente y auditoría

El idioma y el tema se guardan en el navegador. En **Asistente**, escribe o di «Modo oscuro», «Modo claro», «Cambia a inglés» o «Switch to Spanish». El reconocimiento de voz requiere un navegador compatible, permiso de micrófono y HTTPS o localhost.

Las órdenes de tema e idioma se ejecutan en el backend. Para activar respuestas de OpenAI a preguntas del laboratorio, agrega `OPENAI_API_KEY` al archivo local `.env` y reinicia FastAPI. El modelo predeterminado es `gpt-4.1-mini` y se configura con `OPENAI_MODEL`. Si la clave está vacía, el asistente usa las respuestas locales.

Con OpenAI activado, el backend envía el texto de la pregunta a la [API Responses de OpenAI](https://developers.openai.com/api/docs/quickstart). Usa datos sintéticos en las preguntas. La clave se guarda en el servidor.

**Bitácora** muestra el historial de ese navegador. PostgreSQL guarda fechas, páginas visitadas, cambios de idioma o tema, operaciones de la API y el canal del asistente. El audio, el contenido de los chats y los datos de pacientes quedan fuera de la bitácora.

## Hosting y datos

El Blueprint [`render.yaml`](render.yaml) prepara dos servicios gratuitos (aplicación web y Streamlit) y PostgreSQL. En [Render](https://dashboard.render.com/select-repo?type=blueprint), selecciona este repositorio y la rama `practica-laboratorio`. El panel de Render muestra las dos URL cuando finaliza el despliegue. La [base gratuita de Render](https://render.com/docs/free) vence a los 30 días.

Los [datasets sintéticos de ejemplo](data/synthetic/) y la [configuración experimental](data/config/) están incluidos en el repositorio. El motor genera sus propias llegadas sintéticas para cada escenario Monte Carlo.

El archivo [default_mce_seed_42.csv](data/synthetic/default_mce_seed_42.csv) contiene las 60 llegadas generadas por el motor al preparar el escenario `default_mce` con semilla 42. Registra el identificador sintético, el minuto de llegada, la gravedad, el nivel START y el tipo de lesión. El motor usa `DataFeeder` y la configuración del escenario para generar estos registros en memoria. El CSV permite consultar y reproducir la población de esa ejecución.

## Pruebas y arquitectura

- Backend desde `backend` con `python -m pytest`.
- Frontend desde la raíz con `npm.cmd run test:run --prefix frontend`.
- [Arquitectura](docs/architecture.md) y [referencias](docs/references.bib).
