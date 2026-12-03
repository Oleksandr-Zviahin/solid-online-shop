# solid-online-shop
Test-home task from solid.

## How to run
Requirements: python 3.13(tested on this version, could work with 3.12), Docker. Run every command from the repository root.

### 1. Start PostgreSQL via docker for test purpose(optional step for case if you don't have it). Predefined values also just for test purpose

```bash
docker run -d \
  --name solid-shop-postgres \
  -e POSTGRES_USER=shop \
  -e POSTGRES_PASSWORD=shop \
  -e POSTGRES_DB=shop \
  -p 5432:5432 \
  -v solid-shop-pgdata:/var/lib/postgresql/data \
  postgres:17-alpine
```

### 2. Install dependencies

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install poetry
poetry install
```

### 3. Configure

The default settings match the PostgreSQL command above, so this step is optional.
To change a setting, copy `.env.example` to `.env` and edit it:

```bash
cp .env.example .env
```

### 4. Apply the database migrations

```bash
flask --app src/shop migrate
```

### 5. Start the server

```bash
flask --app src/shop run --port 5555
```

Check that the service is up:

```bash
curl http://localhost:5555/health
```

### 6. How to run the tests

All works with simple command:

```bash
pytest
```

## Payment endpoint

```
POST /carts/<cart_id>/payments
Authorization: Bearer <APP_API_TOKEN>
```

Starts a payment for the cart. The request has no body: the amount comes from the cart,
the card is the default payment method of the cart owner.

- The first call issues a bill for the cart and freezes the cart (`awaiting_payment`).
- Every call adds one payment attempt to the bill and sends it to the payment provider.
- A successful attempt marks the bill as `paid` and the cart as `checked_out`.
- After a declined card the bill stays open, so the next call is a new attempt for the same bill.

Response `201`:

```json
{
  "id": "11111111-1111-1111-1111-111111111111",
  "bill_id": "11111111-1111-1111-1111-111111111111",
  "amount": "1.00",
  "currency": "USD",
  "status": "succeeded",
  "failure_reason": null,
  "created_at": "2026-12-03T18:00:00.000000Z"
}
```

A declined card is also `201`: the attempt was created, its `status` is `failed` and
`failure_reason` says why.

Errors have one format, `{"error": {"code": "...", "message": "..."}}`:

| Status | `code`                     | When                                                         |
|--------|----------------------------|--------------------------------------------------------------|
| 400    | `invalid_request`          | The cart id in the URL is not a UUID                         |
| 401    | `unauthorized`             | The `Authorization` header is missing or the token is wrong  |
| 404    | `cart_not_found`           | There is no cart with this id                                |
| 409    | `cart_already_paid`        | The cart is `checked_out`                                    |
| 409    | `cart_abandoned`           | The cart is `abandoned`                                      |
| 409    | `payment_in_progress`      | The bill already has an attempt with an unknown result       |
| 422    | `cart_empty`               | The cart has no items or its total is zero                   |
| 422    | `payment_method_not_found` | The cart owner has no default payment method                 |
| 502    | `payment_provider_error`   | The provider did not answer, the attempt stays `pending`     |

### Try requests:

The migrations(0002) add four users with an active cart each, one per scenario.
`local-dev-token` is the default value of `APP_API_TOKEN`. Examples lower should use it, if you want you can change it.

Oleksandr — the payment succeeds (a second call returns `409 cart_already_paid`):

```bash
curl -X POST -H "Authorization: Bearer local-dev-token" http://localhost:5555/carts/c3c3c3c3-c3c3-c3c3-c3c3-c3c3c3c3c3c3/payments
```

Dmytro — the card is declined:

```bash
curl -X POST -H "Authorization: Bearer local-dev-token" http://localhost:5555/carts/c4c4c4c4-c4c4-c4c4-c4c4-c4c4c4c4c4c4/payments
```

Andrey — the provider is unavailable, `502` (a second call returns `409 payment_in_progress`):

```bash
curl -X POST -H "Authorization: Bearer local-dev-token" http://localhost:5555/carts/c5c5c5c5-c5c5-c5c5-c5c5-c5c5c5c5c5c5/payments
```

Mykola — no saved card, `422`:

```bash
curl -X POST -H "Authorization: Bearer local-dev-token" http://localhost:5555/carts/c6c6c6c6-c6c6-c6c6-c6c6-c6c6c6c6c6c6/payments
```

### Overall idea

- Two tables are added: `bills` (what the user owes for a cart, one bill per cart) and
  `payments` (attempts to pay a bill through the provider).
- The attempt is saved as `pending` and committed before the provider is called. If the
  process dies in the middle of the call, the database still shows that the card may have been charged.
- The provider is called outside a database transaction, with the payment id as the idempotency key.
- What the provider reports about the charge is stored with the attempt: when it processed the
  charge (`provider_processed_at`), its commission (`provider_commission`) and any other data it
  sent back (`extra_data`, JSONB). These columns are for the shop, the endpoint does not return them.
- Double charging is blocked by state, not detected afterwards: a bill can have only one attempt
  that is `pending` or `succeeded`. A partial unique index enforces this in the database, and the
  cart row is locked while the attempt is created, so parallel requests for one cart cannot both pass.

## Some assumptions during working on this task

- **The cart total comes from an existing service.** The task says it already exists, so
  `src/domain/cart_total.py` is only a stub for it: it sums the cart items.
- **Authorization is a stub.** Every client sends one static token (`APP_API_TOKEN`). The token
  says that the caller is trusted, it does not say who the user is, so the payer is the owner
  of the cart. Real authorization would also check that the cart belongs to the caller.
- **A cart in `awaiting_payment` is not changed.** The cart service must not add or remove items
  after the bill is issued, otherwise the bill amount would be wrong.
- **The shop works with one currency.** So the currency logic is left out: there is no
  conversion and no check that all items of a cart share a currency. A bill only stores the
  currency of the cart items next to the amount, and the provider is charged in that currency.
- **The user pays the whole amount with the default card.** No partial payments, no choice of card.
- **Stock is not touched.** Reserving and reducing `stock_quantity` is outside the task.

## What is missing by purpose

- **A callback from the provider and a reconciliation job.** When the provider does not answer,
  the attempt stays `pending` and blocks the bill. Only the provider knows the real result, so
  something has to ask it or receive it. This is the main gap of the current schema.
- Real authorization.
- Refunds.
- A way to return a cart to editing after a failed payment.
