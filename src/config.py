import os

from dotenv import load_dotenv

load_dotenv()


def _str(name, default=None):
    value = os.getenv(name)
    return value if value is not None else default


def _int(name, default=None):
    value = os.getenv(name)
    return int(value) if value is not None and value != "" else default


def _bool(name, default=False):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in ("true", "1", "yes", "on")


# APP
APP_ENV = _str("APP_ENV", "development")
DEBUG = _bool("APP_DEBUG", False)
LOG_LEVEL = _str("APP_LOG_LEVEL", "INFO")
API_TOKEN = _str("APP_API_TOKEN", "local-dev-token")

# SHOP_DB
DB_CONFIG = dict(
    host=_str("SHOP_DB_HOST", "localhost"),
    port=_int("SHOP_DB_PORT", 5432),
    database=_str("SHOP_DB_DATABASE", "shop"),
    user=_str("SHOP_DB_USER", "shop"),
    password=_str("SHOP_DB_PASSWORD", "shop"),
    max_connections=_int("SHOP_DB_MAX_CONNECTIONS", 10),
    stale_timeout=_int("SHOP_DB_STALE_TIMEOUT", 300),
)
