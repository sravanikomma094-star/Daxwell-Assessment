# KPI Framework

| Domain | KPI | Definition | Business Use |
| --- | --- | --- | --- |
| Finance | Net Revenue | `quantity * unit_price * (1 - discount_pct)` | Revenue tracking and forecasting |
| Finance | Gross Margin % | `(net_revenue - operating_cost) / net_revenue` | Profitability monitoring |
| Finance | Plan Variance % | `(net_revenue - planned_revenue) / planned_revenue` | Planning accuracy |
| Supply Chain | On-Time Delivery Rate | Share of shipments delivered by promised date | Carrier and supplier performance |
| Supply Chain | Freight % of Revenue | `freight_cost / net_revenue` | Cost optimization |
| Operations | Support Ticket Count | Customer issues per month | Service quality and defect detection |
| Operations | Stockout Risk Score | Share of SKU inventory below reorder point | Inventory planning |

All KPIs are defined once and reused across SQL, Python pipeline output, and dashboard reporting.
