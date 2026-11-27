-- Exemple : Mac de grace, jamais mis à jour, disque interne non chiffré, clé USB chiffrée branchée
INSERT INTO mounts VALUES
    ('/dev/disk3s1', '/dev/disk3s1', '/', 'apfs'),
    ('/dev/disk4s2', '/dev/disk4s2', '/Volumes/Cle', 'apfs');
INSERT INTO disk_encryption VALUES
    ('/dev/disk3s1', 'B2E1D3C5-0001', 0, '', 'undefined'),
    ('/dev/disk4s2', 'B2E1D3C5-0002', 1, 'APFS Encryption', 'encrypted');
INSERT INTO apps VALUES
    ('Google Chrome.app', '/Applications/Google Chrome.app', 'com.google.Chrome', '99.0.4844.51');
INSERT INTO os_version VALUES ('macOS', '14.7.1', 14, 7, 1, '23H222', 'darwin');
