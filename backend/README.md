# MCEDT Backend

FastAPI backend with hybrid ABS+SD simulation core.

## Setup (PowerShell)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
copy ..\.env.example ..\.env
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
