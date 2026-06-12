"""
analyze.py
Loads clean transaction data into SQLite, runs SQL analysis queries,
and generates KPI charts saved to dashboard/
"""

import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import os

DB_PATH = "data/transactions.db"
DASHBOARD_DIR = "dashboard"
DATA_PATH = "data/transactions_clean.csv"

os.makedirs(DASHBOARD_DIR, exist_ok=True)

# ── Load CSV into SQLite ──────────────────────────────────────────────────────
def load_to_db():
    df = pd.read_csv(DATA_PATH, parse_dates=["transaction_date"])
    conn = sqlite3.connect(DB_PATH)
    df.to_sql("transactions", conn, if_exists="replace", index=False)
    conn.close()
    print(f"Loaded {len(df)} records into SQLite DB at {DB_PATH}")
    return df

def query(sql):
    conn = sqlite3.connect(DB_PATH)
    result = pd.read_sql_query(sql, conn)
    conn.close()
    return result

# ── Chart helpers ─────────────────────────────────────────────────────────────
COLORS = ["#2563EB", "#EF4444", "#10B981", "#F59E0B", "#8B5CF6"]

def save_bar(df, x_col, y_col, title, filename, color="#2563EB", rotate=False):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(df[x_col], df[y_col], color=color, edgecolor="white")
    ax.set_title(title, fontsize=13, fontweight="bold", pad=10)
    ax.set_xlabel(x_col.replace("_", " ").title())
    ax.set_ylabel(y_col.replace("_", " ").title())
    if rotate:
        plt.xticks(rotation=30, ha="right")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    plt.tight_layout()
    path = os.path.join(DASHBOARD_DIR, filename)
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"Saved: {path}")

def save_line(df, x_col, y_col, title, filename, color="#2563EB"):
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(df[x_col], df[y_col], marker="o", color=color, linewidth=2)
    ax.fill_between(df[x_col], df[y_col], alpha=0.1, color=color)
    ax.set_title(title, fontsize=13, fontweight="bold", pad=10)
    ax.set_xlabel(x_col.replace("_", " ").title())
    ax.set_ylabel(y_col.replace("_", " ").title())
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    path = os.path.join(DASHBOARD_DIR, filename)
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"Saved: {path}")

# ── Run analysis ──────────────────────────────────────────────────────────────
def run():
    load_to_db()

    # 1. Transaction status breakdown
    df1 = query("""
        SELECT transaction_status, COUNT(*) AS total_transactions
        FROM transactions
        GROUP BY transaction_status ORDER BY total_transactions DESC
    """)
    save_bar(df1, "transaction_status", "total_transactions",
             "Transaction Volume by Status", "01_status_breakdown.png", color="#2563EB")

    # 2. Fraud rate by country (top 10)
    df2 = query("""
        SELECT country,
               ROUND(100.0 * SUM(is_fraud) / COUNT(*), 2) AS fraud_rate_pct
        FROM transactions
        GROUP BY country ORDER BY fraud_rate_pct DESC LIMIT 10
    """)
    save_bar(df2, "country", "fraud_rate_pct",
             "Fraud Rate by Country (Top 10)", "02_fraud_by_country.png", color="#EF4444")

    # 3. Fraud rate by payment method
    df3 = query("""
        SELECT payment_method,
               ROUND(100.0 * SUM(is_fraud) / COUNT(*), 2) AS fraud_rate_pct
        FROM transactions
        GROUP BY payment_method ORDER BY fraud_rate_pct DESC
    """)
    save_bar(df3, "payment_method", "fraud_rate_pct",
             "Fraud Rate by Payment Method", "03_fraud_by_payment.png",
             color="#F59E0B", rotate=True)

    # 4. Monthly fraud trend
    df4 = query("""
        SELECT STRFTIME('%Y-%m', transaction_date) AS month,
               ROUND(100.0 * SUM(is_fraud) / COUNT(*), 2) AS fraud_rate_pct
        FROM transactions
        GROUP BY month ORDER BY month
    """)
    save_line(df4, "month", "fraud_rate_pct",
              "Monthly Fraud Rate Trend (%)", "04_monthly_fraud_trend.png", color="#EF4444")

    # 5. Monthly transaction volume
    df5 = query("""
        SELECT STRFTIME('%Y-%m', transaction_date) AS month,
               COUNT(*) AS total_transactions
        FROM transactions
        GROUP BY month ORDER BY month
    """)
    save_line(df5, "month", "total_transactions",
              "Monthly Transaction Volume", "05_monthly_volume.png", color="#2563EB")

    # 6. Carrier flagged rate
    df6 = query("""
        SELECT carrier_name,
               ROUND(100.0 * SUM(CASE WHEN transaction_status IN ('flagged','under_review') THEN 1 ELSE 0 END) / COUNT(*), 2) AS flagged_rate_pct
        FROM transactions
        GROUP BY carrier_name ORDER BY flagged_rate_pct DESC
    """)
    save_bar(df6, "carrier_name", "flagged_rate_pct",
             "Flagged Transaction Rate by Carrier", "06_carrier_flags.png", color="#8B5CF6")

    # 7. KPI summary
    kpis = query("""
        SELECT
            COUNT(*) AS total_transactions,
            SUM(is_fraud) AS total_fraud,
            ROUND(100.0 * SUM(is_fraud) / COUNT(*), 2) AS fraud_rate_pct,
            ROUND(AVG(amount_usd), 2) AS avg_transaction_usd,
            ROUND(SUM(CASE WHEN transaction_status='flagged' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS flagged_rate_pct
        FROM transactions
    """)
    print("\n── KPI Summary ──────────────────────────────")
    for col in kpis.columns:
        print(f"  {col}: {kpis[col][0]}")
    print("─────────────────────────────────────────────\n")

    print("All charts saved to dashboard/")

if __name__ == "__main__":
    run()
