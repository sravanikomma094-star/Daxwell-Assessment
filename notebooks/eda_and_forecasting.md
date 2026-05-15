# EDA And Forecasting Notebook Outline

This markdown notebook describes the analysis included in the project. It can be converted into a Jupyter notebook if needed.

## Exploratory Analysis

1. Load `data/curated/enterprise_kpis.csv`.
2. Compare net revenue by month and region.
3. Flag regions with negative plan variance.
4. Compare freight cost as a share of revenue.
5. Identify months with low on-time delivery.

## Forecasting Approach

Use the monthly KPI table to forecast net revenue:

- Baseline: trailing three-month average.
- Business adjustment: include plan variance and delivery performance.
- Evaluation: compare forecast error by region.

## Anomaly Detection Approach

Flag operational anomalies when:

- `plan_variance_pct < -0.10`
- `on_time_delivery_rate < 0.85`
- `freight_pct_of_revenue > rolling_mean + 2 * rolling_std`

## Business Narrative

The analysis links revenue misses to operational drivers. For example, a region with negative plan variance and worsening delivery rates may need supplier escalation, carrier review, or inventory rebalance before the next planning cycle.
