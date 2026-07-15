"""
Populate the local demo database with coherent QA data for the BSC flows.

Run from the backend directory:
    .\.venv\Scripts\python.exe scripts/seed_qa_environment.py --seed
    .\.venv\Scripts\python.exe scripts/seed_qa_environment.py --reset
"""

from __future__ import annotations

import argparse
import sys
import unicodedata
from collections.abc import Iterable
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from sqlalchemy import delete, func, select
from sqlalchemy.exc import OperationalError

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.security import hash_password  # noqa: E402
from app.db.database import SessionLocal  # noqa: E402
from app.models import (  # noqa: E402
    Alert,
    Area,
    AuditLog,
    Evidence,
    FollowupSubmission,
    FollowupVariableValue,
    Indicator,
    IndicatorFollowupPeriod,
    IndicatorResult,
    IndicatorType,
    IndicatorVariable,
    KeyResult,
    Notification,
    Objective,
    Periodicity,
    Perspective,
    Resource,
    ResourceGap,
    StrategicAction,
    StrategicActionUpdate,
    StrategicPeriod,
    User,
    VariableType,
)
from app.models.enums import (  # noqa: E402
    AlertSeverity,
    AlertStatus,
    AlertType,
    FollowupPeriodStatus,
    FollowupSubmissionStatus,
    IndicatorTargetDirection,
    StrategicPeriodStatus,
    UserRole,
)
from app.schemas.alert import AlertCreate  # noqa: E402
from app.schemas.followup import FollowupEvidenceInput  # noqa: E402
from app.schemas.indicator import IndicatorCreate  # noqa: E402
from app.schemas.indicator_variable import IndicatorVariableCreate  # noqa: E402
from app.services.alert_service import alert_service  # noqa: E402
from app.services.followup_service import followup_service  # noqa: E402
from app.services.indicator_service import indicator_service  # noqa: E402
from app.services.indicator_variable_service import indicator_variable_service  # noqa: E402
from scripts.reset_demo_data import reset_demo_data  # noqa: E402


TODAY = date(2026, 7, 13)
UTC = timezone.utc
PASSWORD = "Demo123456"
RESET_MODELS = [
    AuditLog,
    Notification,
    Alert,
    Evidence,
    FollowupVariableValue,
    IndicatorResult,
    FollowupSubmission,
    IndicatorFollowupPeriod,
    StrategicActionUpdate,
    StrategicAction,
    ResourceGap,
    Resource,
    IndicatorVariable,
    Indicator,
    KeyResult,
    Objective,
]


LEADERS = [
    {
        "area": "Comercial",
        "description": "Gestiona ingresos, clientes y expansión comercial.",
        "name": "Claudia Navia",
        "email": "claudia.navia@demo.com",
    },
    {
        "area": "Tecnología",
        "description": "Asegura continuidad, automatización y capacidad tecnológica.",
        "name": "Andres Peña",
        "email": "andres.pena@demo.com",
    },
    {
        "area": "Talento Humano",
        "description": "Impulsa atracción, retención y productividad del talento.",
        "name": "Marcela Torres",
        "email": "marcela.torres@demo.com",
    },
    {
        "area": "Operaciones",
        "description": "Optimiza costos, despacho y productividad operativa.",
        "name": "Javier Rueda",
        "email": "javier.rueda@demo.com",
    },
    {
        "area": "Financiera",
        "description": "Monitorea rentabilidad, caja y disciplina presupuestal.",
        "name": "Laura Gomez",
        "email": "laura.gomez@demo.com",
    },
    {
        "area": "Servicio al Cliente",
        "description": "Protege experiencia, tiempos de respuesta y retención.",
        "name": "Paula Mendoza",
        "email": "paula.mendoza@demo.com",
    },
]


def kr(
    title: str,
    indicator: str,
    family: str,
    variables: list[str],
    value_type: str,
    periodicity: str,
    target: str,
    mode: str,
    description: str,
    direction: IndicatorTargetDirection = IndicatorTargetDirection.GREATER_IS_BETTER,
) -> dict:
    return {
        "title": title,
        "indicator": indicator,
        "family": family,
        "variables": variables,
        "value_type": value_type,
        "periodicity": periodicity,
        "target": Decimal(target),
        "mode": mode,
        "description": description,
        "direction": direction,
    }


