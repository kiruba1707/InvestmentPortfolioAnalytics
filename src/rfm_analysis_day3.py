import pandas as pd
from datetime import datetime

# Load cleaned dataset
df = pd.read_csv(
    "data/processed/investment_portfolio_clean.csv"
)

# Convert date column to datetime
df["InvestmentDate"] = pd.to_datetime(
    df["InvestmentDate"]
)

# Analysis date
today = datetime(2025, 1, 1)

# RFM Calculation
rfm = df.groupby("InvestorSegment").agg({
    "InvestmentDate": lambda x: (
        today - x.max()
    ).days,
    "InvestmentID": "count",
    "InvestedAmount": "sum"
})

# Rename columns
rfm.columns = [
    "Recency",
    "Frequency",
    "Monetary"
]

# Segment Rules
def assign_segment(row):

    if (
        row["Recency"] <= 90 and
        row["Frequency"] >= 300 and
        row["Monetary"] >= 500000000
    ):
        return "Champions"

    elif (
        row["Frequency"] >= 250
    ):
        return "Loyal Investors"

    elif (
        row["Monetary"] >= 400000000
    ):
        return "High Value Investors"

    else:
        return "At Risk Investors"

rfm["Segment"] = rfm.apply(
    assign_segment,
    axis=1
)

# Save output
rfm.to_csv(
    "outputs/rfm_results.csv"
)

print("\nRFM RESULTS\n")
print(rfm)

print(
    "\nSaved to outputs/rfm_results.csv"
)