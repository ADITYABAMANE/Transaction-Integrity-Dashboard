"""
generate_data.py
Generates a synthetic e-commerce transaction dataset and saves it to data/transactions.csv
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

random.seed(42)
np.random.seed(42)

NUM_RECORDS = 5000
START_DATE = datetime(2024, 1, 1)

COUNTRIES = ["US", "IN", "UK", "DE", "FR", "NG", "BR", "CN", "PK", "AU"]
PAYMENT_METHODS = ["credit_card", "debit_card", "paypal", "bank_transfer", "crypto"]
CARRIERS = ["FedEx", "UPS", "DHL", "USPS", "BlueDart"]
STATUSES = ["completed", "flagged", "failed", "under_review"]

def random_date(start, days=365):
    return start + timedelta(days=random.randint(0, days), hours=random.randint(0, 23))

records = []
for i in range(NUM_RECORDS):
    is_fraud = random.random() < 0.08  # ~8% fraud rate

    amount = round(random.uniform(500, 8000), 2) if is_fraud else round(random.uniform(10, 1500), 2)
    country = random.choice(["NG", "PK", "CN"]) if is_fraud else random.choice(COUNTRIES)
    payment = random.choice(["crypto", "bank_transfer"]) if is_fraud else random.choice(PAYMENT_METHODS)
    attempts = random.randint(3, 8) if is_fraud else random.randint(1, 2)
    status = random.choice(["flagged", "under_review"]) if is_fraud else random.choice(["completed", "failed"])

    records.append({
        "transaction_id": f"TXN{100000 + i}",
        "user_id": f"USR{random.randint(1000, 9999)}",
        "carrier_id": f"CAR{random.randint(100, 999)}",
        "carrier_name": random.choice(CARRIERS),
        "transaction_date": random_date(START_DATE).strftime("%Y-%m-%d %H:%M:%S"),
        "amount_usd": amount,
        "payment_method": payment,
        "country": country,
        "login_attempts": attempts,
        "transaction_status": status,
        "is_fraud": int(is_fraud)
    })

df = pd.DataFrame(records)
os.makedirs("data", exist_ok=True)
df.to_csv("data/transactions.csv", index=False)
print(f"Generated {len(df)} records -> data/transactions.csv")
print(f"Fraud records: {df['is_fraud'].sum()} ({df['is_fraud'].mean()*100:.1f}%)")