OBJECTIVES = [
    {
        "title": "Incrementar las ventas del canal digital",
        "description": "Expandir ingresos sostenibles en ecommerce y marketplace con mejor conversión y mezcla comercial.",
        "area": "Comercial",
        "leader_email": "claudia.navia@demo.com",
        "perspective": "Cliente",
        "period_year": 2026,
        "status": "En ejecución",
        "start_date": date(2026, 1, 1),
        "end_date": date(2026, 12, 31),
        "krs": [
            kr("Aumentar ventas netas ecommerce", "Ventas netas ecommerce", "net_subtract", ["ventas_brutas", "devoluciones"], "CURRENCY", "Mensual", "185000000", "growth", "Consolidar el ingreso neto mensual del canal ecommerce."),
            kr("Mejorar tasa de conversión digital", "Conversión del funnel digital", "percent_of_base", ["ordenes_convertidas", "sesiones_calificadas"], "PERCENTAGE", "Mensual", "3.8", "growth", "Medir la conversión de sesiones calificadas a orden."),
            kr("Incrementar ticket promedio online", "Ticket promedio online", "ratio", ["ventas_netas", "pedidos_confirmados"], "CURRENCY", "Bimestral", "420000", "seasonal", "Elevar el valor medio por pedido confirmado."),
            kr("Reducir costo de adquisición por cliente", "CAC canal digital", "net_subtract", ["inversion_comercial", "recuperaciones_marketing"], "CURRENCY", "Mensual", "98000", "decline", "Disminuir el costo unitario de adquisición.", IndicatorTargetDirection.LESS_IS_BETTER),
            kr("Expandir base de clientes recurrentes", "Clientes recurrentes activos", "net_three", ["clientes_recompra", "clientes_perdidos", "reactivaciones"], "UNITS", "Trimestral", "5600", "growth", "Aumentar clientes con recompra vigente."),
        ],
    },
    {
        "title": "Elevar la satisfacción del cliente omnicanal",
        "description": "Garantizar experiencias consistentes y ágiles en atención comercial, digital y postventa.",
        "area": "Servicio al Cliente",
        "leader_email": "paula.mendoza@demo.com",
        "perspective": "Cliente",
        "period_year": 2026,
        "status": "En seguimiento",
        "start_date": date(2026, 1, 1),
        "end_date": date(2026, 12, 31),
        "krs": [
            kr("Incrementar NPS postventa", "NPS postventa", "percent_of_base", ["promotores", "encuestas_totales"], "PERCENTAGE", "Mensual", "68", "growth", "Aumentar promotores en la medición postventa."),
            kr("Reducir tiempo promedio de respuesta en PQR", "Tiempo promedio de respuesta PQR", "average", ["horas_resolucion", "casos_cerrados"], "HOURS", "Bimestral", "18", "decline", "Reducir horas promedio invertidas por caso.", IndicatorTargetDirection.LESS_IS_BETTER),
            kr("Mantener nivel de servicio del contact center", "Nivel de servicio del contact center", "percent_of_base", ["llamadas_atendidas_a_tiempo", "llamadas_totales"], "PERCENTAGE", "Mensual", "92", "stable", "Sostener el SLA de llamadas atendidas a tiempo."),
            kr("Disminuir reclamaciones reincidentes", "Reclamaciones reincidentes", "net_subtract", ["reclamaciones_totales", "reclamaciones_cerradas_definitivas"], "NUMBER", "Trimestral", "55", "decline", "Reducir casos que vuelven a abrirse.", IndicatorTargetDirection.LESS_IS_BETTER),
        ],
    },
    {
        "title": "Mejorar la disponibilidad y velocidad de plataformas críticas",
        "description": "Asegurar que las plataformas centrales soporten crecimiento comercial y operación estable.",
        "area": "Tecnología",
        "leader_email": "andres.pena@demo.com",
        "perspective": "Procesos Internos",
        "period_year": 2026,
        "status": "En ejecución",
        "start_date": date(2026, 1, 1),
        "end_date": date(2026, 11, 30),
        "krs": [
            kr("Aumentar disponibilidad de ecommerce", "Disponibilidad ecommerce", "percent_of_base", ["minutos_disponibles", "minutos_totales"], "PERCENTAGE", "Mensual", "99.6", "stable", "Sostener disponibilidad del canal digital."),
            kr("Reducir tiempo de despliegue productivo", "Tiempo de despliegue productivo", "average", ["minutos_despliegue", "despliegues_exitosos"], "HOURS", "Trimestral", "1.8", "decline", "Acortar el tiempo medio por despliegue.", IndicatorTargetDirection.LESS_IS_BETTER),
            kr("Incrementar automatización de pruebas", "Cobertura de pruebas automatizadas", "percent_of_base", ["casos_automatizados", "casos_regresion"], "PERCENTAGE", "Bimestral", "78", "growth", "Expandir automatización regresiva."),
            kr("Reducir incidentes severos en producción", "Incidentes severos de producción", "net_subtract", ["incidentes_reportados", "incidentes_prevenidos"], "NUMBER", "Mensual", "6", "decline", "Disminuir incidentes de alta severidad.", IndicatorTargetDirection.LESS_IS_BETTER),
            kr("Mejorar tiempo medio de recuperación", "Tiempo medio de recuperación", "average", ["horas_recuperacion", "incidentes_criticos"], "HOURS", "Semestral", "3.5", "decline", "Reducir horas promedio para restablecer servicios.", IndicatorTargetDirection.LESS_IS_BETTER),
        ],
    },
    {
        "title": "Optimizar la eficiencia operativa en centros de despacho",
        "description": "Mejorar productividad, exactitud y costo por pedido en la operación logística.",
        "area": "Operaciones",
        "leader_email": "javier.rueda@demo.com",
        "perspective": "Procesos Internos",
        "period_year": 2026,
        "status": "En riesgo",
        "start_date": date(2026, 1, 1),
        "end_date": date(2026, 10, 31),
        "krs": [
            kr("Reducir costo por despacho", "Costo por despacho", "ratio", ["costo_logistico_total", "despachos_entregados"], "CURRENCY", "Mensual", "12400", "decline", "Controlar costo unitario de distribución.", IndicatorTargetDirection.LESS_IS_BETTER),
            kr("Incrementar productividad por turno", "Productividad por turno", "ratio", ["unidades_procesadas", "turnos_operados"], "UNITS", "Bimestral", "1480", "growth", "Aumentar unidades procesadas por turno."),
            kr("Disminuir días de inventario inmovilizado", "Días de inventario inmovilizado", "ratio", ["inventario_inmovilizado", "salida_promedio_diaria"], "DAYS", "Trimestral", "12", "decline", "Reducir permanencia de inventario inmovilizado.", IndicatorTargetDirection.LESS_IS_BETTER),
            kr("Mejorar exactitud de alistamiento", "Exactitud de alistamiento", "percent_of_base", ["pedidos_sin_error", "pedidos_alistados"], "PERCENTAGE", "Mensual", "98.5", "growth", "Minimizar errores de picking."),
        ],
    },
    {
        "title": "Proteger el margen y el flujo de caja operativo",
        "description": "Sostener rentabilidad y disciplina financiera sin afectar crecimiento comercial.",
        "area": "Financiera",
        "leader_email": "laura.gomez@demo.com",
        "perspective": "Financiera",
        "period_year": 2026,
        "status": "En ejecución",
        "start_date": date(2026, 1, 1),
        "end_date": date(2026, 12, 31),
        "krs": [
            kr("Incrementar margen EBITDA recurrente", "Margen EBITDA recurrente", "percent_of_base", ["ebitda_recurrente", "ingresos_operacionales"], "PERCENTAGE", "Mensual", "18.5", "growth", "Proteger margen recurrente antes de depreciaciones."),
            kr("Reducir cartera vencida mayor a 60 días", "Cartera vencida > 60 días", "net_subtract", ["saldo_cartera_vencida", "recuperaciones_mes"], "CURRENCY", "Bimestral", "420000000", "decline", "Disminuir saldo vencido con recuperación efectiva.", IndicatorTargetDirection.LESS_IS_BETTER),
            kr("Mantener gasto operativo sobre ingresos", "Gasto operativo sobre ingresos", "cost_percent", ["gasto_operativo", "ingresos_operacionales"], "PERCENTAGE", "Trimestral", "24", "decline", "Limitar el peso del gasto operativo.", IndicatorTargetDirection.LESS_IS_BETTER),
            kr("Aumentar flujo de caja operativo", "Flujo de caja operativo", "net_three", ["cobros", "pagos", "otros_ingresos"], "CURRENCY", "Semestral", "2500000000", "growth", "Expandir caja operativa neta."),
        ],
    },
    {
        "title": "Disminuir la rotación y acelerar la productividad del talento",
        "description": "Consolidar permanencia, aprendizaje y desempeño del talento en áreas críticas.",
        "area": "Talento Humano",
        "leader_email": "marcela.torres@demo.com",
        "perspective": "Aprendizaje y Crecimiento",
        "period_year": 2026,
        "status": "En seguimiento",
        "start_date": date(2026, 1, 1),
        "end_date": date(2026, 12, 31),
        "krs": [
            kr("Reducir rotación voluntaria en cargos críticos", "Rotación voluntaria crítica", "percent_of_base", ["retiros_voluntarios", "dotacion_promedio"], "PERCENTAGE", "Mensual", "6.5", "decline", "Reducir salidas voluntarias en posiciones clave.", IndicatorTargetDirection.LESS_IS_BETTER),
            kr("Incrementar cumplimiento del plan de formación", "Cumplimiento del plan de formación", "percent_of_base", ["horas_ejecutadas", "horas_planificadas"], "PERCENTAGE", "Bimestral", "90", "growth", "Aumentar ejecución del plan anual de formación."),
            kr("Reducir tiempo de cobertura de vacantes", "Tiempo de cobertura de vacantes", "average", ["dias_totales_cobertura", "vacantes_cubiertas"], "DAYS", "Trimestral", "24", "decline", "Acortar días promedio para cubrir vacantes.", IndicatorTargetDirection.LESS_IS_BETTER),
            kr("Aumentar productividad temprana de nuevos ingresos", "Productividad temprana nuevos ingresos", "percent_of_base", ["nuevos_colaboradores_en_meta", "nuevos_colaboradores_evaluados"], "PERCENTAGE", "Semestral", "82", "growth", "Mejorar velocidad de rampa productiva."),
        ],
    },
    {
        "title": "Expandir la rentabilidad del portafolio corporativo",
        "description": "Consolidar crecimiento rentable en cuentas empresariales de alto valor.",
        "area": "Comercial",
        "leader_email": "claudia.navia@demo.com",
        "perspective": "Financiera",
        "period_year": 2025,
        "status": "Finalizado",
        "start_date": date(2025, 1, 1),
        "end_date": date(2025, 12, 31),
        "krs": [
            kr("Incrementar ventas en cuentas corporativas", "Ventas cuentas corporativas", "net_subtract", ["facturacion_bruta", "notas_credito"], "CURRENCY", "Mensual", "320000000", "growth", "Aumentar ingresos netos del portafolio corporativo."),
            kr("Mejorar tasa de renovación anual", "Tasa de renovación anual", "percent_of_base", ["contratos_renovados", "contratos_vigentes"], "PERCENTAGE", "Trimestral", "87", "growth", "Aumentar renovación de contratos corporativos."),
            kr("Incrementar margen por cuenta estratégica", "Margen por cuenta estratégica", "cost_percent", ["margen_bruto", "ingresos_corporativos"], "PERCENTAGE", "Bimestral", "22", "growth", "Expandir rentabilidad por cuenta."),
            kr("Reducir descuentos extraordinarios", "Descuentos extraordinarios", "cost_percent", ["descuentos_extraordinarios", "ingresos_corporativos"], "PERCENTAGE", "Semestral", "4.5", "decline", "Controlar descuentos no planeados.", IndicatorTargetDirection.LESS_IS_BETTER),
        ],
    },
    {
        "title": "Fortalecer la automatización y confiabilidad del desarrollo",
        "description": "Escalar entrega de software con mejores prácticas de ingeniería y menos reprocesos.",
        "area": "Tecnología",
        "leader_email": "andres.pena@demo.com",
        "perspective": "Aprendizaje y Crecimiento",
        "period_year": 2025,
        "status": "Finalizado",
        "start_date": date(2025, 1, 1),
        "end_date": date(2025, 12, 31),
        "krs": [
            kr("Incrementar despliegues automatizados", "Despliegues automatizados", "percent_of_base", ["despliegues_automatizados", "despliegues_totales"], "PERCENTAGE", "Mensual", "85", "growth", "Escalar despliegues ejecutados por pipeline."),
            kr("Reducir defectos escapados a producción", "Defectos escapados a producción", "ratio", ["defectos_escapados", "releases_productivos"], "NUMBER", "Bimestral", "1.8", "decline", "Reducir defectos por release.", IndicatorTargetDirection.LESS_IS_BETTER),
            kr("Mejorar lead time de desarrollo", "Lead time de desarrollo", "average", ["dias_entrega", "historias_liberadas"], "DAYS", "Trimestral", "9", "decline", "Reducir días promedio desde desarrollo hasta liberación.", IndicatorTargetDirection.LESS_IS_BETTER),
            kr("Aumentar cobertura de observabilidad", "Cobertura de observabilidad", "percent_of_base", ["servicios_monitorizados", "servicios_criticos"], "PERCENTAGE", "Semestral", "88", "growth", "Cubrir servicios críticos con telemetría."),
            kr("Incrementar productividad por squad", "Productividad por squad", "ratio", ["historias_entregadas", "squads_activas"], "UNITS", "Anual", "210", "growth", "Aumentar historias entregadas por squad activa."),
        ],
    },
]


