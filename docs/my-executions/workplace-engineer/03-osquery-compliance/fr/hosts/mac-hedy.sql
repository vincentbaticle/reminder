-- Exemple : Mac de hedy, chiffré, macOS 26, sans Chrome installé
INSERT INTO mounts VALUES ('/dev/disk3s1', '/dev/disk3s1', '/', 'apfs');
INSERT INTO disk_encryption VALUES ('/dev/disk3s1', 'D4A3F5E7-0001', 1, 'APFS Encryption', 'encrypted');
INSERT INTO apps VALUES ('Safari.app', '/Applications/Safari.app', 'com.apple.Safari', '26.1');
INSERT INTO os_version VALUES ('macOS', '26.1', 26, 1, 0, '25B78', 'darwin');
