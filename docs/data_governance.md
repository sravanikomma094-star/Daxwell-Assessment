# Data Governance And Contract Validation

The project includes governance controls that are common in enterprise data platforms.

## Data Contracts

- `orders.order_id` must be unique.
- `orders.quantity` and `orders.unit_price` must be positive.
- `orders.discount_pct` must be between 0 and 1.
- `supplier_contracts.contract_terms.payment_terms_days` must be within policy.
- `supplier_contracts.contract_terms.service_level_pct` must be between 0 and 1.

## Quality Assurance

Quality reports are written to `data/curated/data_quality_report.csv`. A production platform would publish the same checks as Airflow task gates and alert on failures before downstream dashboards refresh.

## Definition Consistency

The KPI framework in `docs/kpi_framework.md` acts as the semantic contract between finance, operations, supply chain, product, and engineering teams.
