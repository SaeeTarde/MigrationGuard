DELETE FROM users;
UPDATE users SET active = 0;
DROP TABLE orders;
TRUNCATE TABLE logs;