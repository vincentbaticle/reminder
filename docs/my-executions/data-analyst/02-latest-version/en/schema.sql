-- Example: one event per row, several rows per trade
CREATE TABLE trade_events (
    trade_id  text NOT NULL,
    version   integer NOT NULL,
    event_ts  timestamp NOT NULL,
    event     text NOT NULL CHECK (event IN ('NEWT', 'MODI', 'TERM')),
    notional  numeric(20, 2) NOT NULL,
    uti       text NOT NULL
);
