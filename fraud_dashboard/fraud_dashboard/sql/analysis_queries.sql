-- ============================================================
-- Transaction Integrity Analysis Queries
-- Run these against the SQLite DB created by analyze.py
-- ============================================================


-- 1. Overall transaction summary by status
SELECT
    transaction_status,
    COUNT(*) AS total_transactions,
    ROUND(AVG(amount_usd), 2) AS avg_amount,
    ROUND(SUM(amount_usd), 2) AS total_amount
FROM transactions
GROUP BY transaction_status
ORDER BY total_transactions DESC;


-- 2. Fraud rate by country
SELECT
    country,
    COUNT(*) AS total,
    SUM(is_fraud) AS fraud_count,
    ROUND(100.0 * SUM(is_fraud) / COUNT(*), 2) AS fraud_rate_pct
FROM transactions
GROUP BY country
ORDER BY fraud_rate_pct DESC;


-- 3. High-risk transactions: high amount + multiple login attempts
SELECT
    transaction_id,
    user_id,
    carrier_name,
    amount_usd,
    login_attempts,
    country,
    transaction_status
FROM transactions
WHERE amount_usd > 2000
  AND login_attempts >= 3
ORDER BY amount_usd DESC
LIMIT 20;


-- 4. Fraud rate by payment method
SELECT
    payment_method,
    COUNT(*) AS total,
    SUM(is_fraud) AS fraud_count,
    ROUND(100.0 * SUM(is_fraud) / COUNT(*), 2) AS fraud_rate_pct
FROM transactions
GROUP BY payment_method
ORDER BY fraud_rate_pct DESC;


-- 5. Monthly transaction volume and fraud trend
SELECT
    STRFTIME('%Y-%m', transaction_date) AS month,
    COUNT(*) AS total_transactions,
    SUM(is_fraud) AS fraud_count,
    ROUND(100.0 * SUM(is_fraud) / COUNT(*), 2) AS fraud_rate_pct,
    ROUND(SUM(amount_usd), 2) AS total_volume_usd
FROM transactions
GROUP BY month
ORDER BY month;


-- 6. Carriers with highest flagged transaction rate
SELECT
    carrier_name,
    COUNT(*) AS total,
    SUM(CASE WHEN transaction_status IN ('flagged', 'under_review') THEN 1 ELSE 0 END) AS flagged_count,
    ROUND(100.0 * SUM(CASE WHEN transaction_status IN ('flagged', 'under_review') THEN 1 ELSE 0 END) / COUNT(*), 2) AS flagged_rate_pct
FROM transactions
GROUP BY carrier_name
ORDER BY flagged_rate_pct DESC;


-- 7. Users with repeated suspicious activity (multiple flagged transactions)
SELECT
    user_id,
    COUNT(*) AS flagged_transactions,
    ROUND(SUM(amount_usd), 2) AS total_flagged_amount
FROM transactions
WHERE transaction_status IN ('flagged', 'under_review')
GROUP BY user_id
HAVING COUNT(*) > 1
ORDER BY flagged_transactions DESC
LIMIT 15;
