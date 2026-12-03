import uuid

from sqlalchemy import select
from models import Bill
from repositories.base import BaseRepository


class BillRepository(BaseRepository[Bill]):
    model = Bill

    def get_for_cart(self, cart_id: uuid.UUID) -> Bill | None:
        return self.session.scalar(select(Bill).where(Bill.cart_id == cart_id))
