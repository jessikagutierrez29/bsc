"""
Repositories del proyecto.

Expone los repositories usados para acceder a la base de datos.
"""

from app.repositories.alert_repository import AlertRepository, alert_repository
from app.repositories.area_repository import AreaRepository, area_repository
from app.repositories.audit_log_repository import AuditLogRepository, audit_log_repository
from app.repositories.base_repository import BaseRepository
from app.repositories.evidence_repository import EvidenceRepository, evidence_repository
from app.repositories.followup_submission_repository import (
    FollowupSubmissionRepository,
    followup_submission_repository,
)
from app.repositories.followup_variable_value_repository import (
    FollowupVariableValueRepository,
    followup_variable_value_repository,
)
from app.repositories.indicator_followup_period_repository import (
    IndicatorFollowupPeriodRepository,
    indicator_followup_period_repository,
)
from app.repositories.indicator_repository import IndicatorRepository, indicator_repository
from app.repositories.indicator_result_repository import IndicatorResultRepository, indicator_result_repository
from app.repositories.indicator_type_repository import IndicatorTypeRepository, indicator_type_repository
from app.repositories.indicator_variable_repository import IndicatorVariableRepository, indicator_variable_repository
from app.repositories.key_result_repository import KeyResultRepository, key_result_repository
from app.repositories.objective_repository import ObjectiveRepository, objective_repository
from app.repositories.periodicity_repository import PeriodicityRepository, periodicity_repository
from app.repositories.perspective_repository import PerspectiveRepository, perspective_repository
from app.repositories.resource_gap_repository import ResourceGapRepository, resource_gap_repository
from app.repositories.resource_repository import ResourceRepository, resource_repository
from app.repositories.strategic_action_repository import StrategicActionRepository, strategic_action_repository
from app.repositories.strategic_action_update_repository import (
    StrategicActionUpdateRepository,
    strategic_action_update_repository,
)
from app.repositories.strategic_period_repository import StrategicPeriodRepository, strategic_period_repository
from app.repositories.user_repository import UserRepository, user_repository
from app.repositories.variable_type_repository import VariableTypeRepository, variable_type_repository

__all__ = [
    "AreaRepository",
    "AlertRepository",
    "AuditLogRepository",
    "BaseRepository",
    "EvidenceRepository",
    "FollowupSubmissionRepository",
    "FollowupVariableValueRepository",
    "IndicatorFollowupPeriodRepository",
    "IndicatorRepository",
    "IndicatorResultRepository",
    "IndicatorTypeRepository",
    "IndicatorVariableRepository",
    "KeyResultRepository",
    "ObjectiveRepository",
    "PeriodicityRepository",
    "PerspectiveRepository",
    "ResourceGapRepository",
    "ResourceRepository",
    "StrategicActionRepository",
    "StrategicActionUpdateRepository",
    "StrategicPeriodRepository",
    "UserRepository",
    "VariableTypeRepository",
    "area_repository",
    "alert_repository",
    "audit_log_repository",
    "evidence_repository",
    "followup_submission_repository",
    "followup_variable_value_repository",
    "indicator_followup_period_repository",
    "indicator_repository",
    "indicator_result_repository",
    "indicator_type_repository",
    "indicator_variable_repository",
    "key_result_repository",
    "objective_repository",
    "periodicity_repository",
    "perspective_repository",
    "resource_gap_repository",
    "resource_repository",
    "strategic_action_repository",
    "strategic_action_update_repository",
    "strategic_period_repository",
    "user_repository",
    "variable_type_repository",
]
