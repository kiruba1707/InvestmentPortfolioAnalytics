"""
data_cleaning.py
-----------------
DAY 2 DELIVERABLE - Data Cleaning Pipeline

Takes the raw, messy dataset and produces an analysis-ready clean dataset.

Steps performed (in order):
    1. Load raw data
    2. Trim whitespace from ID / text fields
    3. Standardize categorical text (InvestmentType, Region -> Title Case,
       fix known dirty variants to canonical values)
    4. Fix InvestedAmount stored as comma-formatted strings -> numeric
    5. Handle negative InvestedAmount (data entry error) -> take absolute value
    6. Remove exact duplicate rows
    7. Handle missing values (impute using sensible business logic)
    8. Detect & cap outliers using the IQR method
    9. Derive additional analytical fields:
         - ProfitLoss, ProfitLossPct
         - HoldingPeriodYears
         - Risk-adjusted return (Sharpe Ratio approx.)
    10. Data validation checks (schema, ranges, referential sanity)
    11. Export clean dataset + data-quality report

Run:
    python src/data_cleaning.py
Input:
    data/raw/investment_portfolio_raw.csv
Output:
    data/processed/investment_portfolio_clean.csv
    outputs/data_quality_report.txt
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

RAW_PATH = "data/raw/investment_portfolio_raw.csv"
CLEAN_PATH = "data/processed/investment_portfolio_clean.csv"
REPORT_PATH = "outputs/data_quality_report.txt"

RISK_FREE_RATE = 4.0  # % annual, used for Sharpe ratio approximation

# Canonical mapping for dirty categorical values -> clean standardized value
INVESTMENT_TYPE_MAP = {
    "equity": "Equity", "equity ".strip(): "Equity",
    "bond": "Bond",
    "mutual fund": "Mutual Fund", "mutual  fund": "Mutual Fund",
    "etf": "ETF",
    "real estate": "Real Estate",
    "commodity": "Commodity",
    "fixed deposit": "Fixed Deposit", "fd": "Fixed Deposit",
    "cryptocurrency": "Cryptocurrency", "crypto": "Cryptocurrency",
}

REGION_MAP = {
    "north america": "North America", "n. america": "North America",
    "europe": "Europe",
    "asia pacific": "Asia Pacific", "apac": "Asia Pacific",
    "india": "India",
    "middle east": "Middle East",
    "latin america": "Latin America", "latam": "Latin America",
    "africa": "Africa",
}


def standardize_category(value, mapping):
    """Normalize a messy category string to its canonical form."""
    if pd.isna(value):
        return value
    key = str(value).strip().lower()
    return mapping.get(key, str(value).strip().title())


def clean_invested_amount(value):
    """Convert comma-formatted strings / negative values to a clean float."""
    if pd.isna(value):
        return np.nan
    if isinstance(value, str):
        value = value.replace(",", "").strip()
    try:
        num = float(value)
    except (ValueError, TypeError):
        return np.nan
    return abs(num)  # correct negative data-entry errors


def iqr_cap(series, factor=1.5):
    """Cap outliers to the IQR fence instead of dropping rows (preserves sample size)."""
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1
    lower = q1 - factor * iqr
    upper = q3 + factor * iqr
    capped = series.clip(lower=lower, upper=upper)
    n_outliers = int(((series < lower) | (series > upper)).sum())
    return capped, n_outliers, lower, upper


def run_pipeline():
    report_lines = []
    def log(msg):
        print(msg)
        report_lines.append(msg)

    log("=" * 70)
    log("DATA CLEANING PIPELINE - Investment Portfolio Project")
    log(f"Run timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    log("=" * 70)

    # 1. Load
    df = pd.read_csv(RAW_PATH)
    log(f"\n[1] Loaded raw dataset: {df.shape[0]} rows, {df.shape[1]} columns")

    # 2. Trim whitespace on ID / text columns
    text_cols = df.select_dtypes(include="object").columns
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip().replace({"nan": np.nan})
    log(f"[2] Trimmed whitespace on {len(text_cols)} text columns")

    # 3. Standardize categorical fields
    df["InvestmentType"] = df["InvestmentType"].apply(lambda x: standardize_category(x, INVESTMENT_TYPE_MAP))
    df["Region"] = df["Region"].apply(lambda x: standardize_category(x, REGION_MAP))
    log("[3] Standardized 'InvestmentType' and 'Region' categorical values")
    log(f"    Unique InvestmentType values now: {sorted(df['InvestmentType'].dropna().unique())}")
    log(f"    Unique Region values now: {sorted(df['Region'].dropna().unique())}")#Equity,Bond,India

    # 4 & 5. Fix InvestedAmount (string/comma formatting + negative values)
    before_nonnumeric = df["InvestedAmount"].apply(lambda x: isinstance(x, str)).sum()
    df["InvestedAmount"] = df["InvestedAmount"].apply(clean_invested_amount)# convert to Number conversion.
    log(f"[4] Converted {before_nonnumeric} comma-formatted string values in 'InvestedAmount' to numeric")#Converted negative InvestedAmount values to absolute value
    log("[5] Converted negative InvestedAmount values to absolute value (data-entry correction)")

    # 6. Duplicate removal
    n_before = len(df)
    # A true duplicate = every column identical except possibly whitespace already trimmed
    df = df.drop_duplicates()
    n_after = len(df)
    log(f"[6] Removed {n_before - n_after} exact duplicate rows ({n_before} -> {n_after})")

    # Also drop duplicate InvestmentIDs (keep first) after trimming whitespace
    dup_ids = df["InvestmentID"].duplicated().sum()
    df = df.drop_duplicates(subset="InvestmentID", keep="first")
    log(f"    Removed {dup_ids} additional duplicate InvestmentID records")

    # 7. Missing value handling
    log("\n[7] Missing value summary BEFORE imputation:")#replace missing value with median or mode
    missing_before = df.isna().sum()
    for col, cnt in missing_before[missing_before > 0].items():
        log(f"    - {col}: {cnt} missing ({cnt/len(df)*100:.2f}%)")

    # Numeric columns -> median imputation grouped by InvestmentType (business-sensible)
    for col in ["AnnualReturnPct", "RiskStdDev", "CurrentValue"]:
        df[col] = df.groupby("InvestmentType")[col].transform(lambda s: s.fillna(s.median()))
        df[col] = df[col].fillna(df[col].median())  # fallback for any remaining NaN

    # Categorical -> mode imputation
    for col in ["RiskLevel", "Sector", "FundHouse"]:
        mode_val = df[col].mode(dropna=True)
        fill_val = mode_val[0] if len(mode_val) else "Unknown"
        df[col] = df[col].fillna(fill_val)

    log("\n    Imputation strategy applied:")#Missing values (NaN) vandha atha enna value vachu fill pannalam nu decide pannura method dhaan Imputation Strategy.
    log("    - AnnualReturnPct, RiskStdDev, CurrentValue -> median within same InvestmentType")
    log("    - RiskLevel, Sector, FundHouse -> mode (most frequent category)")
    log(f"\n    Missing values AFTER imputation: {int(df.isna().sum().sum())}")

    # 8. Outlier detection & capping (IQR method, applied WITHIN each InvestmentType
    #    group since expected volatility differs a lot by asset class - e.g. Crypto
    #    naturally has far wider return swings than a Fixed Deposit)
    log("\n[8] Outlier detection (IQR method, per InvestmentType group, capped not dropped):")
    for col in ["AnnualReturnPct", "RiskStdDev"]:
        total_out = 0
        capped_series = df[col].copy()
        for inv_type, group_idx in df.groupby("InvestmentType").groups.items():
            capped, n_out, lower, upper = iqr_cap(df.loc[group_idx, col])
            capped_series.loc[group_idx] = capped
            total_out += n_out
        df[col] = capped_series
        log(f"    - {col}: {total_out} outliers capped (group-wise IQR fences by InvestmentType)")

    # InvestedAmount is capped globally since it reflects ticket size, not asset volatility
    capped, n_out, lower, upper = iqr_cap(df["InvestedAmount"])
    df["InvestedAmount"] = capped
    log(f"    - InvestedAmount: {n_out} outliers capped to range [{lower:.2f}, {upper:.2f}]")

    # Recompute CurrentValue consistently after capping returns/amounts
    df["CurrentValue"] = (df["InvestedAmount"] * (1 + df["AnnualReturnPct"] / 100)).round(2)
    #Return value change pannina apram old CurrentValue correct ah irukkaadhu. 
    # Adhanala new return value use panni CurrentValue ah marubadi calculate pannom

    # 9. Derived analytical fields
    df["InvestmentDate"] = pd.to_datetime(df["InvestmentDate"], errors="coerce")
    df["MaturityDate"] = pd.to_datetime(df["MaturityDate"], errors="coerce")

    df["ProfitLoss"] = (df["CurrentValue"] - df["InvestedAmount"]).round(2)#CurrentValue - InvestedAmount
    df["ProfitLossPct"] = ((df["ProfitLoss"] / df["InvestedAmount"]) * 100).round(2)#profit per
    df["HoldingPeriodYears"] = ((df["MaturityDate"] - df["InvestmentDate"]).dt.days / 365.25).round(2)#2020 → 2025 5 years 

    # Risk-adjusted return: Sharpe Ratio approximation
    # Sharpe = (Return - RiskFreeRate) / StdDev of returns
    df["SharpeRatio"] = ((df["AnnualReturnPct"] - RISK_FREE_RATE) / df["RiskStdDev"].replace(0, np.nan)).round(3)
    df["SharpeRatio"] = df["SharpeRatio"].fillna(0)#Better return for each unit of risk.

    log("\n[9] Derived fields created: ProfitLoss, ProfitLossPct, HoldingPeriodYears, SharpeRatio")

    # 10. Data validation checks
    log("\n[10] Data validation checks:")
    checks_passed = True

    if (df["InvestedAmount"] <= 0).any():
        log("    FAIL: Found non-positive InvestedAmount values")
        checks_passed = False
    else:
        log("    PASS: All InvestedAmount values are positive")

    valid_types = set(INVESTMENT_TYPE_MAP.values())
    if not set(df["InvestmentType"].unique()).issubset(valid_types):
        log("    WARNING: Unexpected InvestmentType categories found")
    else:
        log("    PASS: All InvestmentType values are within expected categories")

    if df["InvestmentID"].duplicated().any():
        log("    FAIL: Duplicate InvestmentID still present")
        checks_passed = False
    else:
        log("    PASS: InvestmentID is unique across all records")

    if df.isna().sum().sum() > 0:
        log(f"    WARNING: {int(df.isna().sum().sum())} missing values remain")
    else:
        log("    PASS: No missing values remain in the dataset")

    if (df["MaturityDate"] < df["InvestmentDate"]).any():
        log("    FAIL: Found MaturityDate earlier than InvestmentDate")
        checks_passed = False
    else:
        log("    PASS: All MaturityDate values occur after InvestmentDate")

    log(f"\n    OVERALL VALIDATION STATUS: {'PASSED' if checks_passed else 'FAILED - review warnings above'}")

    # Final column order
    final_cols = [
        "InvestmentID", "InvestorSegment", "InvestmentType", "Region", "Sector",
        "FundHouse", "RiskLevel", "InvestedAmount", "CurrentValue", "ProfitLoss",
        "ProfitLossPct", "AnnualReturnPct", "RiskStdDev", "SharpeRatio",
        "InvestmentDate", "MaturityDate", "HoldingPeriodYears"
    ]
    df = df[final_cols]

    # 11. Export
    os.makedirs("data/processed", exist_ok=True)
    os.makedirs("outputs", exist_ok=True)
    df.to_csv(CLEAN_PATH, index=False)

    log(f"\n[11] Clean dataset exported to: {CLEAN_PATH}")
    log(f"     Final shape: {df.shape[0]} rows x {df.shape[1]} columns")
    log("=" * 70)

    with open(REPORT_PATH, "w") as f:
        f.write("\n".join(report_lines))

    print(f"\nData quality report saved to: {REPORT_PATH}")
    return df


if __name__ == "__main__":
    run_pipeline()
