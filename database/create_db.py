"""
create_db.py
------------
DAY 3 DELIVERABLE - Database Creation & Loading

Creates the SQLite database 'portfolio.db', applies schema.sql, and
loads the clean CSV dataset into a normalized star-schema:

    dim_investment_type, dim_region, dim_fund_house  -> fact_investments

SQLite is used because it requires zero server setup, making the
project immediately runnable and demoable on any machine (ideal for a
Level-1 college evaluation). The schema design itself is standard
relational modeling and would map directly onto MySQL/PostgreSQL if
required.

Run:
    python database/create_db.py
Input:
    data/processed/investment_portfolio_clean.csv
    database/schema.sql
Output:
    database/portfolio.db
"""

import sqlite3
import pandas as pd
import os

DB_PATH = "database/portfolio.db"
SCHEMA_PATH = "database/schema.sql"
CLEAN_CSV = "data/processed/investment_portfolio_clean.csv"


def create_database():
    # Fresh DB each run for a reproducible demo
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    with open(SCHEMA_PATH, "r") as f:
        schema_sql = f.read()
    cur.executescript(schema_sql)
    conn.commit()
    print(f"[OK] Schema applied from {SCHEMA_PATH}")

    df = pd.read_csv(CLEAN_CSV)
    print(f"[OK] Loaded clean CSV: {df.shape[0]} rows")

    # ---- Populate dimension tables ----
    investment_types = sorted(df["InvestmentType"].dropna().unique())
    regions = sorted(df["Region"].dropna().unique())
    fund_houses = sorted(df["FundHouse"].dropna().unique())

    cur.executemany(
        "INSERT INTO dim_investment_type (investment_type_name) VALUES (?)",
        [(t,) for t in investment_types]
    )
    cur.executemany(
        "INSERT INTO dim_region (region_name) VALUES (?)",
        [(r,) for r in regions]
    )
    cur.executemany(
        "INSERT INTO dim_fund_house (fund_house_name) VALUES (?)",
        [(fh,) for fh in fund_houses]
    )
    conn.commit()
    print(f"[OK] Loaded {len(investment_types)} investment types, "
          f"{len(regions)} regions, {len(fund_houses)} fund houses into dimension tables")

    # Build lookup maps: name -> id
    type_map = dict(cur.execute("SELECT investment_type_name, investment_type_id FROM dim_investment_type").fetchall())
    region_map = dict(cur.execute("SELECT region_name, region_id FROM dim_region").fetchall())
    fund_map = dict(cur.execute("SELECT fund_house_name, fund_house_id FROM dim_fund_house").fetchall())

    # ---- Populate fact table ----
    records = []
    for _, row in df.iterrows():
        records.append((
            row["InvestmentID"],
            row["InvestorSegment"],
            type_map[row["InvestmentType"]],
            region_map[row["Region"]],
            fund_map[row["FundHouse"]],
            row["Sector"],
            row["RiskLevel"],
            float(row["InvestedAmount"]),
            float(row["CurrentValue"]),
            float(row["ProfitLoss"]),
            float(row["ProfitLossPct"]),
            float(row["AnnualReturnPct"]),
            float(row["RiskStdDev"]),
            float(row["SharpeRatio"]),
            row["InvestmentDate"],
            row["MaturityDate"],
            float(row["HoldingPeriodYears"]),
        ))

    cur.executemany("""
        INSERT INTO fact_investments (
            investment_id, investor_segment, investment_type_id, region_id,
            fund_house_id, sector, risk_level, invested_amount, current_value,
            profit_loss, profit_loss_pct, annual_return_pct, risk_std_dev,
            sharpe_ratio, investment_date, maturity_date, holding_period_years
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, records)
    conn.commit()
    print(f"[OK] Loaded {len(records)} rows into fact_investments")

    # Quick sanity check
    total = cur.execute("SELECT COUNT(*) FROM fact_investments").fetchone()[0]
    print(f"[OK] Verification - fact_investments row count: {total}")

    conn.close()
    print(f"\nDatabase created successfully at: {DB_PATH}")


if __name__ == "__main__":
    create_database()
