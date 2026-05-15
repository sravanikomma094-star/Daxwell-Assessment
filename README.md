# Enterprise Operations Analytics Platform

This project is an end-to-end Data Analyst portfolio project built from the provided role requirements. It demonstrates SQL, Python, Pandas, PySpark-style analytical design, ETL modeling, validation, KPI governance, dashboarding, exploratory analysis, and ML-ready feature preparation.

## Business Scenario

The project simulates an enterprise company that needs one trusted analytics layer across finance, supply chain, and operations. It creates synthetic source data, validates quality, builds KPI tables, prepares a feature store, and visualizes performance in a dashboard.

## What This Covers

- Automated data pipeline from raw data to curated outputs.
- SQL models for KPIs, quality checks, and feature-store extraction.
- Python and Pandas transformations with PySpark migration guidance.
- Data validation, cleansing, and contract checks.
- Finance, supply chain, and operations KPI framework.
- Exploratory analysis and forecasting/anomaly-detection outlines.
- Dashboard for business planning and performance tracking.
- Feature-store dataset for Data Science and ML workflows.
- Deployment notes for Airflow, EMR, EKS, Kafka, and Flink.
- A 5-minute interview presentation script.

## Project Structure

```text
.
├── dashboard/                  # Streamlit dashboard
├── data/                       # Generated raw, staged, curated, and feature-store data
├── docs/                       # Architecture, governance, KPI framework, script
├── notebooks/                  # EDA, forecasting, and PySpark workflow outlines
├── scripts/                    # Local pipeline runner
├── sql/                        # Warehouse-style SQL models
├── src/enterprise_analytics/   # Python pipeline package
└── tests/                      # Unit tests
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

If you only want to run the pipeline and tests, `pandas` is the only required package. Streamlit is needed for the dashboard.

## Run The Pipeline

```bash
$env:PYTHONPATH="src"
python scripts/run_pipeline.py
```

Generated outputs:

- `data/raw/*.csv`
- `data/staged/*.csv`
- `data/curated/enterprise_kpis.csv`
- `data/curated/data_quality_report.csv`
- `data/feature_store/customer_month_features.csv`

## Run Tests

```bash
$env:PYTHONPATH="src"
python -m unittest discover -s tests -v
```

## Run Dashboard

```bash
$env:PYTHONPATH="src"
streamlit run dashboard/streamlit_app.py
```

## Key Files To Review

- `src/enterprise_analytics/pipeline.py`: local ETL pipeline and KPI build.
- `src/enterprise_analytics/quality.py`: data quality and contract validation.
- `src/enterprise_analytics/features.py`: ML-ready customer feature store.
- `sql/01_curated_kpi_model.sql`: analytical KPI model.
- `docs/kpi_framework.md`: shared business definitions.
- `docs/five_minute_script.md`: interview-ready project explanation.

## Suggested Interview Talking Points

1. I built a complete data flow, not only a dashboard.
2. I connected finance, supply chain, and operations metrics through consistent KPI definitions.
3. I validated data contracts before publishing analytics outputs.
4. I included SQL and Python versions of the analytical logic.
5. I prepared a feature-store dataset to support Data Science teams.
6. I documented how the local project maps to Airflow, EMR, EKS, Kafka, and Flink.
