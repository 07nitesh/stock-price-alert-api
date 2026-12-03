SQL
CREATE DATABASE IF NOT EXISTS stock_alerts;
USE stock_alerts;

CREATE TABLE IF NOT EXISTS quotes (
    symbol          VARCHAR(15)   PRIMARY KEY,
    price           DECIMAL(14,4) NOT NULL,
    change_percent  VARCHAR(20),
    volume          BIGINT,
    trading_day     DATE,
    fetched_at      DATETIME      NOT NULL,
    INDEX idx_quotes_fetched (fetched_at)
);

CREATE TABLE IF NOT EXISTS watchlist (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    symbol      VARCHAR(15)   NOT NULL UNIQUE,
    upper_limit DECIMAL(14,4),
    lower_limit DECIMAL(14,4),
    created_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS alerts (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    symbol        VARCHAR(15)   NOT NULL,
    direction     ENUM('above','below') NOT NULL,
    threshold     DECIMAL(14,4) NOT NULL,
    price         DECIMAL(14,4) NOT NULL,
    triggered_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_alerts_symbol (symbol, triggered_at)
);
