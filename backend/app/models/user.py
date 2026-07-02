from sqlalchemy import BigInteger, Boolean
from sqlalchemy import Enum as SAEnum
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel
from app.models.enums import UserRole


class User(BaseModel):
    __tablename__ = "users"

    area_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("areas.id"), nullable=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(SAEnum(UserRole, name="user_role"), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    area: Mapped["Area | None"] = relationship(back_populates="users")
    assigned_indicators: Mapped[list["Indicator"]] = relationship(back_populates="assigned_user")
    followup_submissions: Mapped[list["FollowupSubmission"]] = relationship(back_populates="submitted_by_user")
    evidences: Mapped[list["Evidence"]] = relationship(back_populates="uploaded_by_user")
    alerts: Mapped[list["Alert"]] = relationship(back_populates="assigned_user")
    audit_logs: Mapped[list["AuditLog"]] = relationship(back_populates="user")
    notifications: Mapped[list["Notification"]] = relationship(back_populates="user")
    resources: Mapped[list["Resource"]] = relationship(back_populates="responsible_user")
    strategic_actions: Mapped[list["StrategicAction"]] = relationship(back_populates="responsible_user")
    strategic_action_updates: Mapped[list["StrategicActionUpdate"]] = relationship(back_populates="updated_by_user")
