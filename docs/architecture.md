# Architecture

This project models an enterprise analytics platform for finance, supply chain, and operations.

## Flow

1. `src/enterprise_analytics/data_generation.py` creates structured and semi-structured source datasets.
2. `src/enterprise_analytics/quality.py` validates contracts, ranges, uniqueness, and policy rules.
3. `src/enterprise_analytics/pipeline.py` writes raw, staged, curated, and feature-store CSV outputs.
4. `sql/` shows warehouse-ready transformations for KPI tables, validation checks, and feature extracts.
5. `dashboard/streamlit_app.py` reads curated outputs and presents decision-ready KPIs.

## Production Mapping

- Local CSV raw zone maps to S3 landing buckets.
- Pandas transformations map to PySpark jobs on EMR.
- `scripts/run_pipeline.py` maps to an Airflow DAG task chain.
- Streamlit maps to an internal analytics app or BI semantic layer.
- The feature store CSV maps to Feast, SageMaker Feature Store, or a warehouse feature mart.
