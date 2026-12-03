import uuid

from collections.abc import Sequence
from sqlalchemy import Row, select
from models import Cart, CartItem, Product
from repositories.base import BaseRepository


class CartRepository(BaseRepository[Cart]):
    model = Cart

    def get_items(self, cart_id: uuid.UUID) -> Sequence[Row]:
        return self.session.execute(
            select(CartItem.quantity, CartItem.unit_price, Product.currency)
            .join(Product, Product.id == CartItem.product_id)
            .where(CartItem.cart_id == cart_id)
        ).all()
