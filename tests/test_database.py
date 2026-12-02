from sqlalchemy import text

from database import db_session
from tests.conftest import SHOP_DB_NAME


def test_tests_use_throwaway_database():
    assert db_session.execute(text("SELECT current_database()")).scalar_one() == SHOP_DB_NAME
