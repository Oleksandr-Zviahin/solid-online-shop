"""Helpers for the tests"""
import uuid

from decimal import Decimal
from sqlalchemy import select, update

from database import db_session
from models import Bill, Cart, CartItem, CartStatus, Payment, Product, User, UserPaymentMethod
from shop import app

AUTH = {"Authorization": f"Bearer {app.config['API_TOKEN']}"}

# The mock provider decides the result by the card token.
TOKEN_OK = "tok_test_visa"
TOKEN_DECLINED = "tok_test_declined"
TOKEN_UNAVAILABLE = "tok_test_unavailable"


def make_cart(token=TOKEN_OK, items=((1, "45.00"), (2, "12.50")), status=CartStatus.ACTIVE) -> uuid.UUID:
    user = User(email=f"{uuid.uuid4().hex}@example.com", name="Test user")
    product = Product(name="Test product", price=Decimal("1.00"))
    db_session.add_all([user, product])
    db_session.flush()

    cart = Cart(user_id=user.id, status=status)
    db_session.add(cart)
    if token is not None:
        add_default_card(user.id, token)
    db_session.flush()

    for quantity, unit_price in items:
        db_session.add(
            CartItem(cart_id=cart.id, product_id=product.id, quantity=quantity, unit_price=Decimal(unit_price))
        )

    cart_id = cart.id
    db_session.commit()
    return cart_id


def add_default_card(user_id: uuid.UUID, token: str) -> None:
    db_session.execute(update(UserPaymentMethod).where(UserPaymentMethod.user_id == user_id).values(is_default=False))
    db_session.add(UserPaymentMethod(user_id=user_id, provider_token=token, is_default=True))


def pay(client, cart_id, headers=AUTH):
    return client.post(f"/carts/{cart_id}/payments", headers=headers)


def error_code(resp) -> str:
    return resp.get_json()["error"]["code"]


def get_cart(cart_id) -> Cart:
    return db_session.get(Cart, cart_id)


def get_bill(cart_id) -> Bill | None:
    return db_session.scalar(select(Bill).where(Bill.cart_id == cart_id))


def get_payments(bill_id) -> list[Payment]:
    return list(db_session.scalars(select(Payment).where(Payment.bill_id == bill_id)))
