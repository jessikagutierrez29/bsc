from app.schemas.base import CreatedAtMixin, IdMixin, ORMBaseModel


class EvidenceBase(ORMBaseModel):
    submission_id: int
    file_name: str | None = None
    file_path: str | None = None
    mime_type: str | None = None
    file_size: int | None = None
    uploaded_by: int | None = None


class EvidenceCreate(EvidenceBase):
    pass


class EvidenceUpdate(ORMBaseModel):
    submission_id: int | None = None
    file_name: str | None = None
    file_path: str | None = None
    mime_type: str | None = None
    file_size: int | None = None
    uploaded_by: int | None = None


class EvidenceRead(EvidenceBase, IdMixin, CreatedAtMixin):
    pass
