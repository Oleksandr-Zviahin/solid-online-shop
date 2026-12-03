from collections.abc import Iterator
from contextlib import contextmanager

from database import db_session


class BaseDomain:
    """
    Base for the domain classes: business logic on top of repositories.
    A domain class owns the transaction: repositories only flush, the domain commits.
    """

    @contextmanager
    def transaction(self) -> Iterator[None]:
        """Commit when the block ends, roll back if the block raises."""
        try:
            yield
            db_session.commit()
        except Exception:
            db_session.rollback()
            raise
