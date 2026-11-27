-- Good: add the column, giving up after 3 s if a lock blocks
SET lock_timeout = '3s';
ALTER TABLE users ADD COLUMN email text;
