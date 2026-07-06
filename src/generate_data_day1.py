"""
generate_data.py
-----------------
DAY 1 DELIVERABLE - Dataset Creation

Generates a realistic, intentionally "messy" raw dataset for an
Investment Portfolio Performance & Risk-Adjusted Returns analytics project.

The dataset simulates a portfolio management firm's investment records
across multiple asset classes, regions, and time periods.

Intentional data-quality issues are injected on purpose (missing values,
duplicates, inconsistent casing, outliers) so that the Day 2 cleaning
pipeline has real work to do and can be demonstrated meaningfully.

Run:
    python src/generate_data.py
Output:
    data/raw/investment_portfolio_raw.csv
"""

import numpy as np
import pandas as pd#df
from datetime import datetime, timedelta
import random
import os

# Reproducibility
np.random.seed(42)
random.seed(42)#run constant

N_RECORDS = 20000

# ---------------------------------------------------------------
# Reference / lookup values
# ---------------------------------------------------------------
INVESTMENT_TYPES = ["Equity", "Bond", "Mutual Fund", "ETF", "Real Estate",
                     "Commodity", "Fixed Deposit", "Cryptocurrency"]

# Some deliberately inconsistent casing/spacing versions to simulate
# real-world dirty data entry (cleaned in Day 2)
INVESTMENT_TYPES_DIRTY_VARIANTS = {
    "Equity": ["Equity", "equity", "EQUITY ", " Equity"],
    "Bond": ["Bond", "bond", "BOND"],
    "Mutual Fund": ["Mutual Fund", "mutual fund", "Mutual  Fund"],
    "ETF": ["ETF", "etf", "Etf"],
    "Real Estate": ["Real Estate", "real estate", "REAL ESTATE"],
    "Commodity": ["Commodity", "commodity"],
    "Fixed Deposit": ["Fixed Deposit", "fixed deposit", "FD"],
    "Cryptocurrency": ["Cryptocurrency", "crypto", "CRYPTOCURRENCY"]
}

REGIONS = ["North America", "Europe", "Asia Pacific", "India",
           "Middle East", "Latin America", "Africa"]

REGION_DIRTY_VARIANTS = {
    "North America": ["North America", "north america", "N. America"],
    "Europe": ["Europe", "europe", "EUROPE"],
    "Asia Pacific": ["Asia Pacific", "asia pacific", "APAC"],
    "India": ["India", "india", "INDIA"],
    "Middle East": ["Middle East", "middle east"],
    "Latin America": ["Latin America", "latin america", "LATAM"],
    "Africa": ["Africa", "africa"]
}

RISK_LEVELS = ["Low", "Medium", "High"]

SECTORS = ["Technology", "Healthcare", "Financial Services", "Energy",
           "Consumer Goods", "Industrials", "Utilities", "Real Estate",
           "Telecom", "Materials"]

FUND_HOUSES = ["Vanguard Global", "BlackRock Capital", "HDFC Asset Mgmt",
               "ICICI Prudential", "Fidelity Investments", "SBI Mutual Fund",
               "Axis Asset Management", "JP Morgan AM", "Kotak Mahindra AMC",
               "Franklin Templeton"]

INVESTOR_SEGMENTS = ["Retail", "HNI", "Institutional"]

# Base expected annual return % and volatility (std dev) per investment type
# Used to generate realistic returns and risk (std dev) figures
RETURN_PROFILE = {
    "Equity":          {"mean": 12.0, "std": 18.0},
    "Bond":            {"mean": 6.5,  "std": 4.5},
    "Mutual Fund":     {"mean": 10.0, "std": 10.0},
    "ETF":             {"mean": 9.5,  "std": 9.0},
    "Real Estate":     {"mean": 8.0,  "std": 7.0},
    "Commodity":       {"mean": 7.0,  "std": 15.0},
    "Fixed Deposit":   {"mean": 6.0,  "std": 0.8},
    "Cryptocurrency":  {"mean": 20.0, "std": 45.0},
}

# RISK_FREE_RATE = 4.0  # % ,//benchmark ,used later for Sharpe Ratio calculation


def random_date(start, end):#01.07.2026,31.07.2026generate investment date
    delta = end - start#30, 1825 days 5years approx
    return start + timedelta(days=random.randint(0, delta.days))#Investment Date random ah generate panna.
        #01.07.2026+6=07.07.2026

def pick_dirty(value_map, clean_key):#
    """Return a randomly chosen 'dirty' text variant for a clean category value."""
    variants = value_map[clean_key]
    return random.choice(variants)#Clean data ah intentionally dirty data a maatha.


