"""
Reset the local BSC GEN database to a fresh-install state.

Run from the backend directory:
    .\.venv\Scripts\python.exe scripts/reset_local_database.py --yes
"""

from __future__ import annotations

import sys
from pathlib import Path
from urllib.parse import urlparse

from sqlalchemy import text
from sqlalchemy.exc import OperationalError

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.config import get_settings  # noqa: E402
from app.db.database import SessionLocal  # noqa: E402


RESET_TABLES = [
    "audit_logs",
    "notifications",
    "alerts",
    "evidences",
    "followup_variable_values",
    "indicator_results",
    "followup_submissions",
    "indicator_followup_periods",
    "strategic_action_updates",
    "strategic_actions",
    "resource_gaps",
    "resources",
    "indicator_variables",
    "indicators",
    "key_results",
    "objectives",
    "perspectives",
    "strategic_periods",
    "users",
    "areas",
]

VALID_LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}

FINAL_CHECKS = {
    "Objetivos SMART": "objectives",
    "KR": "key_results",
    "Indicadores": "indicators",
    "Variables de indicadores": "indicator_variables",
    "Metas por periodo": "indicator_followup_periods",
    "Seguimientos": "followup_submissions",
    "Resultados": "indicator_results",
    "Evidencias": "evidences",
    "Alertas": "alerts",
    "Registros de auditoria operativa": "audit_logs",
    "Acciones estrategicas": "strategic_actions",
    "Actualizaciones de acciones": "strategic_action_updates",
    "Recursos o brechas vinculados a la operacion": "resource_gaps",
}


def parse_database_url() -> dict[str, str | int | None]:
    parsed = urlparse(get_settings().DATABASE_URL.replace("+psycopg", ""))
    return {
        "host": parsed.hostname,
        "port": parsed.port,
        "database": parsed.path.lstrip("/"),
    }


def identify_environment(host: str | None, database: str | None) -> str:
    normalized_host = (host or "").strip().lower()
    normalized_database = (database or "").strip().lower()

    if normalized_host in VALID_LOCAL_HOSTS:
        return "local"
    if "prod" in normalized_host or "prod" in normalized_database:
        return "production"
    if any(token in normalized_host for token in ("qa", "test", "dev", "staging")):
        return "non-production"
    return "unknown"


def inspect_connection() -> dict[str, str | int | None]:
    config = parse_database_url()
    environment = identify_environment(config["host"], config["database"])

    with SessionLocal() as db:
        row = db.execute(
            text(
                """
                SELECT
                    current_database(),
                    current_user,
                    COALESCE(inet_server_addr()::text, 'local_socket'),
                    inet_server_port()
                """
            )
        ).one()

    return {
        "host": config["host"],
        "port": config["port"],
        "database": config["database"],
        "environment": environment,
        "current_database": row[0],
        "current_user": row[1],
        "server_addr": row[2],
        "server_port": row[3],
    }


def ensure_safe_target(metadata: dict[str, str | int | None]) -> None:
    if metadata["environment"] == "production":
        raise SystemExit("Execution blocked: the configured database was identified as production.")
    if metadata["environment"] != "local":
        raise SystemExit(
            "Execution blocked: only local databases are allowed for this reset. "
            f"Detected environment: {metadata['environment']}."
        )
    if metadata["database"] != metadata["current_database"]:
        raise SystemExit(
            "Execution blocked: the configured database does not match the active database connection."
        )


def truncate_application_tables() -> None:
    joined_tables = ", ".join(RESET_TABLES)
    with SessionLocal() as db:
        db.execute(text(f"TRUNCATE TABLE {joined_tables} RESTART IDENTITY CASCADE"))
        db.commit()


def collect_final_counts() -> dict[str, int]:
    counts: dict[str, int] = {}
    with SessionLocal() as db:
        for label, table_name in FINAL_CHECKS.items():
            counts[label] = db.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar_one()
    return counts


def print_connection_summary(metadata: dict[str, str | int | None]) -> None:
    print("Target database")
    print(f"  Host: {metadata['host']}")
    print(f"  Port: {metadata['port']}")
    print(f"  Database: {metadata['database']}")
    print(f"  Environment: {metadata['environment']}")
    print(f"  Connected as: {metadata['current_user']}")
    print(f"  Server endpoint: {metadata['server_addr']}:{metadata['server_port']}")


def confirm_execution() -> None:
    answer = input(
        "This will permanently delete all local strategic and operational data. "
        "Type RESET to continue: "
    ).strip()
    if answer != "RESET":
        raise SystemExit("Operation cancelled. No data was deleted.")


def main(force: bool = False) -> None:
    metadata = inspect_connection()
    print_connection_summary(metadata)
    ensure_safe_target(metadata)
    if not force:
        confirm_execution()
    truncate_application_tables()
    counts = collect_final_counts()
    print("Reset completed")
    for label, total in counts.items():
        print(f"  {total} {label}")


if __name__ == "__main__":
    try:
        main(force="--yes" in sys.argv)
    except OperationalError as exc:
        raise SystemExit(
            "Could not connect to the configured PostgreSQL database. "
            "Review backend/.env DATABASE_URL or local PostgreSQL availability before running this reset."
        ) from exc
