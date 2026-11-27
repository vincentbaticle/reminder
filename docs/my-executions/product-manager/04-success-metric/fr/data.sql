-- Exemple : les listes créées autour du lancement du 2 novembre 2026, avec des doublons et des essais
INSERT INTO shopping_lists VALUES
    ('margaret', 'r-07', TIMESTAMP '2026-10-28 18:00:00'),
    ('ada',      'r-01', TIMESTAMP '2026-11-03 10:00:00'),
    ('ada',      'r-01', TIMESTAMP '2026-11-03 10:05:00'),
    ('grace',    'r-02', TIMESTAMP '2026-11-04 12:00:00'),
    ('alan',     'r-03', TIMESTAMP '2026-11-06 17:30:00'),
    ('linus',    'r-05', TIMESTAMP '2026-11-10 09:00:00'),
    ('linus',    'r-06', TIMESTAMP '2026-11-10 09:01:00'),
    ('ken',      'r-09', TIMESTAMP '2026-11-08 11:00:00'),
    ('ken',      'r-09', TIMESTAMP '2026-11-09 11:00:00'),
    ('ken',      'r-09', TIMESTAMP '2026-11-09 11:02:00'),
    ('barbara',  'r-08', TIMESTAMP '2026-11-20 19:00:00'),
    ('edsger',   'r-10', TIMESTAMP '2026-12-01 08:00:00');

-- Exemple : ce qui a été cuisiné ; grace cuisine 11 jours après, alan une autre recette, barbara avant sa liste
INSERT INTO recipe_cooked VALUES
    ('margaret', 'r-07', TIMESTAMP '2026-10-29 20:00:00'),
    ('ada',      'r-01', TIMESTAMP '2026-11-05 20:00:00'),
    ('grace',    'r-02', TIMESTAMP '2026-11-15 20:00:00'),
    ('alan',     'r-04', TIMESTAMP '2026-11-07 20:00:00'),
    ('linus',    'r-06', TIMESTAMP '2026-11-16 20:00:00'),
    ('ken',      'r-09', TIMESTAMP '2026-11-14 20:00:00'),
    ('barbara',  'r-08', TIMESTAMP '2026-11-19 20:00:00');