def generate_dataset(n=N_RECORDS):
    start_date = datetime(2019, 1, 1)
    end_date = datetime(2024, 12, 31)

    rows = []
    for i in range(1, n + 1):
        inv_type = random.choice(INVESTMENT_TYPES)#Equity
        region = random.choice(REGIONS)
        risk = random.choices(RISK_LEVELS, weights=[0.35, 0.40, 0.25])[0]
        sector = random.choice(SECTORS)
        fund_house = random.choice(FUND_HOUSES)
        segment = random.choice(INVESTOR_SEGMENTS)

        invested_amount = round(np.random.uniform(10000, 5_000_000), 2)#2345678.46

        profile = RETURN_PROFILE[inv_type]#Equity la mean:12,std:18
        annual_return_pct = np.random.normal(profile["mean"], profile["std"])#12 to 18 la random no : 14.62
        annual_return_pct = round(annual_return_pct, 2)#14.62

        # Risk (std dev of returns) roughly tied to investment type volatility
        risk_std_dev = round(abs(np.random.normal(profile["std"], profile["std"] * 0.2)), 2)#
                                                   #18,18*0.2=3.6 (18,3.6) 18 pakkathula irukka random no 17.89
        current_value = round(invested_amount * (1 + annual_return_pct / 100), 2)
                              #10,00,000*(1+14.62/100)=1146200.56789
        investment_date = random_date(start_date, end_date - timedelta(days=365))
                                     #01.07.2026,31.07.2026-365=31.12.2023
        maturity_date = investment_date + timedelta(days=random.choice([365, 730, 1095, 1825, 3650]))
                        #04.06.2022+1825=03.06.2027
        # Deliberately inject dirty text for categorical fields (~ to be cleaned Day 2)
        inv_type_raw = pick_dirty(INVESTMENT_TYPES_DIRTY_VARIANTS, inv_type) if random.random() < 0.35 else inv_type
                                                                                    #0.02<0.35 true so EQUITY ethu random ah eduthuchu else 8<0.35 na Equity
        region_raw = pick_dirty(REGION_DIRTY_VARIANTS, region) if random.random() < 0.30 else region
                                                                #0.23<0.30 true so INDIA else flase India.72<0.30 
        row = {
            "InvestmentID": f"INV{i:05d}",
            "InvestorSegment": segment,
            "InvestmentType": inv_type_raw,
            "Region": region_raw,
            "Sector": sector,
            "FundHouse": fund_house,
            "RiskLevel": risk,
            "InvestedAmount": invested_amount,
            "CurrentValue": current_value,
            "AnnualReturnPct": annual_return_pct,
            "RiskStdDev": risk_std_dev,
            "InvestmentDate": investment_date.strftime("%Y-%m-%d"),
            "MaturityDate": maturity_date.strftime("%Y-%m-%d"),
        }
        rows.append(row)

    df = pd.DataFrame(rows)

    # -----------------------------------------------------------
    # Inject data quality issues intentionally (for Day 2 cleaning)
    # -----------------------------------------------------------

    # 1. Missing values in several columns
    for col, frac in [("AnnualReturnPct", 0.03), ("CurrentValue", 0.02),
                       ("RiskLevel", 0.025), ("Sector", 0.02),
                       ("RiskStdDev", 0.02), ("FundHouse", 0.015)]:
        idx = df.sample(frac=frac, random_state=hash(col) % 1000).index #30% of 20000=6000 rows picks randomly
                                   #for all columns not same rows are missing so we use hash(col)
        df.loc[idx, col] = np.nan

    # 2. Duplicate rows (~2%)
    dup_rows = df.sample(frac=0.02, random_state=7)#20000 *0.02=400 row stored in dup_rows
    df = pd.concat([df, dup_rows], ignore_index=True)#original+400 index num same to avoid ignore_index=true

    # 3. Outliers - unrealistic extreme values
    outlier_idx = df.sample(n=8, random_state=11).index
    df.loc[outlier_idx, "AnnualReturnPct"] = df.loc[outlier_idx, "AnnualReturnPct"] * 9 #


    neg_idx = df.sample(n=5, random_state=13).index
    df.loc[neg_idx, "InvestedAmount"] = df.loc[neg_idx, "InvestedAmount"] * -1

    # 4. Inconsistent number formatting (string with commas) in a few rows
    df["InvestedAmount"] = df["InvestedAmount"].astype(object)
    str_idx = df.sample(n=10, random_state=17).index
    df.loc[str_idx, "InvestedAmount"] = df.loc[str_idx, "InvestedAmount"].apply(
        lambda x: f"{float(x):,.2f}"
    )

    # 5. Extra whitespace in ID fields
    ws_idx = df.sample(n=6, random_state=19).index
    df.loc[ws_idx, "InvestmentID"] = df.loc[ws_idx, "InvestmentID"].apply(lambda x: f" {x} ")

    # Shuffle rows
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)#old index delete pannitu fresh index podrom
                  #100% dataset shuffle
    return df


if __name__ == "__main__":
    os.makedirs("data/raw", exist_ok=True)
    df = generate_dataset()
    out_path = "data/raw/investment_portfolio_raw.csv"
    df.to_csv(out_path, index=False)
    print(f"Raw dataset generated: {out_path}")
    print(f"Shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
    print("\nSample rows:")
    print(df.head(5).to_string())
