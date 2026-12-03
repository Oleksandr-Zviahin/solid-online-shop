import uuid
import pytest

from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from database import db_session
from endpoints.payments import payment_domain
from models import Bill, BillStatus, CartStatus, Payment, PaymentStatus, UserPaymentMethod
from shop import app
from tests._testutils import (
    TOKEN_DECLINED,
    TOKEN_OK,
    TOKEN_UNAVAILABLE,
    add_default_card,
    error_code,
    get_bill,
    get_cart,
    get_payments,
    make_cart,
    pay,
)


def test_payment_succeeds(client, mocker):
    charge = mocker.spy(payment_domain.provider, "charge")
    cart_id = make_cart()

    resp = pay(client, cart_id)

    assert resp.status_code == 201
    body = resp.get_json()
    bill = get_bill(cart_id)
    assert body == {
        "id": body["id"],
        "bill_id": str(bill.id),
        "amount": "70.00",
        "currency": "USD",
        "status": "succeeded",
        "failure_reason": None,
        "created_at": body["created_at"],
    }

    assert (bill.amount, bill.currency, bill.status) == (Decimal("70.00"), "USD", BillStatus.PAID)
    assert get_cart(cart_id).status == CartStatus.CHECKED_OUT

    [payment] = get_payments(bill.id)
    assert str(payment.id) == body["id"]
    assert payment.status == PaymentStatus.SUCCEEDED
    assert payment.provider_payment_id is not None
    assert payment.provider_processed_at is not None
    assert payment.provider_commission == Decimal("1.40")
    assert payment.extra_data == {"authorization_code": "MOCK-OK"}

    charge.assert_called_once_with(
        token=TOKEN_OK, amount=Decimal("70.00"), currency="USD", idempotency_key=body["id"]
    )


def test_declined_card(client):
    cart_id = make_cart(token=TOKEN_DECLINED)

    resp = pay(client, cart_id)

    assert resp.status_code == 201
    body = resp.get_json()
    assert body["status"] == "failed"
    assert body["failure_reason"] == "card_declined"

    bill = get_bill(cart_id)
    assert bill.status == BillStatus.OPEN
    assert get_cart(cart_id).status == CartStatus.AWAITING_PAYMENT
    [payment] = get_payments(bill.id)
    assert payment.status == PaymentStatus.FAILED
    assert payment.provider_processed_at is not None
    assert payment.provider_commission is None
    assert payment.extra_data == {"decline_code": "insufficient_funds"}


def test_retry_after_declined_card_uses_the_same_bill(client):
    cart_id = make_cart(token=TOKEN_DECLINED)
    declined = pay(client, cart_id).get_json()

    add_default_card(get_cart(cart_id).user_id, TOKEN_OK)
    db_session.commit()
    resp = pay(client, cart_id)

    assert resp.status_code == 201
    body = resp.get_json()
    assert body["status"] == "succeeded"
    assert body["bill_id"] == declined["bill_id"]
    assert body["id"] != declined["id"]

    bill = get_bill(cart_id)
    assert bill.status == BillStatus.PAID
    assert get_cart(cart_id).status == CartStatus.CHECKED_OUT
    assert sorted(payment.status for payment in get_payments(bill.id)) == ["failed", "succeeded"]


def test_paid_cart_cannot_be_paid_again(client, mocker):
    charge = mocker.spy(payment_domain.provider, "charge")
    cart_id = make_cart()
    assert pay(client, cart_id).status_code == 201

    resp = pay(client, cart_id)

    assert resp.status_code == 409
    assert error_code(resp) == "cart_already_paid"
    assert charge.call_count == 1
    assert len(get_payments(get_bill(cart_id).id)) == 1


def test_provider_unavailable_leaves_the_payment_pending(client):
    cart_id = make_cart(token=TOKEN_UNAVAILABLE)

    resp = pay(client, cart_id)

    assert resp.status_code == 502
    assert error_code(resp) == "payment_provider_error"

    bill = get_bill(cart_id)
    assert bill.status == BillStatus.OPEN
    assert get_cart(cart_id).status == CartStatus.AWAITING_PAYMENT
    [payment] = get_payments(bill.id)
    assert payment.status == PaymentStatus.PENDING
    assert (payment.provider_processed_at, payment.provider_commission, payment.extra_data) == (None, None, None)


