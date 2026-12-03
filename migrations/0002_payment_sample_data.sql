--  Sample data for trying the payment endpoint with different scenarios:
--      Oleksandr — the payment succeeds.
--      Dmytro — the card is declined.
--      Andrey — the provider is unavailable.
--      Mykola — the user has no saved payment method.

INSERT INTO users (id, email, name) VALUES
    ('33333333-3333-3333-3333-333333333333', 'oleksandr@example.com', 'Oleksandr'),
    ('44444444-4444-4444-4444-444444444444', 'dmytro@example.com',    'Dmytro'),
    ('55555555-5555-5555-5555-555555555555', 'andrey@example.com',    'Andrey'),
    ('66666666-6666-6666-6666-666666666666', 'mykola@example.com',    'Mykola');

INSERT INTO carts (id, user_id, status) VALUES
    ('c3c3c3c3-c3c3-c3c3-c3c3-c3c3c3c3c3c3', '33333333-3333-3333-3333-333333333333', 'active'),
    ('c4c4c4c4-c4c4-c4c4-c4c4-c4c4c4c4c4c4', '44444444-4444-4444-4444-444444444444', 'active'),
    ('c5c5c5c5-c5c5-c5c5-c5c5-c5c5c5c5c5c5', '55555555-5555-5555-5555-555555555555', 'active'),
    ('c6c6c6c6-c6c6-c6c6-c6c6-c6c6c6c6c6c6', '66666666-6666-6666-6666-666666666666', 'active');

INSERT INTO cart_items (cart_id, product_id, quantity, unit_price) VALUES
    -- Oleksandr: 45.00 + 2 * 12.50 = 70.00
    ('c3c3c3c3-c3c3-c3c3-c3c3-c3c3c3c3c3c3', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 1, 45.00),
    ('c3c3c3c3-c3c3-c3c3-c3c3-c3c3c3c3c3c3', 'cccccccc-cccc-cccc-cccc-cccccccccccc', 2, 12.50),
    -- Dmytro: 89.99
    ('c4c4c4c4-c4c4-c4c4-c4c4-c4c4c4c4c4c4', 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', 1, 89.99),
    -- Andrey: 2 * 45.00 = 90.00
    ('c5c5c5c5-c5c5-c5c5-c5c5-c5c5c5c5c5c5', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 2, 45.00),
    -- Mykola: 3 * 12.50 = 37.50
    ('c6c6c6c6-c6c6-c6c6-c6c6-c6c6c6c6c6c6', 'cccccccc-cccc-cccc-cccc-cccccccccccc', 3, 12.50);

INSERT INTO user_payment_methods (id, user_id, provider_token, last_four, is_default) VALUES
    ('33333333-2222-3333-4444-555555555555', '33333333-3333-3333-3333-333333333333', 'tok_test_oleksandr_visa', '4242', TRUE),
    ('44444444-2222-3333-4444-555555555555', '44444444-4444-4444-4444-444444444444', 'tok_test_dmytro_declined', '0002', TRUE),
    ('55555555-2222-3333-4444-555555555555', '55555555-5555-5555-5555-555555555555', 'tok_test_andrey_unavailable', '9995', TRUE);
