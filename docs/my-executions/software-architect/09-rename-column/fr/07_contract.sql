-- Bien : retirer l'ancienne colonne, seule étape irréversible, après une sauvegarde
SET lock_timeout = '3s';
ALTER TABLE users DROP COLUMN mail;
