-- Example: order o-42 is paid, shipping remains
INSERT INTO sagas VALUES ('o-42', 'paid', ['reserve_stock', 'charge_payment']);
