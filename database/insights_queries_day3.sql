-- =====================================================================
-- insights_queries.sql
-- DAY 3 DELIVERABLE - Business Insight SQL Queries
-- Investment Portfolio Performance and Risk-Adjusted Returns
--
-- Run these against database/portfolio.db (SQLite)
--   sqlite3 database/portfolio.db < database/insights_queries.sql
-- or individually via src/queries.py
-- =====================================================================

-- 1. TOTAL AUM (Assets Under Management), Total P/L, Overall Return %
SELECT
    ROUND(SUM(invested_amount), 2)  AS total_invested,
    ROUND(SUM(current_value), 2)    AS total_current_value,
    ROUND(SUM(profit_loss), 2)      AS total_profit_loss,
    ROUND(SUM(profit_loss) * 100.0 / SUM(invested_amount), 2) AS overall_return_pct
FROM fact_investments;

-- 2. AVERAGE RETURN & RISK-ADJUSTED RETURN (SHARPE RATIO) BY INVESTMENT TYPE
SELECT
    t.investment_type_name,
    COUNT(*)                              AS num_investments,
    ROUND(AVG(f.annual_return_pct), 2)    AS avg_return_pct,
    ROUND(AVG(f.risk_std_dev), 2)         AS avg_risk_std_dev,
    ROUND(AVG(f.sharpe_ratio), 3)         AS avg_sharpe_ratio,
    ROUND(SUM(f.invested_amount), 2)      AS total_invested
FROM fact_investments f
JOIN dim_investment_type t ON f.investment_type_id = t.investment_type_id
GROUP BY t.investment_type_name
ORDER BY avg_sharpe_ratio DESC;

-- 3. REGION-WISE PORTFOLIO PERFORMANCE
SELECT
    r.region_name,
    COUNT(*)                            AS num_investments,
    ROUND(SUM(f.invested_amount), 2)    AS total_invested,
    ROUND(AVG(f.annual_return_pct), 2)  AS avg_return_pct,
    ROUND(SUM(f.profit_loss), 2)        AS total_profit_loss
FROM fact_investments f
JOIN dim_region r ON f.region_id = r.region_id
GROUP BY r.region_name
ORDER BY total_invested DESC;

-- 4. RISK DISTRIBUTION (COUNT & CAPITAL BY RISK LEVEL)
SELECT
    risk_level,
    COUNT(*)                           AS num_investments,
    ROUND(SUM(invested_amount), 2)     AS total_invested,
    ROUND(AVG(annual_return_pct), 2)   AS avg_return_pct,
    ROUND(AVG(sharpe_ratio), 3)        AS avg_sharpe_ratio
FROM fact_investments
GROUP BY risk_level
ORDER BY
    CASE risk_level WHEN 'Low' THEN 1 WHEN 'Medium' THEN 2 WHEN 'High' THEN 3 END;

-- 5. TOP 10 BEST-PERFORMING INDIVIDUAL INVESTMENTS (by return %)
SELECT
    f.investment_id, t.investment_type_name, r.region_name,
    f.invested_amount, f.current_value, f.profit_loss, f.annual_return_pct, f.sharpe_ratio
FROM fact_investments f
JOIN dim_investment_type t ON f.investment_type_id = t.investment_type_id
JOIN dim_region r ON f.region_id = r.region_id
ORDER BY f.annual_return_pct DESC
LIMIT 10;

-- 6. BOTTOM 10 WORST-PERFORMING INVESTMENTS (by return %)
SELECT
    f.investment_id, t.investment_type_name, r.region_name,
    f.invested_amount, f.current_value, f.profit_loss, f.annual_return_pct, f.sharpe_ratio
FROM fact_investments f
JOIN dim_investment_type t ON f.investment_type_id = t.investment_type_id
JOIN dim_region r ON f.region_id = r.region_id
ORDER BY f.annual_return_pct ASC
LIMIT 10;

-- 7. FUND HOUSE LEADERBOARD (AUM MANAGED & AVG RETURN)
SELECT
    fh.fund_house_name,
    COUNT(*)                            AS num_investments,
    ROUND(SUM(f.invested_amount), 2)    AS total_aum,
    ROUND(AVG(f.annual_return_pct), 2)  AS avg_return_pct
FROM fact_investments f
JOIN dim_fund_house fh ON f.fund_house_id = fh.fund_house_id
GROUP BY fh.fund_house_name
ORDER BY total_aum DESC;

-- 8. INVESTOR SEGMENT ANALYSIS (Retail vs HNI vs Institutional)
SELECT
    investor_segment,
    COUNT(*)                           AS num_investments,
    ROUND(SUM(invested_amount), 2)     AS total_invested,
    ROUND(AVG(annual_return_pct), 2)   AS avg_return_pct
FROM fact_investments
GROUP BY investor_segment
ORDER BY total_invested DESC;

-- 9. SECTOR-WISE CONCENTRATION OF CAPITAL
SELECT
    sector,
    COUNT(*)                          AS num_investments,
    ROUND(SUM(invested_amount), 2)    AS total_invested,
    ROUND(AVG(annual_return_pct), 2)  AS avg_return_pct
FROM fact_investments
GROUP BY sector
ORDER BY total_invested DESC;

-- 10. HIGH-RISK / LOW-RETURN "RED FLAG" INVESTMENTS (Risk without reward)
SELECT
    f.investment_id, t.investment_type_name, f.risk_level,
    f.annual_return_pct, f.risk_std_dev, f.sharpe_ratio
FROM fact_investments f
JOIN dim_investment_type t ON f.investment_type_id = t.investment_type_id
WHERE f.risk_level = 'High' AND f.annual_return_pct < (
    SELECT AVG(annual_return_pct) FROM fact_investments
)
ORDER BY f.sharpe_ratio ASC
LIMIT 10;
