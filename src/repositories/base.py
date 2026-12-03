import uuid

from database import db_session
from models import Base


class BaseRepository[ModelT: Base]:
    """
    Commands and queries for one model.
    A subclass sets `model` and adds the queries that only its model needs.
    A repository never commits: it only flushes, the domain owns the transaction.
    """

    model: type[ModelT]
    session = db_session

    def get(self, id: uuid.UUID, for_update: bool = False) -> ModelT | None:
        return self.session.get(self.model, id, with_for_update=for_update or None)

    def create(self, **values) -> ModelT:
        instance = self.model(**values)
        self.session.add(instance)
        self.session.flush()
        return instance

    def update(self, instance: ModelT, **values) -> None:
        for name, value in values.items():
            setattr(instance, name, value)
        self.session.flush()
