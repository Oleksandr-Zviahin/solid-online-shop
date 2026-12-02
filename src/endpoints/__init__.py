"""Endpoints: entry points that parse the request, validate schemas and call the domain."""

from flask import Flask

from endpoints.health import blueprint as health_blueprint


def init_endpoints(app: Flask) -> None:
    app.register_blueprint(health_blueprint)
