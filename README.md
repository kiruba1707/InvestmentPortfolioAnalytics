# 📊 Investment Portfolio Performance and Risk-Adjusted Returns

**Level 1 Data Analytics Project (Day 1 – Day 3)**
A complete, runnable analytics project: synthetic dataset → cleaning pipeline →
SQL database → interactive Streamlit + Plotly dashboard.

---

## Project Summary

This project analyzes a simulated investment portfolio (1,200 holdings across
8 asset classes, 7 regions, 10 fund houses) to answer:
- How is the portfolio performing overall (AUM, P/L, returns)?
- Which investment types deliver the best **risk-adjusted** returns (Sharpe Ratio)?
- How is risk distributed across the portfolio?
- Which regions/sectors concentrate the most capital, and how do they perform?
- Which individual investments are the best and worst performers?

All of the above is explorable live through an interactive dashboard with
filters — not a static report.

---

## 🗂️ Folder Structure

See [`docs/folder_structure.md`](docs/folder_structure.md) for the full annotated tree.

```
InvestmentPortfolioAnalytics/
├── data/{raw, processed}
├── database/  (schema.sql, create_db.py, insights_queries.sql, portfolio.db)
├── src/       (generate_data.py, data_cleaning.py, queries.py, generate_sample_outputs.py)
├── dashboard/ (app.py)
├── docs/      (business_understanding.md, data_dictionary.md, kpi_definitions.md)
├── outputs/   (data_quality_report.txt, business_insights.txt, sample_charts/)
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup & Execution Steps

### 1. Install dependencies
```bash
cd InvestmentPortfolioAnalytics
pip install -r requirements.txt
```

### 2. Run the full pipeline (in order)

```bash
# Day 1 - Generate the raw synthetic dataset
python src/generate_data.py

# Day 2 - Clean the data (handles missing values, duplicates, outliers, standardization)
python src/data_cleaning.py

# Day 3 - Build the SQL database (schema + load)
python database/create_db.py

# Day 3 - Generate business insights from SQL (optional, prints + saves to outputs/)
python src/queries.py

# Optional - Generate static sample chart images (for offline viewing / reports)
python src/generate_sample_outputs.py
```

### 3. Launch the interactive dashboard
```bash
streamlit run dashboard/app.py
```
This opens automatically in your browser at `http://localhost:8501`.

> ⚠️ **Run these steps in order.** The dashboard reads from `database/portfolio.db`,
> which is created by `database/create_db.py`, which in turn requires the clean
> CSV produced by `src/data_cleaning.py`.

---

## 🖥️ Dashboard Features

| Feature | Description |
|---|---|
| **Sidebar Filters** | Investment Type, Region, Risk Level, Investor Segment, Fund House, Investment Date range — all multi-select, all update charts instantly |
| **KPI Cards** | Total Invested (AUM), Current Value, Total P/L, Avg. Return %, Avg. Sharpe Ratio, # Investments |
| **Portfolio Overview tab** | Composition pie chart, investor segment split, cumulative growth over time, sector allocation |
| **Return by Type tab** | Avg. return by investment type, risk-vs-return bubble chart, Sharpe Ratio ranking, return distribution box plot |
| **Risk Distribution tab** | Risk level pie & bar charts, risk-vs-return scatter, Sharpe Ratio violin plot |
| **Region Analysis tab** | Capital by region, avg. return by region, region × type heatmap, region-wise P/L |
| **Top Investments tab** | Sortable/rankable top-N chart (by return, Sharpe, P/L, or amount), detailed data tables, CSV download |

Built with **Streamlit** (UI/interactivity) + **Plotly** (dynamic, hoverable charts).

---

## 🗄️ Database Design

SQLite star-schema with 3 dimension tables (`dim_investment_type`, `dim_region`,
`dim_fund_house`) and one fact table (`fact_investments`), connected by foreign
keys. See [`database/schema.sql`](database/schema.sql) and
[`docs/data_dictionary.md`](docs/data_dictionary.md) for full details.

10 pre-written business-insight SQL queries are in
[`database/insights_queries.sql`](database/insights_queries.sql) — covering AUM
summary, return & Sharpe Ratio by type, region performance, risk distribution,
top/bottom performers, fund house leaderboard, investor segment analysis,
sector concentration, and a "red flag" high-risk/low-return query.

---

## 📈 Sample Outputs

Static chart exports are available in `outputs/sample_charts/` for quick
viewing without launching the dashboard:
`01_investment_type_vs_return.png`, `02_risk_distribution.png`,
`03_region_analysis.png`, `04_top_investments.png`,
`05_portfolio_overview.png`, `06_risk_vs_return_scatter.png`.

The full data-cleaning log is in `outputs/data_quality_report.txt`, and all
SQL query results are in `outputs/business_insights.txt`.

---

## 📚 Documentation

- [`docs/business_understanding.md`](docs/business_understanding.md) — objective, business requirements mapping, dataset exploration
- [`docs/data_dictionary.md`](docs/data_dictionary.md) — every column, raw & clean & database
- [`docs/kpi_definitions.md`](docs/kpi_definitions.md) — KPI formulas & business meaning
- [`docs/folder_structure.md`](docs/folder_structure.md) — annotated project layout

---

## 🛠️ Tech Stack

Python · Pandas · NumPy · SQLite · Streamlit · Plotly · Matplotlib/Seaborn (sample charts)

---

## 📌 Project Scope

This is a **Level 1** deliverable covering Day 1 (business understanding &
data exploration) → Day 2 (data cleaning pipeline) → Day 3 (SQL database +
dashboard). Predictive modeling, automated scheduling, and cloud deployment
are out of scope for this level.
