-- =====================================================================
-- International Debt Analysis System — Database Schema
-- =====================================================================
-- Normalized (3NF) star-style design: two dimension tables (countries,
-- indicators) and one fact table (debt_records) tied together with
-- primary/foreign keys, instead of one flat wide table. This lets us:
--   - avoid repeating full country/indicator text on every row
--   - enforce referential integrity (a debt record can't reference a
--     country or indicator that doesn't exist)
--   - join cheaply on integer keys instead of string matching
--
-- Safe to re-run: tables are dropped and recreated in FK-safe order.
-- =====================================================================

CREATE DATABASE IF NOT EXISTS international_debt_db
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE international_debt_db;

-- Drop in reverse dependency order (fact table first, then dimensions)
DROP TABLE IF EXISTS debt_records;
DROP TABLE IF EXISTS countries;
DROP TABLE IF EXISTS indicators;

-- ---------------------------------------------------------------------
-- Dimension: countries
-- entity_type distinguishes real sovereign countries from the regional /
-- income-group roll-ups the World Bank export mixes into the same column
-- (e.g. "South Asia", "IDA only") — see scripts/clean_data.py.
-- ---------------------------------------------------------------------
CREATE TABLE countries (
    country_id     INT AUTO_INCREMENT PRIMARY KEY,
    country_code   VARCHAR(10)  NOT NULL,
    country_name   VARCHAR(150) NOT NULL,
    entity_type    ENUM('Country', 'Aggregate') NOT NULL DEFAULT 'Country',
    CONSTRAINT uq_countries_code UNIQUE (country_code)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Dimension: indicators
-- ---------------------------------------------------------------------
CREATE TABLE indicators (
    indicator_id    INT AUTO_INCREMENT PRIMARY KEY,
    indicator_code  VARCHAR(30)  NOT NULL,
    indicator_name  VARCHAR(255) NOT NULL,
    CONSTRAINT uq_indicators_code UNIQUE (indicator_code)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Fact: debt_records
-- One row = the debt value for one (country, indicator) pair.
-- ---------------------------------------------------------------------
CREATE TABLE debt_records (
    debt_id       INT AUTO_INCREMENT PRIMARY KEY,
    country_id    INT NOT NULL,
    indicator_id  INT NOT NULL,
    debt          DECIMAL(24, 2) NOT NULL,
    CONSTRAINT fk_debt_country
        FOREIGN KEY (country_id) REFERENCES countries(country_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_debt_indicator
        FOREIGN KEY (indicator_id) REFERENCES indicators(indicator_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT uq_country_indicator UNIQUE (country_id, indicator_id),
    CONSTRAINT chk_debt_non_negative CHECK (debt >= 0)
) ENGINE=InnoDB;

CREATE INDEX idx_debt_country ON debt_records(country_id);
CREATE INDEX idx_debt_indicator ON debt_records(indicator_id);
CREATE INDEX idx_debt_value ON debt_records(debt);
