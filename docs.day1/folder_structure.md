# Folder Structure
### Investment Portfolio Performance and Risk-Adjusted Returns — Level 1

```
InvestmentPortfolioAnalytics/
│
├── data/
│   ├── raw/
│   │   └── investment_portfolio_raw.csv          # Day 1: raw synthetic dataset (messy, realistic)
│   └── processed/
│       └── investment_portfolio_clean.csv        # Day 2: cleaned, validated, analysis-ready dataset
│
├── database/
│   ├── schema.sql                                # Day 3: table definitions, PK/FK relationships
│   ├── create_db.py                               # Day 3: builds portfolio.db and loads clean data
│   ├── insights_queries.sql                       # Day 3: 10 business-insight SQL queries
│   └── portfolio.db                               # Day 3: generated SQLite database (after running create_db.py)
│
├── src/
│   ├── generate_data.py                           # Day 1: synthetic dataset generator
│   ├── data_cleaning.py                           # Day 2: full cleaning pipeline
│   ├── generate_sample_outputs.py                 # Day 3: static sample chart generator
│   └── queries.py                                 # Day 3: SQL query runner + dashboard data loader
│
├── dashboard/
│   └── app.py                                     # Day 3: interactive Streamlit + Plotly dashboard
│
├── docs/
│   ├── business_understanding.md                  # Day 1
│   ├── data_dictionary.md                         # Day 1
│   ├── kpi_definitions.md                         # Day 1
│   └── folder_structure.md                        # Day 1 (this file)
│
├── outputs/
│   ├── data_quality_report.txt                    # Day 2: cleaning pipeline log/report
│   ├── business_insights.txt                      # Day 3: SQL query results
│   └── sample_charts/                             # Day 3: static PNG chart exports
│       ├── 01_investment_type_vs_return.png
│       ├── 02_risk_distribution.png
│       ├── 03_region_analysis.png
│       ├── 04_top_investments.png
│       ├── 05_portfolio_overview.png
│       └── 06_risk_vs_return_scatter.png
│
├── requirements.txt
└── README.md
```

## Design Rationale

- **`data/raw` vs `data/processed`** — keeps the original untouched source
  data separate from the cleaned output, so the cleaning steps are always
  reproducible and auditable.
- **`database/`** — isolates all SQL/DB artifacts (schema, load script,
  queries, the `.db` file itself) as their own concern.
- **`src/`** — holds the reusable Python pipeline scripts, run once in
  sequence to go from nothing to a fully working project.
- **`dashboard/`** — the single Streamlit entry-point, kept separate from
  the pipeline scripts since it's launched differently (`streamlit run`).
- **`outputs/`** — everything an evaluator can look at *without running
  code*: logs, insights, and chart images.
