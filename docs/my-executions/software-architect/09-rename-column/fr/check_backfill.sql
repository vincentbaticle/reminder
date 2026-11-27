-- Bien : compter les lignes encore différentes, le résultat doit être 0
SELECT count(*) FROM users WHERE email IS DISTINCT FROM mail;
