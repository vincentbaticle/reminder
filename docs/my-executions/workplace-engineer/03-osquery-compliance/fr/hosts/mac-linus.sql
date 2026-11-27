-- Exemple : Mac de linus, chiffré, macOS et Chrome en retard d'une mise à jour
INSERT INTO mounts VALUES ('/dev/disk3s1', '/dev/disk3s1', '/', 'apfs');
INSERT INTO disk_encryption VALUES ('/dev/disk3s1', 'C3F2E4D6-0001', 1, 'APFS Encryption', 'encrypted');
INSERT INTO apps VALUES
    ('Google Chrome.app', '/Applications/Google Chrome.app', 'com.google.Chrome', '130.0.6723.117');
INSERT INTO os_version VALUES ('macOS', '15.2', 15, 2, 0, '24C101', 'darwin');
