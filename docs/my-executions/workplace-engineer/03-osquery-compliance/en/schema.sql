-- Example: the useful columns of the osquery tables mounts, disk_encryption, apps and os_version
CREATE TABLE mounts (device TEXT, device_alias TEXT, path TEXT, type TEXT);
CREATE TABLE disk_encryption (name TEXT, uuid TEXT, encrypted INTEGER, type TEXT, encryption_status TEXT);
CREATE TABLE apps (name TEXT, path TEXT, bundle_identifier TEXT, bundle_short_version TEXT);
CREATE TABLE os_version (
    name TEXT, version TEXT, major INTEGER, minor INTEGER, patch INTEGER, build TEXT, platform TEXT
);