MEASUREMENT_PATTERNS = [
    {"name": "overachiever", "values": [88, 96, 104, 118, 126, 145, 160, 210], "style": "full"},
    {"name": "on_track", "values": [72, 84, 92, 98, 100, 100, 102], "style": "full"},
    {"name": "recovery", "values": [40, 55, 68, 78, 92, 103], "style": "current_pending"},
    {"name": "volatile", "values": [110, 75, 130, 90, 125], "style": "overdue_gap"},
    {"name": "watchlist", "values": [42, 58, 64, 75], "style": "historical_only"},
    {"name": "unmeasured", "values": [], "style": "no_measurements"},
]


def normalize_name(value: str) -> str:
    normalized = unicodedata.normalize("NFD", value or "")
    normalized = "".join(char for char in normalized if unicodedata.category(char) != "Mn")
    return normalized.casefold().strip()


def decimalize(value: Decimal | int | float | str) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def slugify(value: str) -> str:
    normalized = normalize_name(value).replace(" ", "_")
    return "".join(char for char in normalized if char.isalnum() or char == "_")


def confirm_reset(force: bool) -> bool:
    if force:
        return True
    answer = input(
        "Este proceso eliminara toda la informacion funcional de pruebas "
        "(objetivos, KR, indicadores, seguimientos, resultados, alertas y evidencias). "
        "¿Desea continuar? [s/N]: "
    ).strip().lower()
    return answer in {"s", "si", "y", "yes"}


