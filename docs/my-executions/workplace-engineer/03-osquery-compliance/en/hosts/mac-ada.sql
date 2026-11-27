-- Example: ada's Mac, up to date, with an unencrypted external backup disk
INSERT INTO mounts VALUES
    ('/dev/disk3s1', '/dev/disk3s1', '/', 'apfs'),
    ('/dev/disk5s1', '/dev/disk5s1', '/Volumes/Backup', 'apfs');
INSERT INTO disk_encryption VALUES
    ('/dev/disk3s1', 'A1F0C2D4-0001', 1, 'APFS Encryption', 'encrypted'),
    ('/dev/disk5s1', 'A1F0C2D4-0002', 0, '', 'undefined');
INSERT INTO apps VALUES
    ('Google Chrome.app', '/Applications/Google Chrome.app', 'com.google.Chrome', '131.0.6778.86'),
    ('Slack.app', '/Applications/Slack.app', 'com.tinyspeck.slackmacgap', '4.41.105');
INSERT INTO os_version VALUES ('macOS', '15.6.1', 15, 6, 1, '24G90', 'darwin');
