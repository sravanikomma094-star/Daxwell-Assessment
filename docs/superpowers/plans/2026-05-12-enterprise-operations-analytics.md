# Enterprise Operations Analytics Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a complete Data Analyst portfolio project covering automated pipelines, SQL/Python/PySpark-style transformations, KPI reporting, governance, forecasting, dashboards, and ML-ready feature preparation.

**Architecture:** The project uses a local lakehouse-style flow: synthetic raw enterprise data is generated into `data/raw`, transformed into staged and curated CSV datasets, validated with reusable quality checks, queried through SQL examples, and visualized through a Streamlit dashboard. Spark, Airflow, Kafka/Flink, EMR, and EKS are documented as deployment paths while the local project remains easy to run.

**Tech Stack:** Python 3.12, Pandas, optional PySpark/Streamlit, SQL, built-in `unittest`, CSV/JSON data assets, Markdown documentation.

---

### Task 1: Data Contracts And Tests

**Files:**
- Create: `tests/test_analytics_pipeline.py`
- Create: `src/enterprise_analytics/__init__.py`
- Create: `src/enterprise_analytics/data_generation.py`
- Create: `src/enterprise_analytics/quality.py`
- Create: `src/enterprise_analytics/pipeline.py`
- Create: `src/enterprise_analytics/features.py`

- [x] Write failing tests for synthetic data shape, data quality, KPI aggregation, and feature store columns.
- [x] Run `python -m unittest discover -s tests -v` and verify missing modules/functions fail.
- [x] Implement the minimal modules needed to pass the tests.
- [x] Re-run `python -m unittest discover -s tests -v`.

### Task 2: Project Assets

**Files:**
- Create: `README.md`
- Create: `requirements.txt`
- Create: `pyproject.toml`
- Create: `.gitignore`
- Create: `sql/*.sql`
- Create: `docs/*.md`
- Create: `scripts/run_pipeline.py`
- Create: `dashboard/streamlit_app.py`
- Create: `notebooks/*.md`

- [x] Add clear setup, run, and interview walkthrough instructions.
- [x] Add SQL models for KPI reporting, validation, and feature store extracts.
- [x] Add governance, architecture, deployment, and KPI framework docs.
- [x] Add a 5-minute presentation script.

### Task 3: Verification

- [x] Run unit tests with `python -m unittest discover -s tests -v`.
- [x] Run the pipeline script to generate raw, staged, curated, and feature-store data.
- [x] Run a syntax compile check with `python -m compileall src scripts dashboard`.
