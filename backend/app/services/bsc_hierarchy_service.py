"""
Servicio interno para construir la jerarquia Objective -> KeyResult -> Indicator.

La relacion actual KR -> Indicator se conserva como 1:N: un KeyResult puede
tener multiples indicadores asociados mediante Indicator.key_result_id.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.indicator import Indicator
from app.models.key_result import KeyResult
from app.models.objective import Objective


class BscHierarchyService:
    """
    Construye estructuras jerarquicas internas sin exponer nuevos endpoints.
    """

    def get_objective_tree(self, db: Session, objective_id: int) -> dict | None:
        objective = db.get(Objective, objective_id)
        if objective is None:
            return None

        key_results = db.scalars(
            select(KeyResult).where(KeyResult.objective_id == objective.id).order_by(KeyResult.id)
        ).all()
        indicators_by_key_result = self._get_indicators_by_key_result(db, [key_result.id for key_result in key_results])

        return self._serialize_objective(objective, key_results, indicators_by_key_result)

    def list_objective_trees(self, db: Session) -> list[dict]:
        objectives = db.scalars(select(Objective).order_by(Objective.id)).all()
        if not objectives:
            return []

        key_results = db.scalars(
            select(KeyResult).where(KeyResult.objective_id.in_([objective.id for objective in objectives])).order_by(KeyResult.id)
        ).all()
        key_results_by_objective: dict[int, list[KeyResult]] = {objective.id: [] for objective in objectives}
        for key_result in key_results:
            key_results_by_objective[key_result.objective_id].append(key_result)

        indicators_by_key_result = self._get_indicators_by_key_result(db, [key_result.id for key_result in key_results])

        return [
            self._serialize_objective(
                objective,
                key_results_by_objective[objective.id],
                indicators_by_key_result,
            )
            for objective in objectives
        ]

    def _get_indicators_by_key_result(self, db: Session, key_result_ids: list[int]) -> dict[int, list[Indicator]]:
        indicators_by_key_result: dict[int, list[Indicator]] = {key_result_id: [] for key_result_id in key_result_ids}
        if not key_result_ids:
            return indicators_by_key_result

        indicators = db.scalars(
            select(Indicator).where(Indicator.key_result_id.in_(key_result_ids)).order_by(Indicator.id)
        ).all()
        for indicator in indicators:
            indicators_by_key_result[indicator.key_result_id].append(indicator)

        return indicators_by_key_result

    def _serialize_objective(
        self,
        objective: Objective,
        key_results: list[KeyResult],
        indicators_by_key_result: dict[int, list[Indicator]],
    ) -> dict:
        return {
            "id": objective.id,
            "perspective_id": objective.perspective_id,
            "title": objective.title,
            "description": objective.description,
            "status": objective.status,
            "start_date": objective.start_date,
            "end_date": objective.end_date,
            "key_results": [
                {
                    "id": key_result.id,
                    "objective_id": key_result.objective_id,
                    "title": key_result.title,
                    "description": key_result.description,
                    "target_date": key_result.target_date,
                    "weight_percentage": key_result.weight_percentage,
                    "indicators": [
                        {
                            "id": indicator.id,
                            "key_result_id": indicator.key_result_id,
                            "assigned_user_id": indicator.assigned_user_id,
                            "name": indicator.name,
                            "description": indicator.description,
                            "formula_expression": indicator.formula_expression,
                            "target_value": indicator.target_value,
                            "indicator_type_id": indicator.indicator_type_id,
                            "periodicity_id": indicator.periodicity_id,
                            "is_active": indicator.is_active,
                        }
                        for indicator in indicators_by_key_result.get(key_result.id, [])
                    ],
                }
                for key_result in key_results
            ],
        }


bsc_hierarchy_service = BscHierarchyService()
