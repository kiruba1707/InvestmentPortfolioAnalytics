import pandas as pd
import matplotlib.pyplot as plt

# Load cleaned dataset
df = pd.read_csv("data/processed/investment_portfolio_clean.csv")

# -------------------------------
# 1. Investor Segment Distribution
# -------------------------------

segment_count = df["InvestorSegment"].value_counts()

plt.figure(figsize=(8,6))
plt.pie(
    segment_count,
    labels=segment_count.index,
    autopct='%1.1f%%'
)
plt.title("Investor Segment Distribution")
plt.show()


# -------------------------------
# 2. Total Investment by Segment
# -------------------------------

investment_by_segment = (
    df.groupby("InvestorSegment")["InvestedAmount"]
      .sum()
)

plt.figure(figsize=(8,6))
plt.bar(
    investment_by_segment.index,
    investment_by_segment.values
)
plt.title("Total Investment by Segment")
plt.xlabel("Investor Segment")
plt.ylabel("Total Invested Amount")
plt.show()


# -------------------------------
# 3. Average Return by Segment
# -------------------------------

return_by_segment = (
    df.groupby("InvestorSegment")["AnnualReturnPct"]
      .mean()
)

plt.figure(figsize=(8,6))
plt.bar(
    return_by_segment.index,
    return_by_segment.values
)
plt.title("Average Return by Segment")
plt.xlabel("Investor Segment")
plt.ylabel("Average Return (%)")
plt.show()


# -------------------------------
# 4. Average Sharpe Ratio by Segment
# -------------------------------

sharpe_by_segment = (
    df.groupby("InvestorSegment")["SharpeRatio"]
      .mean()
)

plt.figure(figsize=(8,6))
plt.bar(
    sharpe_by_segment.index,
    sharpe_by_segment.values
)
plt.title("Average Sharpe Ratio by Segment")
plt.xlabel("Investor Segment")
plt.ylabel("Average Sharpe Ratio")
plt.show()