from sqlalchemy import URL, Engine, create_engine
from sqlalchemy.orm import scoped_session, sessionmaker

db_session = scoped_session(sessionmaker())


def init_database(db_config: dict) -> Engine:
    """Create the engine from a DB_CONFIG-shaped dict and bind the shared session to it."""
    engine = create_engine(
        URL.create(
            "postgresql+psycopg",
            host=db_config["host"],
            port=db_config["port"],
            database=db_config["database"],
            username=db_config["user"],
            password=db_config["password"],
        ),
        pool_size=db_config["max_connections"],
        max_overflow=0,
        pool_recycle=db_config["stale_timeout"],
    )
    db_session.remove()
    db_session.configure(bind=engine)
    return engine
