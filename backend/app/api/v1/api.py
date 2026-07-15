"""
Router principal de la API v1.

Registra los endpoints disponibles en esta version.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    alerts,
    areas,
    audit_logs,
    auth,
    dashboard,
    followups,
    indicator_types,
    indicator_variables,
    indicators,
    key_results,
    objectives,
    periodicities,
    perspectives,
    resource_gaps,
    resources,
    smart_bsc,
    strategic_action_updates,
    strategic_actions,
    strategic_periods,
    users,
    variable_types,
)

api_router = APIRouter()

api_router.include_router(alerts.router, prefix="/alerts", tags=["alerts"])
api_router.include_router(areas.router, prefix="/areas", tags=["areas"])
api_router.include_router(audit_logs.router, prefix="/audit-logs", tags=["audit-logs"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
api_router.include_router(followups.router, prefix="/followups", tags=["followups"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(indicator_types.router, prefix="/indicator-types", tags=["indicator-types"])
api_router.include_router(variable_types.router, prefix="/variable-types", tags=["variable-types"])
api_router.include_router(periodicities.router, prefix="/periodicities", tags=["periodicities"])
api_router.include_router(strategic_periods.router, prefix="/strategic-periods", tags=["strategic-periods"])
api_router.include_router(perspectives.router, prefix="/perspectives", tags=["perspectives"])
api_router.include_router(objectives.router, prefix="/objectives", tags=["objectives"])
api_router.include_router(key_results.router, prefix="/key-results", tags=["key-results"])
api_router.include_router(indicators.router, prefix="/indicators", tags=["indicators"])
api_router.include_router(indicator_variables.router, prefix="/indicator-variables", tags=["indicator-variables"])
api_router.include_router(resources.router, prefix="/resources", tags=["resources"])
api_router.include_router(resource_gaps.router, prefix="/resource-gaps", tags=["resource-gaps"])
api_router.include_router(strategic_actions.router, prefix="/strategic-actions", tags=["strategic-actions"])
api_router.include_router(
    strategic_action_updates.router,
    prefix="/strategic-action-updates",
    tags=["strategic-action-updates"],
)
api_router.include_router(smart_bsc.router, prefix="/smart-bsc", tags=["smart-bsc"])
