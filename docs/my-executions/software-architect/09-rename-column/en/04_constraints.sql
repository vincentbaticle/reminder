-- Good: the unique index built without blocking writes
CREATE UNIQUE INDEX CONCURRENTLY users_email_key ON users (email);

-- Good: NOT NULL in two steps, without a long lock
ALTER TABLE users ADD CONSTRAINT users_email_not_null
    CHECK (email IS NOT NULL) NOT VALID;
ALTER TABLE users VALIDATE CONSTRAINT users_email_not_null;
ALTER TABLE users ALTER COLUMN email SET NOT NULL;
