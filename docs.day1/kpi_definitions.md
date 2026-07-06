# KPI Identification
### Investment Portfolio Performance and Risk-Adjusted Returns — Level 1

| KPI | Formula | Business Meaning | Where Shown |
|---|---|---|---|
| **Total Invested (AUM)** | SUM(InvestedAmount) | Total capital under management across the (filtered) portfolio | KPI card, Portfolio Overview |
| **Current Portfolio Value** | SUM(CurrentValue) | Present market worth of the portfolio | KPI card |
| **Total Profit / Loss** | SUM(CurrentValue) − SUM(InvestedAmount) | Absolute gain/loss generated | KPI card |
| **Overall Return %** | TotalProfitLoss / TotalInvested × 100 | Overall portfolio performance | KPI card delta |
| **Average Annual Return %** | MEAN(AnnualReturnPct) | Typical return generated per investment | KPI card, Return by Type tab |
| **Risk (Standard Deviation)** | STD(Returns) / RiskStdDev field | Volatility / uncertainty of returns — proxy for risk | Risk Distribution tab |
| **Sharpe Ratio (Risk-Adjusted Return)** | (AnnualReturnPct − RiskFreeRate) / RiskStdDev | Return earned *per unit of risk taken* — the core "risk-adjusted returns" metric of this project. Higher = more efficient use of risk. | KPI card, Return by Type tab |
| **Portfolio Composition %** | InvestedAmount by category / Total InvestedAmount | Where capital is concentrated (by type/region/sector) | Portfolio Overview, Region Analysis |
| **Top/Bottom Performers** | Rank by AnnualReturnPct or SharpeRatio | Identify best & worst individual investments for review | Top Investments tab |
| **Risk Distribution %** | Count/Capital by RiskLevel (Low/Medium/High) | Understand the firm's overall risk appetite/exposure | Risk Distribution tab |
| **Holding Period (Years)** | MaturityDate − InvestmentDate | Typical investment horizon | Data dictionary / derived field |

## Why Sharpe Ratio is the Centerpiece KPI

The project title specifically calls out **risk-adjusted returns**. Raw return
percentage alone is misleading — e.g. Cryptocurrency shows the highest average
raw return in this dataset, but also carries by far the highest risk (volatility).
The **Sharpe Ratio** normalizes return by the risk taken, so it is used
throughout the dashboard as the primary metric for comparing investment types
on a fair, risk-adjusted basis — directly answering the core business question
"which investments are actually the *smartest* place to put capital, not just
the highest-returning."

**Risk-free rate assumption**: 4.0% annually (used consistently across all
Sharpe Ratio calculations in the cleaning pipeline, SQL queries, and dashboard).
