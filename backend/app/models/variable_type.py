from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel


class VariableType(BaseModel):
    __tablename__ = "variable_types"
    __has_created_at__ = False
    __has_updated_at__ = False

    name: Mapped[str | None] = mapped_column(String(100), nullable=True)

    indicator_variables: Mapped[list["IndicatorVariable"]] = relationship(back_populates="variable_type")
