-- Bien : l'index unique construit sans bloquer les écritures
CREATE UNIQUE INDEX CONCURRENTLY users_email_key ON users (email);

-- Bien : NOT NULL en deux temps, sans verrou long
ALTER TABLE users ADD CONSTRAINT users_email_not_null
    CHECK (email IS NOT NULL) NOT VALID;
ALTER TABLE users VALIDATE CONSTRAINT users_email_not_null;
ALTER TABLE users ALTER COLUMN email SET NOT NULL;
