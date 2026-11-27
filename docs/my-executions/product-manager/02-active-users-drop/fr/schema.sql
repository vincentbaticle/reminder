-- Exemple : un événement de l'appli par ligne
CREATE TABLE events (
    user_id      text NOT NULL,
    event_name   text NOT NULL,
    event_time   timestamp NOT NULL,
    platform     text NOT NULL CHECK (platform IN ('android', 'ios', 'web')),
    app_version  text NOT NULL
);
