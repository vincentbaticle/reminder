-- Example: the source of truth, one row per trade
CREATE TABLE source_trades (
    trade_id          text PRIMARY KEY,
    trade_date        date NOT NULL,
    product_code      text NOT NULL,
    counterparty_lei  text,
    notional          numeric(20, 2) NOT NULL,
    currency          char(3) NOT NULL
);

-- Example: today's reports, ready to be sent
CREATE TABLE declarations_to_send (
    trade_id     text NOT NULL,
    action_type  text NOT NULL CHECK (action_type IN ('NEWT', 'MODI', 'CORR', 'TERM')),
    notional     numeric(20, 2),
    currency     char(3)
);
