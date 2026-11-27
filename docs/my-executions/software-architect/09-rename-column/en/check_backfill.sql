-- Good: count the rows that still differ, the result must be 0
SELECT count(*) FROM users WHERE email IS DISTINCT FROM mail;
