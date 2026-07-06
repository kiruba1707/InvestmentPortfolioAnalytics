"""
queries.py
----------
DAY 3 DELIVERABLE - Business Insight Generation

Executes the SQL business-insight queries (database/insights_queries.sql)
against the SQLite database and prints/saves formatted results.
Also used by the dashboard (dashboard/app.py) to fetch data.

Run standalone to generate outputs/business_insights.txt:
    python src/queries.py
"""

import sqlite3
import pandas as pd
import os

DB_PATH = "database/portfolio.db"
QUERIES_PATH = "database/insights_queries_day3.sql"
OUTPUT_PATH = "outputs/business_insights.txt"


def get_connection():
    return sqlite3.connect(DB_PATH)


def split_queries(sql_text):
    """Split the .sql file into individual (comment_title, query) tuples."""
    blocks = []
    current_comment = []
    current_query = []
    for line in sql_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("-- ") and not stripped.startswith("-- =") :
            if current_query:
                blocks.append(("\n".join(current_comment), "\n".join(current_query)))
                current_comment, current_query = [], []
            current_comment.append(stripped.lstrip("- ").strip())
        elif stripped.startswith("--"):
            continue
        elif stripped:
            current_query.append(line)
    if current_query:
        blocks.append(("\n".join(current_comment), "\n".join(current_query)))
    return blocks


def run_all_queries(save_to_file=True):
    with open(QUERIES_PATH, "r") as f:
        sql_text = f.read()

    blocks = split_queries(sql_text)
    conn = get_connection()

    output_lines = []
    output_lines.append("=" * 80)
    output_lines.append("BUSINESS INSIGHTS - Investment Portfolio Performance & Risk-Adjusted Returns")
    output_lines.append("=" * 80)

    for title, query in blocks:
        query = query.strip().rstrip(";")
        if not query or "SELECT" not in query.upper():
            continue
        try:
            df = pd.read_sql_query(query, conn)
        except Exception as e:
            output_lines.append(f"\n[ERROR running query: {title}]\n{e}")
            continue
        output_lines.append(f"\n--- {title} ---")
        output_lines.append(df.to_string(index=False))

    conn.close()
    text = "\n".join(output_lines)
    print(text)

    if save_to_file:
        os.makedirs("outputs", exist_ok=True)
        with open(OUTPUT_PATH, "w") as f:
            f.write(text)
        print(f"\n\n[Saved full insights report to {OUTPUT_PATH}]")


# ---------------------------------------------------------------------
# Reusable query functions for the Streamlit dashboard
# ---------------------------------------------------------------------

def load_fact_table():
    """Load the full joined fact table (used as the dashboard's main dataframe)."""
    conn = get_connection()
    query = """
        SELECT
            f.investment_id, f.investor_segment,
            t.investment_type_name AS investment_type,
            r.region_name AS region,
            fh.fund_house_name AS fund_house,
            f.sector, f.risk_level, f.invested_amount, f.current_value,
            f.profit_loss, f.profit_loss_pct, f.annual_return_pct,
            f.risk_std_dev, f.sharpe_ratio, f.investment_date,
            f.maturity_date, f.holding_period_years
        FROM fact_investments f
        JOIN dim_investment_type t ON f.investment_type_id = t.investment_type_id
        JOIN dim_region r ON f.region_id = r.region_id
        JOIN dim_fund_house fh ON f.fund_house_id = fh.fund_house_id
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    df["investment_date"] = pd.to_datetime(df["investment_date"])
    df["maturity_date"] = pd.to_datetime(df["maturity_date"])
    return df


if __name__ == "__main__":
    run_all_queries()