def test_second_payment_is_rejected_while_one_is_pending(client, mocker):
    cart_id = make_cart(token=TOKEN_UNAVAILABLE)
    assert pay(client, cart_id).status_code == 502
    charge = mocker.spy(payment_domain.provider, "charge")

    resp = pay(client, cart_id)

    assert resp.status_code == 409
    assert error_code(resp) == "payment_in_progress"
    charge.assert_not_called()
    assert len(get_payments(get_bill(cart_id).id)) == 1


def test_cart_not_found(client):
    resp = pay(client, uuid.uuid4())

    assert resp.status_code == 404
    assert error_code(resp) == "cart_not_found"


def test_malformed_cart_id(client):
    resp = pay(client, "not-a-uuid")

    assert resp.status_code == 400
    assert error_code(resp) == "invalid_request"
    assert resp.get_json()["error"]["message"].startswith("cart_id: ")


def test_abandoned_cart(client):
    cart_id = make_cart(status=CartStatus.ABANDONED)

    resp = pay(client, cart_id)

    assert resp.status_code == 409
    assert error_code(resp) == "cart_abandoned"
    assert get_bill(cart_id) is None


def test_empty_cart(client):
    cart_id = make_cart(items=())

    resp = pay(client, cart_id)

    assert resp.status_code == 422
    assert error_code(resp) == "cart_empty"
    assert get_bill(cart_id) is None
    assert get_cart(cart_id).status == CartStatus.ACTIVE


def test_no_default_payment_method(client):
    cart_id = make_cart(token=None)

    resp = pay(client, cart_id)

    assert resp.status_code == 422
    assert error_code(resp) == "payment_method_not_found"
    assert get_bill(cart_id) is None
    assert get_cart(cart_id).status == CartStatus.ACTIVE


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Authorization": app.config["API_TOKEN"]},
        {"Authorization": f"Basic {app.config['API_TOKEN']}"},
        {"Authorization": "Bearer wrong-token"},
        {"Authorization": "Bearer "},
    ],
    ids=["no header", "no scheme", "wrong scheme", "wrong token", "empty token"],
)
def test_unauthorized(client, headers):
    cart_id = make_cart()

    resp = pay(client, cart_id, headers=headers)

    assert resp.status_code == 401
    assert error_code(resp) == "unauthorized"
    assert get_bill(cart_id) is None


def test_schema_allows_one_bill_per_cart():
    cart_id = make_cart()
    db_session.add(Bill(cart_id=cart_id, amount=Decimal("70.00"), currency="USD"))
    db_session.flush()

    db_session.add(Bill(cart_id=cart_id, amount=Decimal("70.00"), currency="USD"))
    with pytest.raises(IntegrityError, match="bills_cart_id_key"):
        db_session.flush()


@pytest.mark.parametrize("first_status", [PaymentStatus.PENDING, PaymentStatus.SUCCEEDED])
def test_schema_allows_one_live_payment_per_bill(first_status):
    cart_id = make_cart()
    payment_method_id = db_session.scalar(select(UserPaymentMethod.id).where(UserPaymentMethod.is_default))
    bill = Bill(cart_id=cart_id, amount=Decimal("70.00"), currency="USD")
    db_session.add(bill)
    db_session.flush()
    db_session.add_all([
        Payment(bill_id=bill.id, payment_method_id=payment_method_id, status=PaymentStatus.FAILED),
        Payment(bill_id=bill.id, payment_method_id=payment_method_id, status=PaymentStatus.FAILED),
        Payment(bill_id=bill.id, payment_method_id=payment_method_id, status=first_status),
    ])
    db_session.flush()

    db_session.add(Payment(bill_id=bill.id, payment_method_id=payment_method_id))
    with pytest.raises(IntegrityError, match="uq_payments_bill_open"):
        db_session.flush()
