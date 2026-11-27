-- Exemple : une commande par situation, la 103 est celle que la requête à éviter perd
INSERT INTO orders VALUES
    (101, 1, 2500, 'paid',      '2026-11-27 09:00:00'),
    (102, 2, 4000, 'paid',      '2026-11-27 09:05:00'),
    (103, 3, 3000, 'paid',      '2026-11-27 09:10:00'),
    (104, 4, 1500, 'paid',      '2026-11-27 09:15:00'),
    (105, 5, 2000, 'pending',   '2026-11-27 09:20:00'),
    (106, 6, 1200, 'cancelled', '2026-11-27 09:25:00'),
    (107, 7, 5000, 'paid',      '2026-11-27 09:30:00');

-- Exemple : 101 normal, 102 payé deux fois, 103 sans paiement réussi, 104 avec un remboursement,
-- 107 payé en partie, et le paiement 9 qui pointe vers une commande 999 inexistante
INSERT INTO payments VALUES
    (1, 101, 2500, 'succeeded', '2026-11-27 09:01:00'),
    (2, 102, 4000, 'succeeded', '2026-11-27 09:06:00'),
    (3, 102, 4000, 'succeeded', '2026-11-27 09:06:02'),
    (4, 103, 3000, 'failed',    '2026-11-27 09:11:00'),
    (5, 104, 1500, 'succeeded', '2026-11-27 09:16:00'),
    (6, 104, 1500, 'refunded',  '2026-11-27 09:40:00'),
    (7, 106, 1200, 'failed',    '2026-11-27 09:26:00'),
    (8, 107, 4500, 'succeeded', '2026-11-27 09:31:00'),
    (9, 999, 1800, 'succeeded', '2026-11-27 09:45:00');
