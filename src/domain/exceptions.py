class DomainError(Exception):
    code: str
    message: str

    def __init__(self) -> None:
        super().__init__(self.message)


class CartNotFound(DomainError):
    code = "cart_not_found"
    message = "Cart not found."


class CartAlreadyPaid(DomainError):
    code = "cart_already_paid"
    message = "The cart is already paid."


class CartAbandoned(DomainError):
    code = "cart_abandoned"
    message = "The cart is abandoned and cannot be paid."


class CartEmpty(DomainError):
    code = "cart_empty"
    message = "The cart has nothing to pay for."


class PaymentMethodNotFound(DomainError):
    code = "payment_method_not_found"
    message = "The cart owner has no default payment method."


class PaymentInProgress(DomainError):
    code = "payment_in_progress"
    message = "A payment for this cart is already in progress."


class PaymentProviderUnavailable(DomainError):
    code = "payment_provider_error"
    message = "The payment provider did not answer."
