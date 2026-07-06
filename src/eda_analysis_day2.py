import pandas as pd
import matplotlib.pyplot as plt
import os

# Load cleaned dataset
df = pd.read_csv("data/processed/investment_portfolio_clean.csv")

# Create reports folder
os.makedirs("reports", exist_ok=True)

# -----------------------------
# Sharpe Ratio Calculation
# -----------------------------
df["SharpeRatio"] = (
    (df["AnnualReturnPct"] - 4)
    / df["RiskStdDev"]
)

# =====================================================
# 1. Investment Type Distribution
# =====================================================
investment_type = df["InvestmentType"].value_counts()

plt.figure(figsize=(8,6))#width,height inches
plt.bar(investment_type.index, investment_type.values)#x axis,y axis
plt.title("Investment Type Distribution")
plt.xlabel("Investment Type")
plt.ylabel("Count")
plt.xticks(rotation=45)#bond crpypt words 45 deg sanchurukku

plt.savefig(
    "reports/01_investment_type_distribution.png"
)

plt.close()


# =====================================================
# 2. Investor Segment Distribution
# =====================================================
investor_segment = df["InvestorSegment"].value_counts()

plt.figure(figsize=(8,6))
plt.pie(
    investor_segment.values,
    labels=investor_segment.index,#pie chart la retail,hni,institutional word irukkum
    autopct="%1.1f%%"#Idhu percentage display panna use aagudhu.
)

plt.title("Investor Segment Distribution")

plt.savefig(
    "reports/02_investor_segment_distribution.png"
)

plt.close()


# =====================================================
# 3. Risk Level Distribution
# =====================================================
risk_level = df["RiskLevel"].value_counts()

plt.figure(figsize=(8,6))
plt.pie(
    risk_level.values,
    labels=risk_level.index,
    autopct="%1.1f%%"
)

plt.title("Risk Level Distribution")

plt.savefig(
    "reports/03_risk_level_distribution.png"
)

plt.close()


# =====================================================
# 4. Annual Return Distribution
# =====================================================
plt.figure(figsize=(8,6))

plt.hist(
    df["AnnualReturnPct"],
    bins=30
)

plt.title("Annual Return Distribution")
plt.xlabel("Annual Return %")
plt.ylabel("Frequency")

plt.savefig(
    "reports/04_annual_return_distribution.png"
)

plt.close()


# =====================================================
# 5. Invested Amount Distribution
# =====================================================
plt.figure(figsize=(8,6))

plt.hist(
    df["InvestedAmount"],
    bins=30
)

plt.title("Invested Amount Distribution")
plt.xlabel("Investment Amount")
plt.ylabel("Frequency")

plt.savefig(
    "reports/05_invested_amount_distribution.png"
)

plt.close()


# =====================================================
# 6. Average Return by Investment Type
# =====================================================
avg_return = (
    df.groupby("InvestmentType")
    ["AnnualReturnPct"]
    .mean()
)

plt.figure(figsize=(8,6))

plt.bar(
    avg_return.index,
    avg_return.values
)

plt.title("Average Return by Investment Type")
plt.xlabel("Investment Type")
plt.ylabel("Average Return %")

plt.xticks(rotation=45)

plt.savefig(
    "reports/06_average_return_by_type.png"
)

plt.close()


# =====================================================
# 7. Sharpe Ratio by Investment Type
# =====================================================
avg_sharpe = (
    df.groupby("InvestmentType")
    ["SharpeRatio"]
    .mean()
)

plt.figure(figsize=(8,6))

plt.bar(
    avg_sharpe.index,
    avg_sharpe.values
)

plt.title("Sharpe Ratio by Investment Type")
plt.xlabel("Investment Type")
plt.ylabel("Sharpe Ratio")

plt.xticks(rotation=45)

plt.savefig(
    "reports/07_sharpe_ratio_by_type.png"
)

plt.close()


# =====================================================
# 8. Region Wise Average Return
# =====================================================
region_return = (
    df.groupby("Region")
    ["AnnualReturnPct"]
    .mean()
)

plt.figure(figsize=(8,6))

plt.bar(
    region_return.index,
    region_return.values
)

plt.title("Region Wise Average Return")
plt.xlabel("Region")
plt.ylabel("Average Return %")

plt.xticks(rotation=45)

plt.savefig(
    "reports/08_region_wise_return.png"
)

plt.close()


# =====================================================
# 9. Sector Wise Capital Allocation
# =====================================================
sector_capital = (
    df.groupby("Sector")
    ["InvestedAmount"]
    .sum()
)

plt.figure(figsize=(10,6))

plt.bar(
    sector_capital.index,
    sector_capital.values
)

plt.title("Sector Wise Capital Allocation")
plt.xlabel("Sector")
plt.ylabel("Invested Amount")

plt.xticks(rotation=45)

plt.savefig(
    "reports/09_sector_capital_allocation.png"
)

plt.close()


# =====================================================
# 10. Correlation Heatmap
# =====================================================
correlation = df[
    [
        "InvestedAmount",
        "CurrentValue",
        "AnnualReturnPct",
        "RiskStdDev"
    ]
].corr()

plt.figure(figsize=(8,6))

plt.imshow(correlation)

plt.colorbar()

plt.xticks(
    range(len(correlation.columns)),
    correlation.columns,
    rotation=45
)

plt.yticks(
    range(len(correlation.columns)),
    correlation.columns
)

plt.title("Correlation Heatmap")

plt.savefig(
    "reports/10_correlation_heatmap.png"
)

plt.close()

print("EDA Graphs Generated Successfully")
print("Saved inside reports folder")