from flask import Flask, jsonify
from flask.typing import ResponseReturnValue
from pydantic import ValidationError

from domain import exceptions

STATUS_CODES = {
    exceptions.CartNotFound: 404,
    exceptions.CartAlreadyPaid: 409,
    exceptions.CartAbandoned: 409,
    exceptions.PaymentInProgress: 409,
    exceptions.CartEmpty: 422,
    exceptions.PaymentMethodNotFound: 422,
    exceptions.PaymentProviderUnavailable: 502,
}


def error_response(status_code: int, code: str, message: str) -> ResponseReturnValue:
    return jsonify(error={"code": code, "message": message}), status_code


def handle_domain_error(error: exceptions.DomainError) -> ResponseReturnValue:
    return error_response(STATUS_CODES[type(error)], error.code, error.message)


def handle_validation_error(error: ValidationError) -> ResponseReturnValue:
    """The request did not pass its schema."""
    details = "; ".join(f"{'.'.join(map(str, item['loc']))}: {item['msg']}" for item in error.errors())
    return error_response(400, "invalid_request", details)


def init_error_handlers(app: Flask) -> None:
    app.register_error_handler(exceptions.DomainError, handle_domain_error)
    app.register_error_handler(ValidationError, handle_validation_error)
