-- Example: two products meet all three criteria, each of the others misses one
INSERT INTO products (id, name, category, price_cents, attributes) VALUES
    (1, 'Ada t-shirt red M',  'tshirt', 1990, '{"color": "red",  "size": "M"}'),
    (2, 'Ada t-shirt red L',  'tshirt', 1990, '{"color": "red",  "size": "L"}'),
    (3, 'Grace t-shirt blue M', 'tshirt', 2490, '{"color": "blue", "size": "M"}'),
    (4, 'Red mug',              'mug',    990,  '{"color": "red",  "size": "M"}'),
    (5, 'Grace t-shirt red M V-neck', 'tshirt', 2490, '{"color": "red", "size": "M", "neck": "v"}');
