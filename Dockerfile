FROM node:22-slim AS frontend
WORKDIR /build
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.11-slim AS python
WORKDIR /app/backend
COPY backend/ ./
COPY data/ /app/data/
RUN pip install --no-cache-dir '.[streamlit]'
CMD ["sh", "-c", "exec python -m uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --no-access-log"]

FROM python AS web
COPY --from=frontend /build/dist /app/frontend/dist
ENV FRONTEND_DIST=/app/frontend/dist
