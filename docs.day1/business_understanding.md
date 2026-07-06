# Business Understanding & Project Objective
### Investment Portfolio Performance and Risk-Adjusted Returns
**Level 1 Data Analytics Project — Day 1**

---

## 1. Business Context

A wealth management / investment advisory firm manages a diversified portfolio of
client investments across multiple asset classes (Equity, Bonds, Mutual Funds,
ETFs, Real Estate, Commodities, Fixed Deposits, Cryptocurrency), spread across
several global regions and managed through multiple fund houses.

Leadership currently lacks a single, reliable, data-driven view of:
- Which investment types are actually generating the best **returns**
- Which investments are generating the best returns **relative to the risk taken**
- Where **capital is concentrated** (region, sector, fund house, investor segment)
- Which individual holdings are **under-performing** and may need review

Decisions today are made from scattered spreadsheets with inconsistent formats,
missing values, and duplicate entries — making it hard to trust the numbers.

## 2. Project Objective

Build an end-to-end data analytics solution that:
1. Cleans and validates raw investment transaction data into a trustworthy,
   analysis-ready dataset.
2. Stores the data in a structured relational database (SQLite) with proper
   dimension/fact modeling.
3. Surfaces key business insights through SQL queries.
4. Delivers those insights through an **interactive dashboard** that portfolio
   managers can filter and explore themselves, without needing to write code.

## 3. Business Requirements Mapping

| # | Business Requirement | How the Project Addresses It |
|---|------------------------|-------------------------------|
| BR1 | Understand overall portfolio health (AUM, P/L, returns) | KPI cards on dashboard Portfolio Overview tab |
| BR2 | Compare performance across investment types | "Return by Type" tab + SQL query #2 |
| BR3 | Understand risk exposure across the portfolio | "Risk Distribution" tab + SQL query #4 |
| BR4 | Understand regional concentration & performance | "Region Analysis" tab + SQL query #3 |
| BR5 | Identify best and worst performing investments | "Top Investments" tab + SQL queries #5, #6 |
| BR6 | Measure risk-adjusted performance, not just raw return | Sharpe Ratio calculated & shown throughout |
| BR7 | Allow self-service filtering (by type/region/risk/segment/date) | Sidebar filters, dynamically update all charts |
| BR8 | Ensure the underlying data is clean, validated and trustworthy | Day 2 cleaning pipeline + validation checks |

## 4. Dataset Exploration Summary

- **Source**: Synthetically generated to represent a realistic investment
  book of records (1,200+ raw records before cleaning), modeled on real-world
  portfolio management data structures.
- **Granularity**: One row = one individual investment holding/transaction.
- **Time span**: Investment dates from 2019–2024, maturities extending to 2034.
- **Volume**: ~1,200 raw rows / 13 columns → 1,200 clean rows / 17 columns
  (after removing duplicates and adding derived analytical fields).
- **Data quality issues found during exploration** (intentionally present to
  simulate real-world messiness, and fixed in Day 2):
  - Inconsistent text casing/spacing in `InvestmentType` and `Region`
    (e.g. "equity", "EQUITY ", "Equity")
  - Missing values in `AnnualReturnPct`, `CurrentValue`, `RiskLevel`, `Sector`,
    `RiskStdDev`, `FundHouse`
  - ~2% exact duplicate rows
  - `InvestedAmount` stored as comma-formatted strings in some rows
  - A handful of negative `InvestedAmount` values (data-entry errors)
  - Statistical outliers in return and risk figures

## 5. Scope (Level 1 Only)

This Level 1 phase (Day 1–3) covers: business understanding, data cleaning,
database design, SQL analysis, and dashboard delivery. It does **not** include
(reserved for later levels): predictive modeling / forecasting, automated ETL
scheduling, cloud deployment, or user authentication.
