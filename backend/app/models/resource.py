"""
Modelo de recurso.

Representa un recurso necesario para cumplir un KR.
"""

from sqlalchemy import BigInteger, ForeignKey, String, Text
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel
from app.models.enums import ResourceStatus


class Resource(BaseModel):
    """
    Guarda los recursos asociados a un key result.
    """

    __tablename__ = "resources"

    key_result_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("key_results.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    responsible_user_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("users.id"),
        nullable=True,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    resource_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    status: Mapped[ResourceStatus] = mapped_column(
        SAEnum(ResourceStatus, name="resource_status"),
        nullable=False,
        default=ResourceStatus.ACTIVE,
    )

    key_result: Mapped["KeyResult"] = relationship(back_populates="resources")
    responsible_user: Mapped["User | None"] = relationship(back_populates="resources")
    gaps: Mapped[list["ResourceGap"]] = relationship(back_populates="resource")
