from uuid import uuid4

import pytest
from pytest_postgresql.janitor import DatabaseJanitor

from shop import app
from database import db_session, init_database
from migrator import apply_migrations


SHOP_DB_NAME = f"shop_test_db_{uuid4().hex}"


@pytest.fixture(scope="session", autouse=True)
def shop_db():
    db_config = dict(app.config["DB_CONFIG"], database=SHOP_DB_NAME)

    with DatabaseJanitor(
        user=db_config["user"],
        host=db_config["host"],
        port=db_config["port"],
        dbname=db_config["database"],
        password=db_config["password"],
    ):
        engine = init_database(db_config)
        apply_migrations(engine)

        yield engine

        db_session.remove()
        engine.dispose()


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


@pytest.fixture(scope="function", autouse=True)
def db_transaction(shop_db):
    connection = shop_db.connect()
    transaction = connection.begin()

    db_session.remove()
    db_session.configure(bind=connection, join_transaction_mode="create_savepoint")

    yield transaction

    db_session.remove()
    transaction.rollback()
    connection.close()
