-- Bien : ajouter la colonne, en abandonnant après 3 s si un verrou bloque
SET lock_timeout = '3s';
ALTER TABLE users ADD COLUMN email text;
