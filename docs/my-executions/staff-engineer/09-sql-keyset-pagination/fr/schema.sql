-- Exemple : la table des commandes, avec la clé primaire et un index sur customer_id seul
CREATE TABLE orders (
    id BIGINT PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    created_at DATETIME NOT NULL,
    status VARCHAR(20) NOT NULL,
    INDEX idx_orders_customer (customer_id)
);
