-- =====================================================================
-- schema.sql
-- Investment Portfolio Performance and Risk-Adjusted Returns
-- DAY 3 DELIVERABLE - Database Schema Design
--
-- Design notes:
--   The clean flat dataset is normalized into a small star-schema style
--   design suitable for a Level-1 analytics project:
--     - dim_investment_type   (lookup / dimension table)
--     - dim_region            (lookup / dimension table)
--     - dim_fund_house        (lookup / dimension table)
--     - fact_investments      (fact table, one row per investment record,
--                               foreign-keyed to the dimension tables)
--
--   This demonstrates table relationships (PK/FK) even in a compact
--   SQLite database, which is a common expectation at evaluation.
-- =====================================================================

DROP TABLE IF EXISTS fact_investments;
DROP TABLE IF EXISTS dim_investment_type;
DROP TABLE IF EXISTS dim_region;
DROP TABLE IF EXISTS dim_fund_house;

-- ---------------------------------------------------------------------
-- Dimension: Investment Type
-- ---------------------------------------------------------------------
CREATE TABLE dim_investment_type (
    investment_type_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    investment_type_name TEXT UNIQUE NOT NULL
);

-- ---------------------------------------------------------------------
-- Dimension: Region
-- ---------------------------------------------------------------------
CREATE TABLE dim_region (
    region_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    region_name  TEXT UNIQUE NOT NULL
);

-- ---------------------------------------------------------------------
-- Dimension: Fund House
-- ---------------------------------------------------------------------
CREATE TABLE dim_fund_house (
    fund_house_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_house_name  TEXT UNIQUE NOT NULL
);

-- ---------------------------------------------------------------------
-- Fact: Investments
-- ---------------------------------------------------------------------
CREATE TABLE fact_investments (
    investment_id         TEXT PRIMARY KEY,
    investor_segment      TEXT NOT NULL,
    investment_type_id    INTEGER NOT NULL,
    region_id             INTEGER NOT NULL,
    fund_house_id         INTEGER NOT NULL,
    sector                TEXT,
    risk_level            TEXT NOT NULL,
    invested_amount       REAL NOT NULL CHECK (invested_amount > 0),
    current_value         REAL NOT NULL,
    profit_loss           REAL,
    profit_loss_pct       REAL,
    annual_return_pct     REAL,
    risk_std_dev          REAL,
    sharpe_ratio          REAL,
    investment_date       TEXT,
    maturity_date         TEXT,
    holding_period_years  REAL,
    FOREIGN KEY (investment_type_id) REFERENCES dim_investment_type(investment_type_id),
    FOREIGN KEY (region_id)          REFERENCES dim_region(region_id),
    FOREIGN KEY (fund_house_id)      REFERENCES dim_fund_house(fund_house_id)
);

-- Helpful indexes for dashboard query performance
CREATE INDEX idx_fact_investment_type ON fact_investments(investment_type_id);
CREATE INDEX idx_fact_region ON fact_investments(region_id);
CREATE INDEX idx_fact_risk_level ON fact_investments(risk_level);
