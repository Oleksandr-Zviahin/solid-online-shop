-- Payment part of the schema: bills and payments.

-- A cart is frozen as soon as a bill is issued for it. My vision of how it should work ;)
-- New status value:
--   awaiting_payment — a bill is issued, the cart can no longer be changed. If you need, you create new cart.
ALTER TABLE carts
    DROP CONSTRAINT carts_status_check,
    ADD CONSTRAINT carts_status_check
        CHECK (status IN ('active', 'awaiting_payment', 'checked_out', 'abandoned'));


-- A bill issued for a cart. It's some kind of finalization of cart to go on payment step, where user will
-- no longer could change cart.
-- Status values:
--   open — waiting for payment.
--   paid — the user paid this bill.
CREATE TABLE bills (
    id         UUID           PRIMARY KEY DEFAULT gen_random_uuid(),
    cart_id    UUID           NOT NULL UNIQUE REFERENCES carts(id),
    amount     NUMERIC(12, 2) NOT NULL CHECK (amount > 0),
    currency   CHAR(3)        NOT NULL,
    status     TEXT           NOT NULL DEFAULT 'open'
                              CHECK (status IN ('open', 'paid')),
    created_at TIMESTAMPTZ    NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ    NOT NULL DEFAULT NOW()
);

-- A bill can have many attempts: a new one is made after a failed one.
-- Status values:
--   pending   — sent to the provider, the result is not known yet.
--   succeeded — the provider charged the card.
--   failed    — the provider declined the charge.
-- The provider_* columns and extra_data are filled from the provider's answer:
--   provider_processed_at — when the provider processed the charge.
--   provider_commission   — what the provider keeps for the charge, in the bill currency.
--   extra_data            — everything else the provider sent back, stored as is.
CREATE TABLE payments (
    id                    UUID           PRIMARY KEY DEFAULT gen_random_uuid(),
    bill_id               UUID           NOT NULL REFERENCES bills(id),
    payment_method_id     UUID           NOT NULL REFERENCES user_payment_methods(id),
    status                TEXT           NOT NULL DEFAULT 'pending'
                                         CHECK (status IN ('pending', 'succeeded', 'failed')),
    provider_payment_id   TEXT           UNIQUE,
    provider_processed_at TIMESTAMPTZ,
    provider_commission   NUMERIC(12, 2) CHECK (provider_commission >= 0),
    failure_reason        TEXT,
    extra_data            JSONB,
    created_at            TIMESTAMPTZ    NOT NULL DEFAULT NOW(),
    updated_at            TIMESTAMPTZ    NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_payments_bill_id ON payments(bill_id);

-- A bill has at most one attempt that is pending or succeeded.
-- This is what protects a bill from being charged twice.
CREATE UNIQUE INDEX uq_payments_bill_open
    ON payments(bill_id) WHERE status IN ('pending', 'succeeded');
