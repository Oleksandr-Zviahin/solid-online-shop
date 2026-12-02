import logging

from flask import Blueprint, jsonify
from sqlalchemy import text

from database import db_session

log = logging.getLogger(__name__)

blueprint = Blueprint("health", __name__)


@blueprint.route("/health")
def health_check():
    try:
        db_session.execute(text("SELECT 1"))
    except Exception:
        log.exception("Health check failed")
        return jsonify(status="error"), 503

    return jsonify(status="ok")
