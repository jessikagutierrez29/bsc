"""
Modelo de brecha de recurso.

Representa una brecha encontrada sobre un recurso del BSC.
"""

from sqlalchemy import BigInteger, ForeignKey, String, Text
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel
from app.models.enums import ResourceGapPriority, ResourceGapStatus


class ResourceGap(BaseModel):
    """
    Guarda las brechas asociadas a un recurso.
    """

    __tablename__ = "resource_gaps"

    resource_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("resources.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    impact: Mapped[str | None] = mapped_column(Text, nullable=True)
    priority: Mapped[ResourceGapPriority] = mapped_column(
        SAEnum(ResourceGapPriority, name="resource_gap_priority"),
        nullable=False,
        default=ResourceGapPriority.MEDIUM,
        index=True,
    )
    status: Mapped[ResourceGapStatus] = mapped_column(
        SAEnum(ResourceGapStatus, name="resource_gap_status"),
        nullable=False,
        default=ResourceGapStatus.OPEN,
        index=True,
    )

    resource: Mapped["Resource"] = relationship(back_populates="gaps")
    strategic_actions: Mapped[list["StrategicAction"]] = relationship(back_populates="resource_gap")
    alerts: Mapped[list["Alert"]] = relationship(back_populates="resource_gap")
