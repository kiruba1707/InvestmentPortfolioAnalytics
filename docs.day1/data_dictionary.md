# Data Dictionary
### Investment Portfolio Performance and Risk-Adjusted Returns — Level 1

## Raw Dataset — `data/raw/investment_portfolio_raw.csv`

| Column | Data Type | Description | Notes / Known Issues |
|---|---|---|---|
| InvestmentID | Text | Unique identifier for each investment record | Some rows have extra whitespace |
| InvestorSegment | Text | Category of investor: Retail / HNI / Institutional | Clean |
| InvestmentType | Text | Asset class of the investment | Inconsistent casing/spacing (dirty) |
| Region | Text | Geographic region of the investment | Inconsistent casing/abbreviations (dirty) |
| Sector | Text | Industry sector the investment is exposed to | ~2% missing |
| FundHouse | Text | Asset management company managing the investment | ~1.5% missing |
| RiskLevel | Text | Assigned risk category: Low / Medium / High | ~2.5% missing |
| InvestedAmount | Numeric | Principal amount invested (in USD) | Some values stored as comma-formatted strings; a few negative values (entry errors) |
| CurrentValue | Numeric | Current market value of the investment (USD) | ~2% missing |
| AnnualReturnPct | Numeric | Annualized return percentage | ~3% missing; contains outliers |
| RiskStdDev | Numeric | Standard deviation of returns (volatility proxy) | ~2% missing; contains outliers |
| InvestmentDate | Date (YYYY-MM-DD) | Date the investment was made | Clean |
| MaturityDate | Date (YYYY-MM-DD) | Expected maturity / horizon date | Clean |

## Clean Dataset — `data/processed/investment_portfolio_clean.csv`

| Column | Data Type | Description | Source |
|---|---|---|---|
| InvestmentID | Text | Unique investment identifier (whitespace trimmed) | Cleaned from raw |
| InvestorSegment | Text | Retail / HNI / Institutional | Raw |
| InvestmentType | Text | Standardized asset class (Title Case, canonical) | Cleaned from raw |
| Region | Text | Standardized region name (canonical) | Cleaned from raw |
| Sector | Text | Industry sector | Raw (missing values imputed via mode) |
| FundHouse | Text | Managing fund house | Raw (missing values imputed via mode) |
| RiskLevel | Text | Low / Medium / High | Raw (missing values imputed via mode) |
| InvestedAmount | Float | Principal invested (USD), always positive | Cleaned (abs value, numeric conversion, outlier-capped) |
| CurrentValue | Float | Current market value (USD) | Recomputed = InvestedAmount × (1 + AnnualReturnPct/100) |
| ProfitLoss | Float | CurrentValue − InvestedAmount (USD) | **Derived** |
| ProfitLossPct | Float | ProfitLoss as % of InvestedAmount | **Derived** |
| AnnualReturnPct | Float | Annualized return % | Cleaned (missing imputed by group median, outlier-capped by IQR within InvestmentType) |
| RiskStdDev | Float | Volatility / standard deviation of returns | Cleaned (same treatment as above) |
| SharpeRatio | Float | Risk-adjusted return: (Return − Risk-Free Rate) / RiskStdDev | **Derived** (Risk-free rate assumed = 4.0%) |
| InvestmentDate | Date | Date investment was made | Raw |
| MaturityDate | Date | Maturity / target horizon date | Raw |
| HoldingPeriodYears | Float | (MaturityDate − InvestmentDate) in years | **Derived** |

## Database Tables — `database/portfolio.db`

### `dim_investment_type`
| Column | Type | Key |
|---|---|---|
| investment_type_id | INTEGER | Primary Key |
| investment_type_name | TEXT | Unique |

### `dim_region`
| Column | Type | Key |
|---|---|---|
| region_id | INTEGER | Primary Key |
| region_name | TEXT | Unique |

### `dim_fund_house`
| Column | Type | Key |
|---|---|---|
| fund_house_id | INTEGER | Primary Key |
| fund_house_name | TEXT | Unique |

### `fact_investments`
| Column | Type | Key |
|---|---|---|
| investment_id | TEXT | Primary Key |
| investor_segment | TEXT | |
| investment_type_id | INTEGER | Foreign Key → dim_investment_type |
| region_id | INTEGER | Foreign Key → dim_region |
| fund_house_id | INTEGER | Foreign Key → dim_fund_house |
| sector | TEXT | |
| risk_level | TEXT | |
| invested_amount | REAL | CHECK > 0 |
| current_value | REAL | |
| profit_loss | REAL | |
| profit_loss_pct | REAL | |
| annual_return_pct | REAL | |
| risk_std_dev | REAL | |
| sharpe_ratio | REAL | |
| investment_date | TEXT (ISO date) | |
| maturity_date | TEXT (ISO date) | |
| holding_period_years | REAL | |