def reset_qa_environment(force: bool = False) -> dict[str, int]:
    if not confirm_reset(force):
        raise SystemExit("Operacion cancelada. No se eliminaron datos.")

    with SessionLocal() as db:
        for model in RESET_MODELS:
            db.execute(delete(model))
        db.commit()
        return collect_counts(db)


def ensure_support_catalogs(db) -> dict[str, dict[str, int]]:
    periodicities = {
        "Mensual": 30,
        "Bimestral": 60,
        "Trimestral": 90,
        "Semestral": 180,
        "Anual": 365,
    }
    indicator_types = ["Estratégico", "Específico"]
    variable_types = ["Número", "Porcentaje", "Moneda", "Texto", "Fecha", "Booleano"]

    for name, interval in periodicities.items():
        row = next((item for item in db.scalars(select(Periodicity)).all() if normalize_name(item.name) == normalize_name(name)), None)
        if row is None:
            db.add(Periodicity(name=name, days_interval=interval))
        else:
            row.name = name
            row.days_interval = interval

    for name in indicator_types:
        row = next((item for item in db.scalars(select(IndicatorType)).all() if normalize_name(item.name) == normalize_name(name)), None)
        if row is None:
            db.add(IndicatorType(name=name))
        else:
            row.name = name

    for name in variable_types:
        row = next((item for item in db.scalars(select(VariableType)).all() if normalize_name(item.name) == normalize_name(name)), None)
        if row is None:
            db.add(VariableType(name=name))
        else:
            row.name = name

    db.commit()

    return {
        "periodicities": {normalize_name(item.name): item.id for item in db.scalars(select(Periodicity)).all()},
        "indicator_types": {normalize_name(item.name): item.id for item in db.scalars(select(IndicatorType)).all()},
        "variable_types": {normalize_name(item.name): item.id for item in db.scalars(select(VariableType)).all()},
    }


