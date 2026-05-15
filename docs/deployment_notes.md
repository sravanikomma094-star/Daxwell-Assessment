# Deployment Notes

## Airflow

Use an Airflow DAG with these tasks:

1. Land source files into S3.
2. Run schema and contract validation.
3. Submit PySpark transformation jobs.
4. Publish curated KPI and feature tables.
5. Refresh dashboard extracts and alert on quality failures.

## EMR And EKS

- EMR is a strong fit for scheduled PySpark batch jobs over large historical datasets.
- EKS is a strong fit for containerized APIs, dashboard services, and long-running streaming consumers.

## Kafka And Flink

- Kafka can ingest order, shipment, inventory, and support events.
- Flink can compute near-real-time operational KPIs such as late shipment rate, stockout risk, and anomaly alerts.

## Performance Optimization

- Partition analytical tables by `month`.
- Cluster common query paths by `region`, `customer_id`, and `sku`.
- Pre-aggregate KPI marts for dashboard speed.
- Keep feature-store tables append-only with reproducible snapshot dates.
