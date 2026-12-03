from flask import Flask

from endpoints._errors import init_error_handlers
from endpoints.health import blueprint as health_blueprint
from endpoints.payments import blueprint as payments_blueprint


def init_endpoints(app: Flask) -> None:
    app.register_blueprint(health_blueprint)
    app.register_blueprint(payments_blueprint)
    init_error_handlers(app)