def ensure_areas_and_users(db) -> dict[str, User]:
    areas_by_name: dict[str, Area] = {}
    for leader in LEADERS:
        area = db.scalar(select(Area).where(Area.name == leader["area"]))
        if area is None:
            area = Area(name=leader["area"], description=leader["description"], is_active=True)
            db.add(area)
            db.flush()
        else:
            area.description = leader["description"]
            area.is_active = True
        areas_by_name[leader["area"]] = area

    db.commit()

    users_by_email: dict[str, User] = {}
    for leader in LEADERS:
        user = db.scalar(select(User).where(User.email == leader["email"]))
        if user is None:
            user = User(
                area_id=areas_by_name[leader["area"]].id,
                name=leader["name"],
                email=leader["email"],
                password=hash_password(PASSWORD),
                role=UserRole.LEADER,
                is_active=True,
            )
            db.add(user)
            db.flush()
        else:
            user.area_id = areas_by_name[leader["area"]].id
            user.name = leader["name"]
            user.role = UserRole.LEADER
            user.is_active = True
        users_by_email[leader["email"]] = user

    db.commit()
    return users_by_email


def ensure_strategic_periods_and_perspectives(db) -> dict[tuple[int, str], Perspective]:
    period_specs = [
        {
            "year": 2025,
            "name": "Periodo Estratégico 2025",
            "status": StrategicPeriodStatus.CLOSED,
            "start_date": date(2025, 1, 1),
            "end_date": date(2025, 12, 31),
        },
        {
            "year": 2026,
            "name": "Periodo Estratégico 2026",
            "status": StrategicPeriodStatus.ACTIVE,
            "start_date": date(2026, 1, 1),
            "end_date": date(2026, 12, 31),
        },
    ]
    perspective_names = [
        "Financiera",
        "Cliente",
        "Procesos Internos",
        "Aprendizaje y Crecimiento",
    ]

    perspectives: dict[tuple[int, str], Perspective] = {}
    for spec in period_specs:
        period = db.scalar(select(StrategicPeriod).where(StrategicPeriod.year == spec["year"]))
        if period is None:
            period = StrategicPeriod(**spec)
            db.add(period)
            db.flush()
        else:
            period.name = spec["name"]
            period.status = spec["status"]
            period.start_date = spec["start_date"]
            period.end_date = spec["end_date"]

        for perspective_name in perspective_names:
            perspective = db.scalar(
                select(Perspective).where(
                    Perspective.strategic_period_id == period.id,
                    Perspective.name == perspective_name,
                )
            )
            if perspective is None:
                perspective = Perspective(
                    strategic_period_id=period.id,
                    name=perspective_name,
                    description=f"Perspectiva {perspective_name.lower()} para el periodo {spec['year']}.",
                )
                db.add(perspective)
                db.flush()
            else:
                perspective.description = f"Perspectiva {perspective_name.lower()} para el periodo {spec['year']}."
            perspectives[(spec["year"], perspective_name)] = perspective

    db.commit()
    return perspectives


def create_objectives_and_krs(db, perspectives: dict[tuple[int, str], Perspective], users_by_email: dict[str, User]) -> list[dict]:
    created: list[dict] = []

    for objective_spec in OBJECTIVES:
        perspective = perspectives[(objective_spec["period_year"], objective_spec["perspective"])]
        leader = users_by_email[objective_spec["leader_email"]]
        objective = Objective(
            perspective_id=perspective.id,
            responsible_user_id=leader.id,
            area_id=leader.area_id,
            title=objective_spec["title"],
            description=objective_spec["description"],
            status=objective_spec["status"],
            start_date=objective_spec["start_date"],
            end_date=objective_spec["end_date"],
        )
        db.add(objective)
        db.flush()

        key_results: list[tuple[KeyResult, dict]] = []
        for index, kr_spec in enumerate(objective_spec["krs"], start=1):
            key_result = KeyResult(
                objective_id=objective.id,
                title=kr_spec["title"],
                description=kr_spec["description"],
                target_date=objective_spec["end_date"] - timedelta(days=max(0, 5 - index) * 12),
                weight_percentage=decimalize(Decimal("100") / Decimal(len(objective_spec["krs"]))),
            )
            db.add(key_result)
            db.flush()
            key_results.append((key_result, kr_spec))

        created.append({"objective": objective, "key_results": key_results, "leader": leader})

    db.commit()
    return created


def build_formula(kr_spec: dict) -> str:
    codes = [slugify(value) for value in kr_spec["variables"]]
    family = kr_spec["family"]
    if family == "net_subtract":
        return f"{codes[0]} - {codes[1]}"
    if family == "percent_of_base":
        return f"({codes[0]} * 100) / {codes[1]}"
    if family == "ratio":
        return f"{codes[0]} / {codes[1]}"
    if family == "average":
        return f"{codes[0]} / {codes[1]}"
    if family == "cost_percent":
        return f"({codes[0]} * 100) / {codes[1]}"
    if family == "net_three":
        return f"({codes[0]} - {codes[1]}) + {codes[2]}"
    raise ValueError(f"Unsupported family: {family}")


