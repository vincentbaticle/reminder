-- Good: drop the old column, the only irreversible step, after a backup
SET lock_timeout = '3s';
ALTER TABLE users DROP COLUMN mail;
