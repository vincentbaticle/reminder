-- Exemple : une transaction source par cas de recette
INSERT INTO source_trades VALUES
    ('T-3001', DATE '2026-06-02', 'IRS-K',   '969500ADA0000000AA12', 25000000.00, 'EUR'),
    ('T-3002', DATE '2026-06-02', 'SWP-STD', '969500GRACE00000BB34', 10000000.00, 'EUR'),
    ('T-3003', DATE '2026-06-02', 'SWP-STD', '969500ADA0000000AA12',  1000000.00, 'EUR'),
    ('T-3004', DATE '2026-06-02', 'SWP-STD', '969500ALAN000000CC56',  1000000.00, 'EUR'),
    ('T-3005', DATE '2026-06-02', 'FXF-STD', '969500GRACE00000BB34',        0.00, 'USD'),
    ('T-3006', DATE '2026-06-02', 'FXF-STD', '969500ADA0000000AA12',        0.00, 'USD'),
    ('T-3007', DATE '2026-06-02', 'IRS-K',   '969500ALAN000000CC56',  5000000.00, 'EUR'),
    ('T-3008', DATE '2026-06-02', 'SWP-STD', '969500ADA0000000AA12',  2000000.00, 'EUR');

-- Exemple : les déclarations à envoyer ; T-3007 est une fin de contrat (hors population),
-- T-3009 n'a pas de transaction source (l'affaire du contrôle de complétude)
INSERT INTO declarations_to_send VALUES
    ('T-3001', 'NEWT',    25000.00, 'EUR'),
    ('T-3002', 'MODI', 10000000.00, 'USD'),
    ('T-3003', 'CORR',  1000000.01, 'EUR'),
    ('T-3004', 'NEWT',  1000000.02, 'EUR'),
    ('T-3005', 'NEWT',      500.00, 'USD'),
    ('T-3006', 'NEWT',        0.00, 'USD'),
    ('T-3007', 'TERM',     5000.00, 'EUR'),
    ('T-3008', 'NEWT',  2000000.00, 'EUR'),
    ('T-3009', 'NEWT',  3000000.00, 'EUR');
