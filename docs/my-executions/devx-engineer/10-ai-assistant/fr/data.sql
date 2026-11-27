-- Exemple : trois MR par cohorte et par mois : les MR des pilotes grossissent après janvier, celles du groupe de comparaison non
INSERT INTO merge_requests (team, opened_at, merged_at, lines_added, lines_deleted) VALUES
    ('team-core', TIMESTAMP '2026-10-05 09:00:00', TIMESTAMP '2026-10-05 09:00:00' + INTERVAL '20 hours', 90, 10),
    ('team-web', TIMESTAMP '2026-10-12 09:00:00', TIMESTAMP '2026-10-12 09:00:00' + INTERVAL '24 hours', 110, 10),
    ('team-data', TIMESTAMP '2026-10-19 09:00:00', TIMESTAMP '2026-10-19 09:00:00' + INTERVAL '30 hours', 130, 10),
    ('team-mobile', TIMESTAMP '2026-10-05 09:00:00', TIMESTAMP '2026-10-05 09:00:00' + INTERVAL '22 hours', 80, 10),
    ('team-search', TIMESTAMP '2026-10-12 09:00:00', TIMESTAMP '2026-10-12 09:00:00' + INTERVAL '26 hours', 100, 10),
    ('team-mobile', TIMESTAMP '2026-10-19 09:00:00', TIMESTAMP '2026-10-19 09:00:00' + INTERVAL '28 hours', 120, 10),
    ('team-core', TIMESTAMP '2027-01-05 09:00:00', TIMESTAMP '2027-01-05 09:00:00' + INTERVAL '16 hours', 190, 10),
    ('team-web', TIMESTAMP '2027-01-12 09:00:00', TIMESTAMP '2027-01-12 09:00:00' + INTERVAL '18 hours', 250, 10),
    ('team-data', TIMESTAMP '2027-01-19 09:00:00', TIMESTAMP '2027-01-19 09:00:00' + INTERVAL '40 hours', 290, 10),
    ('team-mobile', TIMESTAMP '2027-01-05 09:00:00', TIMESTAMP '2027-01-05 09:00:00' + INTERVAL '20 hours', 85, 10),
    ('team-search', TIMESTAMP '2027-01-12 09:00:00', TIMESTAMP '2027-01-12 09:00:00' + INTERVAL '25 hours', 105, 10),
    ('team-mobile', TIMESTAMP '2027-01-19 09:00:00', TIMESTAMP '2027-01-19 09:00:00' + INTERVAL '30 hours', 115, 10),
    ('team-core', TIMESTAMP '2027-02-05 09:00:00', TIMESTAMP '2027-02-05 09:00:00' + INTERVAL '15 hours', 210, 10),
    ('team-web', TIMESTAMP '2027-02-12 09:00:00', TIMESTAMP '2027-02-12 09:00:00' + INTERVAL '19 hours', 270, 10),
    ('team-data', TIMESTAMP '2027-02-19 09:00:00', TIMESTAMP '2027-02-19 09:00:00' + INTERVAL '22 hours', 310, 10),
    ('team-mobile', TIMESTAMP '2027-02-05 09:00:00', TIMESTAMP '2027-02-05 09:00:00' + INTERVAL '21 hours', 90, 10),
    ('team-search', TIMESTAMP '2027-02-12 09:00:00', TIMESTAMP '2027-02-12 09:00:00' + INTERVAL '24 hours', 102, 10),
    ('team-mobile', TIMESTAMP '2027-02-19 09:00:00', TIMESTAMP '2027-02-19 09:00:00' + INTERVAL '27 hours', 130, 10);

-- Exemple : une énorme MR de septembre, avant la mesure de départ, qui ne doit pas compter
INSERT INTO merge_requests (team, opened_at, merged_at, lines_added, lines_deleted) VALUES
    ('team-legacy', TIMESTAMP '2026-09-20 09:00:00', TIMESTAMP '2026-09-25 09:00:00', 4990, 10);
