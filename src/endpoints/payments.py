from flask import Blueprint, jsonify

from domain.payments import PaymentDomain
from endpoints._auth import require_api_token
from schemas import StartPaymentRequest

blueprint = Blueprint("payments", __name__)
payment_domain = PaymentDomain()


@blueprint.route("/carts/<cart_id>/payments", methods=["POST"])
@require_api_token
def create_payment(cart_id: str):
    params = StartPaymentRequest(cart_id=cart_id)
    payment = payment_domain.start_payment(params.cart_id)
    return jsonify(payment.model_dump(mode="json")), 201
