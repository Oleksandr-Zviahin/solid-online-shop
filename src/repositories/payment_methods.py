import uuid

from sqlalchemy import select
from models import UserPaymentMethod
from repositories.base import BaseRepository


class PaymentMethodRepository(BaseRepository[UserPaymentMethod]):
    model = UserPaymentMethod

    def get_default_for_user(self, user_id: uuid.UUID) -> UserPaymentMethod | None:
        return self.session.scalar(
            select(UserPaymentMethod)
            .where(UserPaymentMethod.user_id == user_id, UserPaymentMethod.is_default)
            .order_by(UserPaymentMethod.created_at.desc())
            .limit(1)
        )
