import uuid

from flask import Blueprint, jsonify

from endpoints._auth import require_api_token

blueprint = Blueprint("payments", __name__)


@blueprint.route("/carts/<cart_id>/payments", methods=["POST"])
@require_api_token
def create_payment(cart_id: str):
    """Future endpoint"""

    return {}, 201
