-- Exemple : la source de vérité, une ligne par transaction
CREATE TABLE source_trades (
    trade_id          text PRIMARY KEY,
    trade_date        date NOT NULL,
    product_code      text NOT NULL,
    counterparty_lei  text,
    notional          numeric(20, 2) NOT NULL,
    currency          char(3) NOT NULL
);

-- Exemple : ce qui a été envoyé, une ligne par déclaration
CREATE TABLE reported_trades (
    trade_id          text,
    uti               text NOT NULL,
    trade_date        date NOT NULL,
    counterparty_lei  text,
    notional          numeric(20, 2),
    ack_status        text NOT NULL CHECK (ack_status IN ('ACK', 'NACK')),
    received_at       timestamptz NOT NULL
);
