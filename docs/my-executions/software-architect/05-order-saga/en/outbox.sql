-- Good: the state and the event in the same local transaction
BEGIN;
UPDATE sagas SET state = 'completed', done = ARRAY['reserve_stock', 'charge_payment', 'create_shipment']
WHERE order_id = 'o-42';
INSERT INTO outbox (event_id, type, payload) VALUES (gen_random_uuid(), 'OrderConfirmed', '{"order_id": "o-42"}');
COMMIT;
