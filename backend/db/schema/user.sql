CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(255) NOT NULL,
    last_name VARCHAR(255),
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    credits FLOAT ,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE user_portfolio (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    stock_symbol VARCHAR(10) NOT NULL,
    quantity FLOAT NOT NULL,
    average_buy_price FLOAT NOT NULL,
    total_invested FLOAT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, stock_symbol)
);

CREATE TABLE trade_history (
    id SERIAL PRIMARY KEY,
    buyer_id INTEGER NOT NULL REFERENCES users(id),
    seller_id INTEGER NOT NULL REFERENCES users(id),
    symbol VARCHAR(10) NOT NULL,
    price FLOAT NOT NULL,
    quantity FLOAT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for faster queries
CREATE INDEX idx_user_portfolio_user_id ON user_portfolio(user_id);
CREATE INDEX idx_trade_buyer_id ON trade_history(buyer_id);
CREATE INDEX idx_trade_seller_id ON trade_history(seller_id);
CREATE INDEX idx_trade_symbol ON trade_history(symbol);

-- Bot users for market simulation
INSERT INTO users (id, first_name, last_name, email, password_hash, credits) VALUES
(1001, 'Market', 'Maker_1', 'bot_mm_1@market-sim.local', 'bot_account_mm_1', 1000000.0),
(1002, 'Market', 'Maker_2', 'bot_mm_2@market-sim.local', 'bot_account_mm_2', 1000000.0),
(1003, 'Retail', 'Bot_1', 'bot_retail_1@market-sim.local', 'bot_account_retail_1', 500000.0),
(1004, 'Retail', 'Bot_2', 'bot_retail_2@market-sim.local', 'bot_account_retail_2', 500000.0),
(1005, 'Momentum', 'Bot_1', 'bot_momentum_1@market-sim.local', 'bot_account_momentum_1', 750000.0)
ON CONFLICT DO NOTHING;