from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal


class PaymentProviderError(Exception):
    """The provider could not be reached or did not answer."""


@dataclass(frozen=True)
class ChargeResult:
    succeeded: bool
    provider_payment_id: str | None = None
    processed_at: datetime | None = None
    commission: Decimal | None = None
    failure_reason: str | None = None
    # Everything else the provider sent back.
    extra_data: dict | None = None


class PaymentProvider(ABC):
    @abstractmethod
    def charge(self, token: str, amount: Decimal, currency: str, idempotency_key: str) -> ChargeResult:
        """
        Charge the card.
        A repeated call with the same idempotency_key must not charge the card twice.
        Raises PaymentProviderError when the result is unknown.
        """


class MockPaymentProvider(PaymentProvider):
    COMMISSION_RATE = Decimal("0.02") # usually payment provider have commission, so it's just my vision ;)

    def charge(self, token: str, amount: Decimal, currency: str, idempotency_key: str) -> ChargeResult:
        if "unavailable" in token:
            raise PaymentProviderError("Mock provider is unavailable")

        processed_at = datetime.now(timezone.utc)
        if "declined" in token:
            return ChargeResult(
                succeeded=False,
                processed_at=processed_at,
                failure_reason="card_declined",
                extra_data={"decline_code": "insufficient_funds"},
            )
        return ChargeResult(
            succeeded=True,
            provider_payment_id=f"mock_{idempotency_key}",
            processed_at=processed_at,
            commission=(amount * self.COMMISSION_RATE).quantize(Decimal("0.01")),
            extra_data={"authorization_code": "MOCK-OK"},
        )
