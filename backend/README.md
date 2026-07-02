# BSC Platform Backend

Backend base para la plataforma BSC usando FastAPI, SQLAlchemy 2.x, Alembic y PostgreSQL.

## Estructura

- `app/main.py`: instancia FastAPI.
- `app/api`: dependencias y routers versionados.
- `app/core`: configuracion y utilidades de seguridad.
- `app/db`: engine, sesiones y metadata para Alembic.
- `app/models`: modelos SQLAlchemy de las tablas actualmente existentes.
- `app/schemas`: base para esquemas Pydantic.
- `app/repositories`: base para acceso a datos.
- `app/services`: capa de servicios de negocio.
- `alembic`: entorno de migraciones.

## Configuracion

Crear un archivo `.env` en `backend/` tomando como referencia `.env.example`.

## Ejecucion local

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Alembic

El entorno queda preparado, pero no se generaron migraciones iniciales en esta fase.

```bash
cd backend
alembic revision --autogenerate -m "initial schema"
alembic upgrade head
```
