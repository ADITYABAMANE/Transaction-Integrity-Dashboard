"""
validate_data.py
Cleans and validates the transaction dataset.
Flags data quality issues and outputs a clean CSV for analysis.
"""

import pandas as pd
import os

def load_data(path="data/transactions.csv"):
    df = pd.read_csv(path, parse_dates=["transaction_date"])
    print(f"Loaded {len(df)} records from {path}")
    return df

def validate(df):
    issues = []

    # Check for nulls
    null_counts = df.isnull().sum()
    for col, count in null_counts.items():
        if count > 0:
            issues.append(f"NULL values in column '{col}': {count} rows")

    # Check for negative amounts
    neg_amounts = df[df["amount_usd"] <= 0]
    if len(neg_amounts) > 0:
        issues.append(f"Non-positive amount_usd: {len(neg_amounts)} rows")

    # Check for duplicate transaction IDs
    dupes = df[df.duplicated("transaction_id")]
    if len(dupes) > 0:
        issues.append(f"Duplicate transaction_ids: {len(dupes)} rows")

    # Check for invalid login attempts
    invalid_attempts = df[df["login_attempts"] < 1]
    if len(invalid_attempts) > 0:
        issues.append(f"Invalid login_attempts (<1): {len(invalid_attempts)} rows")

    if issues:
        print("\n[DATA QUALITY ISSUES FOUND]")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print("\n[DATA QUALITY] No issues found.")

    return issues

def clean(df):
    original_len = len(df)

    # Drop nulls
    df = df.dropna()

    # Remove negative amounts
    df = df[df["amount_usd"] > 0]

    # Remove duplicates
    df = df.drop_duplicates(subset="transaction_id")

    print(f"\nCleaned: {original_len - len(df)} rows removed. {len(df)} records remain.")
    return df

def save(df, path="data/transactions_clean.csv"):
    os.makedirs("data", exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Clean data saved to {path}")

if __name__ == "__main__":
    df = load_data()
    validate(df)
    df_clean = clean(df)
    save(df_clean)
