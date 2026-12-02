import uuid
from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import ForeignKey, Numeric, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base


class PaymentStatus(StrEnum):
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, server_default=func.gen_random_uuid())
    bill_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("bills.id"))
    payment_method_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user_payment_methods.id"))
    status: Mapped[str] = mapped_column(server_default=PaymentStatus.PENDING)
    provider_payment_id: Mapped[str | None] = mapped_column(unique=True)
    provider_processed_at: Mapped[datetime | None]
    provider_commission: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    failure_reason: Mapped[str | None]
    extra_data: Mapped[dict | None] = mapped_column(JSONB(none_as_null=True))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())
