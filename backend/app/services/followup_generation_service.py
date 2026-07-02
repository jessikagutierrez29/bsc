"""
Servicio de generacion de seguimientos.

Crea los periodos de seguimiento segun la periodicidad del indicador.
"""

from calendar import monthrange
from datetime import date, timedelta
import unicodedata

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.enums import FollowupPeriodStatus
from app.models.indicator import Indicator
from app.models.indicator_followup_period import IndicatorFollowupPeriod
from app.models.periodicity import Periodicity

MONTH_NAMES = {
    1: "Enero",
    2: "Febrero",
    3: "Marzo",
    4: "Abril",
    5: "Mayo",
    6: "Junio",
    7: "Julio",
    8: "Agosto",
    9: "Septiembre",
    10: "Octubre",
    11: "Noviembre",
    12: "Diciembre",
}


class FollowupGenerationService:
    """
    Genera seguimientos para indicadores.
    """

    def generate_followups_for_indicator(self, db: Session, indicator: Indicator) -> list[IndicatorFollowupPeriod]:
        """
        Genera seguimientos si el indicador tiene fechas completas.
        """
        if indicator.start_date is None or indicator.end_date is None:
            return []

        if indicator.start_date > indicator.end_date:
            return []

        if self._has_followups(db, indicator.id):
            return []

        periodicity = db.get(Periodicity, indicator.periodicity_id)
        if periodicity is None:
            return []

        periods = self._build_periods(indicator, periodicity.name.upper())

        for period in periods:
            db.add(period)

        db.flush()
        return periods

    def generate_daily_periods(self, indicator: Indicator) -> list[IndicatorFollowupPeriod]:
        """
        Genera un seguimiento por dia.
        """
        periods = []
        current_date = indicator.start_date

        while current_date <= indicator.end_date:
            periods.append(
                self._make_period(
                    indicator.id,
                    current_date.strftime("%d/%m/%Y"),
                    current_date,
                    current_date,
                )
            )
            current_date += timedelta(days=1)

        return periods

    def generate_weekly_periods(self, indicator: Indicator) -> list[IndicatorFollowupPeriod]:
        """
        Genera seguimientos semanales.
        """
        periods = []
        current_start = indicator.start_date
        week_number = 1

        while current_start <= indicator.end_date:
            current_end = min(current_start + timedelta(days=6), indicator.end_date)
            periods.append(
                self._make_period(
                    indicator.id,
                    f"Semana {week_number} {current_start.year}",
                    current_start,
                    current_end,
                )
            )
            current_start = current_end + timedelta(days=1)
            week_number += 1

        return periods

    def generate_monthly_periods(self, indicator: Indicator, month_step: int = 1) -> list[IndicatorFollowupPeriod]:
        """
        Genera seguimientos mensuales o por bloques de meses.
        """
        periods = []
        current_start = indicator.start_date

        while current_start <= indicator.end_date:
            block_end_month = self._add_months(date(current_start.year, current_start.month, 1), month_step) - timedelta(days=1)
            current_end = min(block_end_month, indicator.end_date)
            periods.append(
                self._make_period(
                    indicator.id,
                    self._month_period_name(current_start, current_end),
                    current_start,
                    current_end,
                )
            )
            current_start = current_end + timedelta(days=1)

        return periods

    def generate_quarterly_periods(self, indicator: Indicator) -> list[IndicatorFollowupPeriod]:
        """
        Genera seguimientos trimestrales.
        """
        periods = []
        current_start = indicator.start_date

        while current_start <= indicator.end_date:
            quarter = ((current_start.month - 1) // 3) + 1
            quarter_end_month = quarter * 3
            quarter_end = date(current_start.year, quarter_end_month, monthrange(current_start.year, quarter_end_month)[1])
            current_end = min(quarter_end, indicator.end_date)
            periods.append(
                self._make_period(
                    indicator.id,
                    f"T{quarter} {current_start.year}",
                    current_start,
                    current_end,
                )
            )
            current_start = current_end + timedelta(days=1)

        return periods

    def generate_yearly_periods(self, indicator: Indicator) -> list[IndicatorFollowupPeriod]:
        """
        Genera seguimientos anuales.
        """
        periods = []
        current_start = indicator.start_date

        while current_start <= indicator.end_date:
            current_end = min(date(current_start.year, 12, 31), indicator.end_date)
            periods.append(
                self._make_period(
                    indicator.id,
                    str(current_start.year),
                    current_start,
                    current_end,
                )
            )
            current_start = current_end + timedelta(days=1)

        return periods

    def _build_periods(self, indicator: Indicator, periodicity_name: str) -> list[IndicatorFollowupPeriod]:
        """
        Selecciona el generador segun la periodicidad.
        """
        normalized_name = self._normalize_periodicity_name(periodicity_name)
        if normalized_name == "DAILY":
            return self.generate_daily_periods(indicator)
        if normalized_name == "WEEKLY":
            return self.generate_weekly_periods(indicator)
        if normalized_name == "MONTHLY":
            return self.generate_monthly_periods(indicator)
        if normalized_name == "BIMONTHLY":
            return self.generate_monthly_periods(indicator, month_step=2)
        if normalized_name == "QUARTERLY":
            return self.generate_quarterly_periods(indicator)
        if normalized_name == "SEMIANNUAL":
            return self.generate_monthly_periods(indicator, month_step=6)
        if normalized_name == "ANNUAL":
            return self.generate_yearly_periods(indicator)
        return []

    def _normalize_periodicity_name(self, periodicity_name: str) -> str:
        """
        Permite usar catalogos en espanol o ingles sin romper la generacion.
        """
        normalized = unicodedata.normalize("NFD", periodicity_name or "")
        normalized = "".join(char for char in normalized if unicodedata.category(char) != "Mn")
        normalized = normalized.upper().strip()
        aliases = {
            "DIARIO": "DAILY",
            "DIARIA": "DAILY",
            "SEMANAL": "WEEKLY",
            "MENSUAL": "MONTHLY",
            "BIMESTRAL": "BIMONTHLY",
            "TRIMESTRAL": "QUARTERLY",
            "SEMESTRAL": "SEMIANNUAL",
            "ANUAL": "ANNUAL",
            "ANUALMENTE": "ANNUAL",
        }
        return aliases.get(normalized, normalized)

    def _has_followups(self, db: Session, indicator_id: int) -> bool:
        """
        Revisa si el indicador ya tiene seguimientos.
        """
        statement = select(func.count(IndicatorFollowupPeriod.id)).where(
            IndicatorFollowupPeriod.indicator_id == indicator_id
        )
        return (db.scalar(statement) or 0) > 0

    def _make_period(
        self,
        indicator_id: int,
        period_name: str,
        period_start: date,
        period_end: date,
    ) -> IndicatorFollowupPeriod:
        """
        Crea el objeto de seguimiento.
        """
        return IndicatorFollowupPeriod(
            indicator_id=indicator_id,
            period_name=period_name,
            period_start=period_start,
            period_end=period_end,
            due_date=period_end,
            status=FollowupPeriodStatus.PENDING,
        )

    def _month_period_name(self, period_start: date, period_end: date) -> str:
        """
        Arma el nombre de un periodo mensual.
        """
        if period_start.month == period_end.month and period_start.year == period_end.year:
            return f"{MONTH_NAMES[period_start.month]} {period_start.year}"
        return f"{MONTH_NAMES[period_start.month]}-{MONTH_NAMES[period_end.month]} {period_end.year}"

    def _add_months(self, value: date, months: int) -> date:
        """
        Suma meses a una fecha.
        """
        month_index = value.month - 1 + months
        year = value.year + month_index // 12
        month = month_index % 12 + 1
        return date(year, month, 1)


followup_generation_service = FollowupGenerationService()