def build_variable_payloads(kr_spec: dict, variable_type_ids: dict[str, int]) -> list[IndicatorVariableCreate]:
    rows = []
    for variable_name in kr_spec["variables"]:
        normalized_value_type = normalize_name(kr_spec["value_type"])
        if normalized_value_type == normalize_name("CURRENCY"):
            variable_type_name = "Moneda"
        elif normalized_value_type == normalize_name("PERCENTAGE"):
            variable_type_name = "Porcentaje"
        else:
            variable_type_name = "Número"

        rows.append(
            IndicatorVariableCreate(
                indicator_id=0,
                code=slugify(variable_name),
                name=variable_name.replace("_", " ").title(),
                description=f"Variable de soporte para {kr_spec['indicator'].lower()}.",
                variable_type_id=variable_type_ids[normalize_name(variable_type_name)],
                default_value=None,
                is_required=True,
            )
        )
    return rows


def assign_period_targets(followups: Iterable[IndicatorFollowupPeriod], base_target: Decimal, mode: str) -> None:
    modifiers = {
        "growth": [Decimal("0.86"), Decimal("0.92"), Decimal("0.98"), Decimal("1.00"), Decimal("1.04"), Decimal("1.08"), Decimal("1.12"), Decimal("1.16"), Decimal("1.20"), Decimal("1.24"), Decimal("1.28"), Decimal("1.32")],
        "decline": [Decimal("1.18"), Decimal("1.12"), Decimal("1.08"), Decimal("1.03"), Decimal("1.00"), Decimal("0.96"), Decimal("0.92"), Decimal("0.90"), Decimal("0.88"), Decimal("0.86"), Decimal("0.84"), Decimal("0.82")],
        "stable": [Decimal("0.98"), Decimal("1.00"), Decimal("1.01"), Decimal("0.99"), Decimal("1.00"), Decimal("1.02"), Decimal("1.00"), Decimal("0.99"), Decimal("1.01"), Decimal("1.00"), Decimal("1.02"), Decimal("1.00")],
        "seasonal": [Decimal("0.82"), Decimal("0.90"), Decimal("0.95"), Decimal("1.08"), Decimal("1.16"), Decimal("1.22"), Decimal("1.10"), Decimal("1.02"), Decimal("0.98"), Decimal("1.12"), Decimal("1.18"), Decimal("1.26")],
    }
    series = modifiers.get(mode, modifiers["stable"])
    ordered_followups = list(sorted(followups, key=lambda item: (item.period_start, item.id)))
    for index, followup in enumerate(ordered_followups):
        factor = series[index % len(series)]
        followup.target_value = decimalize(base_target * factor)


def solve_values(kr_spec: dict, desired_result: Decimal) -> dict[str, Decimal]:
    codes = [slugify(value) for value in kr_spec["variables"]]
    family = kr_spec["family"]
    desired = decimalize(desired_result)

    if family == "net_subtract":
        gross = decimalize(desired * Decimal("1.12"))
        adjustment = decimalize(gross - desired)
        return {codes[0]: gross, codes[1]: adjustment}

    if family == "percent_of_base":
        denominator = decimalize(Decimal("1250"))
        numerator = decimalize((desired * denominator) / Decimal("100"))
        return {codes[0]: numerator, codes[1]: denominator}

    if family == "ratio":
        denominator = decimalize(Decimal("12"))
        numerator = decimalize(desired * denominator)
        return {codes[0]: numerator, codes[1]: denominator}

    if family == "average":
        denominator = decimalize(Decimal("24"))
        numerator = decimalize(desired * denominator)
        return {codes[0]: numerator, codes[1]: denominator}

    if family == "cost_percent":
        denominator = decimalize(Decimal("5000"))
        numerator = decimalize((desired * denominator) / Decimal("100"))
        return {codes[0]: numerator, codes[1]: denominator}

    if family == "net_three":
        first = decimalize(desired * Decimal("0.92"))
        second = decimalize(first * Decimal("0.08"))
        third = decimalize(desired - (first - second))
        return {codes[0]: first, codes[1]: second, codes[2]: third}

    raise ValueError(f"Unsupported family: {family}")


def compute_result(target_value_used: Decimal, compliance: Decimal, direction: IndicatorTargetDirection) -> Decimal:
    if direction == IndicatorTargetDirection.LESS_IS_BETTER:
        return decimalize((target_value_used * Decimal("100")) / compliance)
    return decimalize((target_value_used * compliance) / Decimal("100"))


