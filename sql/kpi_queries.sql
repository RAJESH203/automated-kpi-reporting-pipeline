-- KPI layer equivalent of pipeline.py (SQL Server / PostgreSQL style)
-- Monthly revenue, orders, AOV, cancellation rate, MoM change

WITH clean AS (
    SELECT *
    FROM transactions_raw
    WHERE unit_price >= 0
      AND order_date IS NOT NULL
    QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY order_date) = 1
),
monthly AS (
    SELECT
        DATE_TRUNC('month', order_date) AS month,
        COUNT(*) FILTER (WHERE status = 'Completed') AS orders,
        SUM(quantity * unit_price) FILTER (WHERE status = 'Completed') AS revenue,
        AVG(quantity * unit_price) FILTER (WHERE status = 'Completed') AS avg_order_value,
        100.0 * COUNT(*) FILTER (WHERE status = 'Cancelled') / COUNT(*) AS cancellation_rate_pct
    FROM clean
    GROUP BY 1
)
SELECT
    month,
    orders,
    ROUND(revenue, 2) AS revenue,
    ROUND(avg_order_value, 2) AS avg_order_value,
    ROUND(cancellation_rate_pct, 2) AS cancellation_rate_pct,
    ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
          / LAG(revenue) OVER (ORDER BY month), 2) AS revenue_mom_pct
FROM monthly
ORDER BY month;

-- Data quality checks
SELECT 'duplicate order_id' AS check_name, COUNT(*) - COUNT(DISTINCT order_id) AS rows_affected FROM transactions_raw
UNION ALL
SELECT 'negative unit_price', COUNT(*) FROM transactions_raw WHERE unit_price < 0
UNION ALL
SELECT 'missing region', COUNT(*) FROM transactions_raw WHERE region IS NULL;
