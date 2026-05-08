CREATE TABLE IF NOT EXISTS transactions (
    id UUID PRIMARY KEY,
    transaction_timestamp TIMESTAMP NOT NULL,
    sender VARCHAR(255) NOT NULL,
    receiver VARCHAR(255) NOT NULL,
    amount DECIMAL(15, 2) NOT NULL,
    currency VARCHAR(10) NOT NULL,
    status VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexing for performance
CREATE INDEX idx_transaction_timestamp ON transactions(transaction_timestamp);
CREATE INDEX idx_sender ON transactions(sender);
CREATE INDEX idx_receiver ON transactions(receiver);
