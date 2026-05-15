-- Curated KPI model for finance, supply chain, and operations reporting.
-- Compatible with most analytical warehouses after replacing table names.

WITH order_metrics AS (
    SELECT
        DATE_TRUNC('month', CAST(o.order_date AS DATE)) AS month,
        o.region,
        COUNT(DISTINCT o.order_id) AS orders,
        SUM(o.quantity) AS units_sold,
        SUM(o.quantity * o.unit_price) AS gross_revenue,
        SUM(o.quantity * o.unit_price * (1 - o.discount_pct)) AS net_revenue,
        SUM(s.freight_cost) AS freight_cost,
        AVG(CASE WHEN CAST(s.delivered_date AS DATE) <= CAST(s.promised_date AS DATE) THEN 1.0 ELSE 0.0 END) AS on_time_delivery_rate
    FROM raw.orders o
    LEFT JOIN raw.shipments s
        ON o.order_id = s.order_id
    GROUP BY 1, 2
),
finance AS (
    SELECT
        a.month,
        a.region,
        a.operating_cost,
        p.planned_revenue,
        p.planned_margin_pct
    FROM raw.finance_actuals a
    INNER JOIN raw.finance_plan p
        ON a.month = p.month
       AND a.region = p.region
)
SELECT
    o.month,
    o.region,
    o.orders,
    o.units_sold,
    o.gross_revenue,
    o.net_revenue,
    o.freight_cost,
    o.on_time_delivery_rate,
    (o.net_revenue - f.operating_cost) / NULLIF(o.net_revenue, 0) AS gross_margin_pct,
    (o.net_revenue - f.planned_revenue) / NULLIF(f.planned_revenue, 0) AS plan_variance_pct,
    o.freight_cost / NULLIF(o.net_revenue, 0) AS freight_pct_of_revenue
FROM order_metrics o
INNER JOIN finance f
    ON o.month = f.month
   AND o.region = f.region;
