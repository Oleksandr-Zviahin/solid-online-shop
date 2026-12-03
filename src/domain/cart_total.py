import uuid
from decimal import Decimal
from typing import NamedTuple

from domain.base import BaseDomain
from repositories import CartRepository


class CartTotal(NamedTuple):
    amount: Decimal
    currency: str


class CartTotalDomain(BaseDomain):
    def __init__(self) -> None:
        self.carts = CartRepository()

    def calculate(self, cart_id: uuid.UUID) -> CartTotal | None:
        """Needs for bill purpose. Because somehow we should put amount in bill"""
        items = self.carts.get_items(cart_id)
        if not items:
            return None

        amount = sum((item.quantity * item.unit_price for item in items), Decimal(0))
        return CartTotal(amount=amount, currency=items[0].currency)
