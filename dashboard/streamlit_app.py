from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

DATA_ROOT = Path(__file__).resolve().parents[1] / "data"


@st.cache_data
def load_kpis() -> pd.DataFrame:
    path = DATA_ROOT / "curated" / "enterprise_kpis.csv"
    if not path.exists():
        st.error("Run `python scripts/run_pipeline.py` before launching the dashboard.")
        st.stop()
    return pd.read_csv(path)


@st.cache_data
def load_quality() -> pd.DataFrame:
    path = DATA_ROOT / "curated" / "data_quality_report.csv"
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


st.set_page_config(page_title="Enterprise Operations Analytics", layout="wide", initial_sidebar_state="expanded")

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2rem;
        max-width: 1280px;
    }
    [data-testid="stSidebar"] {
        background: #0f172a;
    }
    [data-testid="stSidebar"] * {
        color: #e5e7eb;
    }
    .hero {
        border: 1px solid #e5e7eb;
        border-radius: 10px;
        padding: 22px 24px;
        background: linear-gradient(135deg, #ffffff 0%, #eef6ff 48%, #f8fafc 100%);
        margin-bottom: 18px;
    }
    .hero h1 {
        font-size: 2.05rem;
        line-height: 1.15;
        margin: 0 0 8px 0;
        color: #111827;
    }
    .hero p {
        margin: 0;
        max-width: 900px;
        color: #475569;
        font-size: 1rem;
    }
    .metric-card {
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 14px 16px;
        background: #ffffff;
        min-height: 112px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.05);
    }
    .metric-card .label {
        color: #64748b;
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        font-weight: 700;
    }
    .metric-card .value {
        color: #0f172a;
        font-size: 1.8rem;
        font-weight: 760;
        margin-top: 8px;
    }
    .metric-card .delta {
        color: #475569;
        font-size: 0.86rem;
        margin-top: 6px;
    }
    .insight-box {
        border-left: 4px solid #2563eb;
        background: #f8fafc;
        padding: 13px 16px;
        border-radius: 6px;
        color: #334155;
        margin: 8px 0 18px;
    }
    div[data-testid="stDataFrame"] {
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        overflow: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <h1>Enterprise Operations Analytics</h1>
        <p>
            A trusted operating view for finance, supply chain, and operations teams.
            Track plan performance, margin, delivery reliability, freight efficiency, and data quality from one curated KPI layer.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

kpis = load_kpis()
quality = load_quality()

regions = sorted(kpis["region"].unique())
months = sorted(kpis["month"].unique())

st.sidebar.title("Dashboard Controls")
selected_regions = st.sidebar.multiselect("Regions", regions, default=regions)
selected_months = st.sidebar.slider(
    "Month Range",
    min_value=0,
    max_value=len(months) - 1,
    value=(0, len(months) - 1),
    format="",
)
start_month, end_month = months[selected_months[0]], months[selected_months[1]]
filtered = kpis[kpis["region"].isin(selected_regions)]
filtered = filtered[(filtered["month"] >= start_month) & (filtered["month"] <= end_month)]

if filtered.empty:
    st.warning("No data matches the selected filters. Expand the month range or select more regions.")
    st.stop()

total_revenue = filtered["net_revenue"].sum()
margin = (filtered["net_revenue"].sum() - filtered["operating_cost"].sum()) / filtered["net_revenue"].sum()
on_time = filtered["on_time_delivery_rate"].mean()
plan_variance = filtered["plan_variance_pct"].mean()
freight_efficiency = filtered["freight_pct_of_revenue"].mean()

prior_month = months[max(0, selected_months[1] - 1)]
current_month = end_month
current_revenue = filtered[filtered["month"] == current_month]["net_revenue"].sum()
prior_revenue = filtered[filtered["month"] == prior_month]["net_revenue"].sum()
revenue_delta = (current_revenue - prior_revenue) / prior_revenue if prior_revenue else 0

metric_cols = st.columns(4)
cards = [
    ("Net Revenue", f"${total_revenue:,.0f}", f"{revenue_delta:+.1%} vs prior month"),
    ("Gross Margin", f"{margin:.1%}", "Net revenue after operating cost"),
    ("On-Time Delivery", f"{on_time:.1%}", "Average shipment reliability"),
    ("Plan Variance", f"{plan_variance:+.1%}", f"Freight at {freight_efficiency:.1%} of revenue"),
]

for col, (label, value, delta) in zip(metric_cols, cards):
    col.markdown(
        f"""
        <div class="metric-card">
            <div class="label">{label}</div>
            <div class="value">{value}</div>
            <div class="delta">{delta}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

monthly = filtered.groupby("month", as_index=False).agg(
    net_revenue=("net_revenue", "sum"),
    planned_revenue=("planned_revenue", "sum"),
    plan_variance_pct=("plan_variance_pct", "mean"),
    on_time_delivery_rate=("on_time_delivery_rate", "mean"),
)

left, right = st.columns([1.45, 1])
with left:
    st.subheader("Actual vs Planned Revenue")
    revenue_chart = monthly.set_index("month")[["net_revenue", "planned_revenue"]]
    revenue_chart = revenue_chart.rename(
        columns={"net_revenue": "Actual Net Revenue", "planned_revenue": "Planned Revenue"}
    )
    st.line_chart(revenue_chart, height=330)

with right:
    st.subheader("Planning Signal")
    signal = "above plan" if plan_variance >= 0 else "below plan"
    reliability = "healthy" if on_time >= 0.9 else "needs attention"
    st.markdown(
        f"""
        <div class="insight-box">
            Revenue is <strong>{signal}</strong> on average for the selected scope.
            Delivery reliability is <strong>{reliability}</strong>, and freight cost is running at
            <strong>{freight_efficiency:.1%}</strong> of revenue.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.bar_chart(monthly.set_index("month")[["plan_variance_pct"]], height=205)

st.subheader("Operational Performance by Region")
region_view = filtered.groupby("region", as_index=False).agg(
    net_revenue=("net_revenue", "sum"),
    gross_margin_pct=("gross_margin_pct", "mean"),
    on_time_delivery_rate=("on_time_delivery_rate", "mean"),
    freight_pct_of_revenue=("freight_pct_of_revenue", "mean"),
    plan_variance_pct=("plan_variance_pct", "mean"),
)
region_view = region_view.sort_values("net_revenue", ascending=False)

region_left, region_right = st.columns([1, 1])
with region_left:
    st.bar_chart(region_view.set_index("region")[["net_revenue"]], height=280)

with region_right:
    st.dataframe(
        region_view.style.format(
            {
                "net_revenue": "${:,.0f}",
                "gross_margin_pct": "{:.1%}",
                "on_time_delivery_rate": "{:.1%}",
                "freight_pct_of_revenue": "{:.1%}",
                "plan_variance_pct": "{:+.1%}",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

quality_col, narrative_col = st.columns([1, 1])
with quality_col:
    st.subheader("Data Quality Gates")
    if quality.empty:
        st.info("No quality report found.")
    else:
        passed = int(quality["passed"].sum())
        total = len(quality)
        st.progress(passed / total, text=f"{passed} of {total} checks passed")
        st.dataframe(quality, use_container_width=True, hide_index=True)

with narrative_col:
    st.subheader("Analyst Narrative")
    weakest_region = region_view.sort_values(["plan_variance_pct", "on_time_delivery_rate"]).iloc[0]["region"]
    st.markdown(
        f"""
        The dashboard connects finance, supply chain, and operations KPIs into one operating view.
        For the selected scope, leaders should review **{weakest_region}** first because it has the weakest operating signal among the selected regions.

        Recommended next steps:

        - Validate supplier and carrier performance for low-delivery months.
        - Compare revenue misses against freight and inventory pressure.
        - Use the customer feature store to prepare forecasting or churn-risk analysis.
        """
    )
