"""Pydantic schemas. The endpoints validate requests with them, the domain answers with them."""

import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class StartPaymentRequest(BaseModel):
    cart_id: uuid.UUID


class PaymentResponse(BaseModel):
    id: uuid.UUID
    bill_id: uuid.UUID
    amount: Decimal
    currency: str
    status: str
    failure_reason: str | None
    created_at: datetime
