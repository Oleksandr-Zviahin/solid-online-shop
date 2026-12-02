"""Runner for the SQL migrations: numbered *.sql files in the top-level migrations directory."""

import logging
from pathlib import Path

from sqlalchemy import Engine, text

log = logging.getLogger(__name__)

MIGRATIONS_DIR = Path(__file__).resolve().parent.parent / "migrations"


def apply_migrations(engine: Engine, directory: Path = MIGRATIONS_DIR) -> list[str]:
    """Apply every pending migration, each in its own transaction. Returns the applied names."""
    with engine.begin() as connection:
        connection.execute(text(
            "CREATE TABLE IF NOT EXISTS schema_migrations ("
            " name TEXT PRIMARY KEY,"
            " applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW()"
            ")"
        ))
        applied = set(connection.scalars(text("SELECT name FROM schema_migrations")))

    pending = sorted(path for path in directory.glob("*.sql") if path.stem not in applied)

    for path in pending:
        with engine.begin() as connection:
            # The raw driver cursor runs a whole multi-statement file in one call.
            connection.connection.cursor().execute(path.read_text())
            connection.execute(text("INSERT INTO schema_migrations (name) VALUES (:name)"), {"name": path.stem})
        log.info("Applied migration %s", path.stem)

    return [path.stem for path in pending]
