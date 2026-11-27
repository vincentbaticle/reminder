-- Exemple : la table d'origine, avec la colonne mal nommée
CREATE TABLE users (
    id   BIGINT PRIMARY KEY,
    mail TEXT   NOT NULL
);
-- Exemple : douze comptes, avec des trous dans les id comme après des suppressions
INSERT INTO users (id, mail) VALUES
    (1, 'ada@example.com'), (2, 'grace@example.com'), (3, 'linus@example.com'),
    (5, 'margaret@example.com'), (6, 'alan@example.com'), (7, 'barbara@example.com'),
    (9, 'ken@example.com'), (10, 'dennis@example.com'), (11, 'frances@example.com'),
    (12, 'edsger@example.com'), (14, 'radia@example.com'), (17, 'katherine@example.com');
