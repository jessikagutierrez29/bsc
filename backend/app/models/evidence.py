from sqlalchemy import BigInteger, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel


class Evidence(BaseModel):
    __tablename__ = "evidences"
    __has_updated_at__ = False

    submission_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("followup_submissions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    file_name: Mapped[str | None] = mapped_column(String(500), nullable=True)
    file_path: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    mime_type: Mapped[str | None] = mapped_column(String(255), nullable=True)
    file_size: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    uploaded_by: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=True, index=True)

    submission: Mapped["FollowupSubmission"] = relationship(back_populates="evidences")
    uploaded_by_user: Mapped["User | None"] = relationship(back_populates="evidences")
