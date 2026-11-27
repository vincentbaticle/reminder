-- À éviter : comparaison de chaînes, '99.0' est « plus grand » que '131.0'
SELECT name, bundle_short_version
FROM apps
WHERE bundle_identifier = 'com.google.Chrome'
  AND bundle_short_version < '131.0';
