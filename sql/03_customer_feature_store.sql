-- Customer-month feature store extract for downstream forecasting and ML.

WITH customer_orders AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', CAST(order_date AS DATE)) AS month,
        COUNT(*) AS order_count_90d,
        SUM(quantity * unit_price * (1 - discount_pct)) AS net_revenue_90d
    FROM raw.orders
    GROUP BY 1, 2
),
delivery AS (
    SELECT
        o.customer_id,
        DATE_TRUNC('month', CAST(o.order_date AS DATE)) AS month,
        AVG(DATEDIFF('day', CAST(s.promised_date AS DATE), CAST(s.delivered_date AS DATE))) AS avg_delivery_delay_days
    FROM raw.orders o
    LEFT JOIN raw.shipments s
        ON o.order_id = s.order_id
    GROUP BY 1, 2
),
support AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', CAST(event_date AS DATE)) AS month,
        COUNT(*) AS support_ticket_count_90d
    FROM raw.support_events
    GROUP BY 1, 2
)
SELECT
    co.customer_id,
    co.month,
    co.order_count_90d,
    co.net_revenue_90d,
    COALESCE(d.avg_delivery_delay_days, 0) AS avg_delivery_delay_days,
    COALESCE(s.support_ticket_count_90d, 0) AS support_ticket_count_90d
FROM customer_orders co
LEFT JOIN delivery d
    ON co.customer_id = d.customer_id
   AND co.month = d.month
LEFT JOIN support s
    ON co.customer_id = s.customer_id
   AND co.month = s.month;
