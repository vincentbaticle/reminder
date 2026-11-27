-- Exemple : deux produits cochent les trois critères, chacun des autres en rate un
INSERT INTO products (id, name, category, price_cents, attributes) VALUES
    (1, 'T-shirt Ada rouge M',  'tshirt', 1990, '{"color": "red",  "size": "M"}'),
    (2, 'T-shirt Ada rouge L',  'tshirt', 1990, '{"color": "red",  "size": "L"}'),
    (3, 'T-shirt Grace bleu M', 'tshirt', 2490, '{"color": "blue", "size": "M"}'),
    (4, 'Mug rouge',            'mug',    990,  '{"color": "red",  "size": "M"}'),
    (5, 'T-shirt Grace rouge M col V', 'tshirt', 2490, '{"color": "red", "size": "M", "neck": "v"}');
