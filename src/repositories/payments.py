import uuid

from sqlalchemy import select
from models import Payment, PaymentStatus
from repositories.base import BaseRepository


class PaymentRepository(BaseRepository[Payment]):
    model = Payment

    def has_pending_for_bill(self, bill_id: uuid.UUID) -> bool:
        return self.session.scalar(
            select(Payment.id).where(Payment.bill_id == bill_id, Payment.status == PaymentStatus.PENDING).limit(1)
        ) is not None
