-- Contract and quality checks used before publishing enterprise KPIs.

SELECT 'orders' AS dataset, 'order_id_unique' AS check_name,
       CASE WHEN COUNT(*) = COUNT(DISTINCT order_id) THEN TRUE ELSE FALSE END AS passed
FROM raw.orders

UNION ALL
SELECT 'orders', 'quantity_positive',
       CASE WHEN SUM(CASE WHEN quantity <= 0 THEN 1 ELSE 0 END) = 0 THEN TRUE ELSE FALSE END
FROM raw.orders

UNION ALL
SELECT 'orders', 'discount_between_0_and_1',
       CASE WHEN SUM(CASE WHEN discount_pct < 0 OR discount_pct > 1 THEN 1 ELSE 0 END) = 0 THEN TRUE ELSE FALSE END
FROM raw.orders

UNION ALL
SELECT 'supplier_contracts', 'payment_terms_within_policy',
       CASE WHEN SUM(CASE WHEN CAST(JSON_VALUE(contract_terms_json, '$.payment_terms_days') AS INT) > 90 THEN 1 ELSE 0 END) = 0 THEN TRUE ELSE FALSE END
FROM raw.supplier_contracts;