def submitted_followups(followups: list[IndicatorFollowupPeriod], style: str) -> list[IndicatorFollowupPeriod]:
    due_followups = [item for item in followups if item.period_start <= TODAY]
    if not due_followups or style == "no_measurements":
        return []
    if style == "full":
        return due_followups
    if style == "current_pending":
        return due_followups[:-1]
    if style == "overdue_gap":
        return due_followups[:-2] if len(due_followups) > 2 else due_followups[:1]
    if style == "historical_only":
        return due_followups[: max(1, len(due_followups) // 2)]
    return due_followups


def choose_submission_status(compliance: Decimal, sequence_index: int) -> FollowupSubmissionStatus:
    if compliance < Decimal("70") and sequence_index % 3 == 0:
        return FollowupSubmissionStatus.REJECTED
    if compliance >= Decimal("100") and sequence_index % 2 == 0:
        return FollowupSubmissionStatus.APPROVED
    return FollowupSubmissionStatus.SUBMITTED


def submission_comment(compliance: Decimal, indicator_name: str) -> str:
    if compliance >= Decimal("120"):
        return f"{indicator_name}: resultado por encima de la meta del periodo con capacidad adicional validada."
    if compliance >= Decimal("100"):
        return f"{indicator_name}: meta del periodo cumplida según el cierre operativo."
    if compliance >= Decimal("80"):
        return f"{indicator_name}: avance parcial estable, con acciones en ejecución para cerrar la brecha."
    return f"{indicator_name}: desviación relevante del periodo, se mantiene plan de recuperación."


def create_indicator_data(db, created_objectives: list[dict], catalog_ids: dict[str, dict[str, int]]) -> None:
    monthly_target_count = 0
    pattern_index = 0

    for objective_entry in created_objectives:
        objective = objective_entry["objective"]
        for local_index, (key_result, kr_spec) in enumerate(objective_entry["key_results"], start=1):
            periodicity_name = kr_spec["periodicity"]
            if periodicity_name == "Mensual":
                monthly_target_count += 1

            indicator_type_name = "Estratégico" if local_index % 2 else "Específico"
            indicator_create = IndicatorCreate(
                key_result_id=key_result.id,
                assigned_user_id=objective_entry["leader"].id,
                name=kr_spec["indicator"],
                description=kr_spec["description"],
                formula_expression=build_formula(kr_spec),
                target_value=kr_spec["target"],
                value_type=kr_spec["value_type"],
                value_type_label=None,
                indicator_type_id=catalog_ids["indicator_types"][normalize_name(indicator_type_name)],
                periodicity_id=catalog_ids["periodicities"][normalize_name(periodicity_name)],
                start_date=objective.start_date,
                end_date=objective.end_date,
                is_active=True,
                target_direction=kr_spec["direction"],
                allow_multiple_submissions=True,
                period_targets=[],
            )
            indicator = indicator_service.create(db, indicator_create)

            variable_payloads = build_variable_payloads(kr_spec, catalog_ids["variable_types"])
            for variable_payload in variable_payloads:
                indicator_variable_service.create(
                    db,
                    IndicatorVariableCreate(
                        indicator_id=indicator.id,
                        code=variable_payload.code,
                        name=variable_payload.name,
                        description=variable_payload.description,
                        variable_type_id=variable_payload.variable_type_id,
                        default_value=variable_payload.default_value,
                        is_required=variable_payload.is_required,
                    ),
                )

            followups = db.scalars(
                select(IndicatorFollowupPeriod)
                .where(IndicatorFollowupPeriod.indicator_id == indicator.id)
                .order_by(IndicatorFollowupPeriod.period_start, IndicatorFollowupPeriod.id)
            ).all()
            assign_period_targets(followups, kr_spec["target"], kr_spec["mode"])
            db.commit()

            pattern = MEASUREMENT_PATTERNS[pattern_index % len(MEASUREMENT_PATTERNS)]
            pattern_index += 1
            due_submissions = submitted_followups(followups, pattern["style"])
            compliance_values = [Decimal(str(value)) for value in pattern["values"]]

            for sequence_index, followup in enumerate(due_submissions):
                target_value_used = followup.target_value or indicator.target_value or Decimal("1")
                compliance = compliance_values[sequence_index % len(compliance_values)]
                desired_result = compute_result(target_value_used, compliance, kr_spec["direction"])
                values = solve_values(kr_spec, desired_result)
                evidence = None
                if sequence_index % 3 == 0:
                    evidence = FollowupEvidenceInput(
                        file_name=f"{slugify(indicator.name)}_{followup.period_name.lower().replace(' ', '_')}.pdf",
                        mime_type="application/pdf",
                        file_size=145280 + (sequence_index * 3000),
                    )

                response = followup_service.create_submission(
                    db=db,
                    followup_period_id=followup.id,
                    values=values,
                    submitted_by=indicator.assigned_user_id,
                    comments=submission_comment(compliance, indicator.name),
                    evidence=evidence,
                )
                submission = db.get(FollowupSubmission, response.submission_id)
                result = db.scalar(
                    select(IndicatorResult).where(IndicatorResult.followup_period_id == followup.id)
                )
                submission_time = datetime.combine(
                    min(followup.period_end, TODAY),
                    time(hour=10 + (sequence_index % 6), minute=15),
                    tzinfo=UTC,
                )
                submission.status = choose_submission_status(compliance, sequence_index)
                submission.submitted_at = submission_time
                submission.updated_at = submission_time
                if result is not None:
                    result.updated_at = submission_time
                if submission.evidences:
                    for evidence_row in submission.evidences:
                        evidence_row.file_path = f"/demo/evidences/{evidence_row.file_name}"
                        evidence_row.created_at = submission_time
                db.commit()


def create_manual_alerts(db) -> None:
    overdue_followups = db.scalars(
        select(IndicatorFollowupPeriod)
        .where(
            IndicatorFollowupPeriod.due_date < TODAY,
            IndicatorFollowupPeriod.status == FollowupPeriodStatus.PENDING,
        )
        .limit(10)
    ).all()
    for followup in overdue_followups:
        indicator = followup.indicator
        alert_service.create_alert(
            db,
            AlertCreate(
                alert_type=AlertType.FOLLOWUP_OVERDUE,
                title="Seguimiento vencido",
                message=f"El seguimiento {followup.period_name} del indicador {indicator.name} se encuentra vencido.",
                severity=AlertSeverity.HIGH,
                indicator_id=indicator.id,
                followup_period_id=followup.id,
                assigned_user_id=indicator.assigned_user_id,
            ),
        )

    upcoming_followups = db.scalars(
        select(IndicatorFollowupPeriod)
        .where(
            IndicatorFollowupPeriod.due_date >= TODAY,
            IndicatorFollowupPeriod.due_date <= TODAY + timedelta(days=21),
            IndicatorFollowupPeriod.status == FollowupPeriodStatus.PENDING,
        )
        .limit(8)
    ).all()
    for followup in upcoming_followups:
        indicator = followup.indicator
        alert_service.create_alert(
            db,
            AlertCreate(
                alert_type=AlertType.FOLLOWUP_PENDING,
                title="Seguimiento próximo a vencer",
                message=f"El periodo {followup.period_name} del indicador {indicator.name} vence pronto.",
                severity=AlertSeverity.MEDIUM,
                indicator_id=indicator.id,
                followup_period_id=followup.id,
                assigned_user_id=indicator.assigned_user_id,
            ),
        )

    low_results = db.scalars(
        select(IndicatorResult)
        .where(IndicatorResult.compliance_percentage < Decimal("80"))
        .limit(8)
    ).all()
    for result in low_results:
        indicator = result.indicator
        alert_service.create_alert(
            db,
            AlertCreate(
                alert_type=AlertType.TARGET_NOT_MET,
                title="Indicador por debajo de la meta",
                message=f"El último resultado de {indicator.name} quedó por debajo de la meta del periodo.",
                severity=AlertSeverity.MEDIUM,
                indicator_id=indicator.id,
                followup_period_id=result.followup_period_id,
                assigned_user_id=indicator.assigned_user_id,
            ),
        )

    expired_indicators = db.scalars(
        select(Indicator)
        .where(Indicator.end_date < TODAY)
        .limit(6)
    ).all()
    for indicator in expired_indicators:
        alert_service.create_alert(
            db,
            AlertCreate(
                alert_type=AlertType.INDICATOR_EXPIRED,
                title="Indicador vencido",
                message=f"El indicador {indicator.name} ya superó su fecha de vigencia.",
                severity=AlertSeverity.HIGH,
                indicator_id=indicator.id,
                assigned_user_id=indicator.assigned_user_id,
            ),
        )

    db.commit()

    resolved_candidates = db.scalars(select(Alert).where(Alert.status == AlertStatus.OPEN).limit(3)).all()
    for alert in resolved_candidates[:2]:
        alert_service.resolve_alert(db, alert.id)
    for alert in resolved_candidates[2:3]:
        alert_service.dismiss_alert(db, alert.id)
    db.commit()


def collect_counts(db) -> dict[str, int]:
    overachieved_indicator_count = db.scalar(
        select(func.count(func.distinct(IndicatorResult.indicator_id))).where(IndicatorResult.is_overachieved.is_(True))
    ) or 0
    return {
        "objectives": db.scalar(select(func.count(Objective.id))) or 0,
        "key_results": db.scalar(select(func.count(KeyResult.id))) or 0,
        "indicators": db.scalar(select(func.count(Indicator.id))) or 0,
        "followups": db.scalar(select(func.count(IndicatorFollowupPeriod.id))) or 0,
        "submissions": db.scalar(select(func.count(FollowupSubmission.id))) or 0,
        "results": db.scalar(select(func.count(IndicatorResult.id))) or 0,
        "overachieved_indicators": overachieved_indicator_count,
        "alerts": db.scalar(select(func.count(Alert.id))) or 0,
    }


def seed_qa_environment() -> dict[str, int]:
    print("Resetting local demo data...")
    reset_demo_data()

    with SessionLocal() as db:
        catalog_ids = ensure_support_catalogs(db)
        users_by_email = ensure_areas_and_users(db)
        perspectives = ensure_strategic_periods_and_perspectives(db)
        created_objectives = create_objectives_and_krs(db, perspectives, users_by_email)
        create_indicator_data(db, created_objectives, catalog_ids)
        create_manual_alerts(db)
        counts = collect_counts(db)

    return counts


def print_summary(counts: dict[str, int]) -> None:
    print("QA environment seed completed.")
    for key, value in counts.items():
        print(f"  - {key}: {value}")
    print(f"  - leaders: {len(LEADERS)}")
    print(f"  - demo password for QA users: {PASSWORD}")


def print_reset_summary(counts: dict[str, int]) -> None:
    print("QA environment reset completed.")
    for key, value in counts.items():
        print(f"  - {key}: {value}")
    print("Users, roles and catalogs remain available.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Seed or reset the local QA environment for BSC GEN.")
    parser.add_argument("--seed", action="store_true", help="Reset the local demo data and populate the QA environment.")
    parser.add_argument("--reset", action="store_true", help="Remove QA functional data while preserving users and catalogs.")
    parser.add_argument("--force", action="store_true", help="Skip the confirmation prompt for destructive reset operations.")
    return parser.parse_args()


if __name__ == "__main__":
    try:
        args = parse_args()
        if args.seed == args.reset:
            raise SystemExit("Debe indicar exactamente una opcion: --seed o --reset.")
        if args.seed:
            print_summary(seed_qa_environment())
        else:
            print_reset_summary(reset_qa_environment(force=args.force))
    except OperationalError as exc:
        raise SystemExit(
            "Could not connect to the configured PostgreSQL database. "
            "Review backend/.env DATABASE_URL or local PostgreSQL availability before running this seed."
        ) from exc
