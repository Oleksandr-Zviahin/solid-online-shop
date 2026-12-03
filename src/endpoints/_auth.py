"""Some simple token authorization, because I believe it should be somewhere here"""
import hmac
from functools import wraps

from flask import current_app, request

from endpoints._errors import error_response


def require_api_token(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        scheme, _, token = request.headers.get("Authorization", "").partition(" ")
        expected = current_app.config["API_TOKEN"]

        if scheme.lower() != "bearer" or not token or not hmac.compare_digest(token.encode(), expected.encode()):
            return error_response(401, "unauthorized", "A valid API token is required.")

        return view(*args, **kwargs)

    return wrapper
