import logging

import click
from flask import Flask

from database import db_session, init_database
from endpoints import init_endpoints
from migrator import apply_migrations

app = Flask(__name__)
app.config.from_object("config")

logging.basicConfig(level=app.config["LOG_LEVEL"], format="%(asctime)s [%(name)s:%(levelname)s] %(message)s")

init_endpoints(app)
engine = init_database(app.config["DB_CONFIG"])


@app.teardown_appcontext
def close_db_session(exc):
    db_session.remove()


@app.cli.command("migrate")
def migrate_command():
    """Apply pending SQL migrations from the migrations directory."""
    applied = apply_migrations(engine)
    click.echo(f"Applied migrations: {', '.join(applied)}" if applied else "No pending migrations.")
