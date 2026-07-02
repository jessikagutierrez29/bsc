from app.schemas.base import IdMixin, ORMBaseModel


class VariableTypeBase(ORMBaseModel):
    name: str | None = None


class VariableTypeCreate(VariableTypeBase):
    pass


class VariableTypeUpdate(ORMBaseModel):
    name: str | None = None


class VariableTypeRead(VariableTypeBase, IdMixin):
    pass
