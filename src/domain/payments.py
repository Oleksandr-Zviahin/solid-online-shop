import logging
import uuid

from domain.base import BaseDomain
from domain.cart_total import CartTotalDomain
from domain.exceptions import (
    CartAbandoned,
    CartAlreadyPaid,
    CartEmpty,
    CartNotFound,
    PaymentInProgress,
    PaymentMethodNotFound,
    PaymentProviderUnavailable,
)
from models import Bill, BillStatus, Cart, CartStatus, PaymentStatus
from payment_provider import MockPaymentProvider, PaymentProvider, PaymentProviderError
from repositories import BillRepository, CartRepository, PaymentMethodRepository, PaymentRepository
from schemas import PaymentResponse

log = logging.getLogger(__name__)


class PaymentDomain(BaseDomain):
    def __init__(self, provider: PaymentProvider | None = None) -> None:
        self.provider = provider or MockPaymentProvider()
        self.cart_total = CartTotalDomain()
        self.carts = CartRepository()
        self.bills = BillRepository()
        self.payment_methods = PaymentMethodRepository()
        self.payments = PaymentRepository()

    def start_payment(self, cart_id: uuid.UUID) -> PaymentResponse:
        """
        Charge the cart owner's default payment method for the cart.
        The first call issues a bill and freezes the cart.
        Every call adds one payment attempt.
        Returns the attempt with its final status.
        """
        with self.transaction():
            cart = self.carts.get(cart_id, for_update=True)
            if cart is None:
                raise CartNotFound

            payment_method = self.payment_methods.get_default_for_user(cart.user_id)
            if payment_method is None:
                raise PaymentMethodNotFound

            bill = self._get_bill_to_pay(cart)
            payment = self.payments.create(bill_id=bill.id, payment_method_id=payment_method.id)
            charge = dict(
                token=payment_method.provider_token,
                amount=bill.amount,
                currency=bill.currency,
                idempotency_key=str(payment.id),
            )

        # The provider is called outside a database transaction: no connection or row lock is held
        # during the network call. The pending attempt is what blocks a second charge meanwhile.
        try:
            result = self.provider.charge(**charge)
        except PaymentProviderError as error:
            # The result is unknown, so the attempt stays pending.
            log.exception("Payment provider failed for payment %s", charge["idempotency_key"])
            raise PaymentProviderUnavailable from error

        with self.transaction():
            self.payments.update(
                payment,
                status=PaymentStatus.SUCCEEDED if result.succeeded else PaymentStatus.FAILED,
                provider_payment_id=result.provider_payment_id,
                provider_processed_at=result.processed_at,
                provider_commission=result.commission,
                failure_reason=result.failure_reason,
                extra_data=result.extra_data,
            )
            if result.succeeded:
                self.bills.update(bill, status=BillStatus.PAID)
                self.carts.update(cart, status=CartStatus.CHECKED_OUT)

        return PaymentResponse(
            id=payment.id,
            bill_id=bill.id,
            amount=bill.amount,
            currency=bill.currency,
            status=payment.status,
            failure_reason=payment.failure_reason,
            created_at=payment.created_at,
        )

    def _get_bill_to_pay(self, cart: Cart) -> Bill:
        if cart.status == CartStatus.CHECKED_OUT:
            raise CartAlreadyPaid

        if cart.status == CartStatus.ABANDONED:
            raise CartAbandoned

        if cart.status == CartStatus.AWAITING_PAYMENT:
            bill = self.bills.get_for_cart(cart.id)

            if self.payments.has_pending_for_bill(bill.id):
                raise PaymentInProgress

            return bill

        total = self.cart_total.calculate(cart.id)
        if total is None or total.amount <= 0:
            raise CartEmpty

        bill = self.bills.create(cart_id=cart.id, amount=total.amount, currency=total.currency)
        self.carts.update(cart, status=CartStatus.AWAITING_PAYMENT)
        return bill
