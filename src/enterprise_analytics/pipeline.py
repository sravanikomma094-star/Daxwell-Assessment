from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from enterprise_analytics.data_generation import build_synthetic_enterprise_data
from enterprise_analytics.features import build_feature_store
from enterprise_analytics.quality import validate_orders, validate_supplier_contracts


@dataclass(frozen=True)
class PipelineOutput:
    root: Path
    raw_dir: Path
    staged_dir: Path
    curated_dir: Path
    kpi_path: Path
    feature_store_path: Path
    quality_report_path: Path


def _write_datasets(datasets: dict[str, pd.DataFrame], directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    for name, frame in datasets.items():
        serializable = frame.copy()
        if "contract_terms" in serializable.columns:
            serializable = serializable.drop(columns=["contract_terms"])
        serializable.to_csv(directory / f"{name}.csv", index=False)


def _build_kpis(datasets: dict[str, pd.DataFrame]) -> pd.DataFrame:
    orders = datasets["orders"].copy()
    shipments = datasets["shipments"].copy()
    actuals = datasets["finance_actuals"].copy()
    plan = datasets["finance_plan"].copy()

    orders["month"] = pd.to_datetime(orders["order_date"]).dt.to_period("M").astype(str)
    orders["gross_revenue"] = orders["quantity"] * orders["unit_price"]
    orders["net_revenue"] = orders["gross_revenue"] * (1 - orders["discount_pct"])

    shipments["promised_date"] = pd.to_datetime(shipments["promised_date"])
    shipments["delivered_date"] = pd.to_datetime(shipments["delivered_date"])
    shipments["on_time"] = shipments["delivered_date"] <= shipments["promised_date"]

    order_ship = orders.merge(shipments[["order_id", "on_time", "freight_cost"]], on="order_id", how="left")
    ops = (
        order_ship.groupby(["month", "region"], as_index=False)
        .agg(
            orders=("order_id", "count"),
            units_sold=("quantity", "sum"),
            gross_revenue=("gross_revenue", "sum"),
            net_revenue=("net_revenue", "sum"),
            freight_cost=("freight_cost", "sum"),
            on_time_delivery_rate=("on_time", "mean"),
        )
    )

    kpis = ops.merge(actuals, on=["month", "region"], suffixes=("", "_finance")).merge(plan, on=["month", "region"])
    kpis["gross_margin_pct"] = ((kpis["net_revenue"] - kpis["operating_cost"]) / kpis["net_revenue"]).round(4)
    kpis["plan_variance_pct"] = ((kpis["net_revenue"] - kpis["planned_revenue"]) / kpis["planned_revenue"]).round(4)
    kpis["freight_pct_of_revenue"] = (kpis["freight_cost"] / kpis["net_revenue"]).round(4)
    numeric_cols = ["gross_revenue", "net_revenue", "freight_cost", "operating_cost"]
    kpis[numeric_cols] = kpis[numeric_cols].round(2)
    kpis["on_time_delivery_rate"] = kpis["on_time_delivery_rate"].round(4)
    return kpis.sort_values(["month", "region"]).reset_index(drop=True)


def run_local_pipeline(root: Path = Path("."), seed: int = 42, months: int = 12) -> PipelineOutput:
    data_root = root / "data"
    raw_dir = data_root / "raw"
    staged_dir = data_root / "staged"
    curated_dir = data_root / "curated"
    feature_dir = data_root / "feature_store"
    curated_dir.mkdir(parents=True, exist_ok=True)
    feature_dir.mkdir(parents=True, exist_ok=True)

    datasets = build_synthetic_enterprise_data(seed=seed, months=months)
    _write_datasets(datasets, raw_dir)

    staged = {name: frame.copy() for name, frame in datasets.items()}
    staged["orders"]["order_date"] = pd.to_datetime(staged["orders"]["order_date"]).dt.date.astype(str)
    _write_datasets(staged, staged_dir)

    quality = pd.concat(
        [
            validate_orders(datasets["orders"]).to_frame(),
            validate_supplier_contracts(datasets["supplier_contracts"]).to_frame(),
        ],
        ignore_index=True,
    )
    quality_report_path = curated_dir / "data_quality_report.csv"
    quality.to_csv(quality_report_path, index=False)

    kpis = _build_kpis(datasets)
    kpi_path = curated_dir / "enterprise_kpis.csv"
    kpis.to_csv(kpi_path, index=False)

    features = build_feature_store(
        datasets["orders"],
        datasets["shipments"],
        datasets["inventory"],
        datasets["support_events"],
    )
    feature_store_path = feature_dir / "customer_month_features.csv"
    features.to_csv(feature_store_path, index=False)

    return PipelineOutput(
        root=root,
        raw_dir=raw_dir,
        staged_dir=staged_dir,
        curated_dir=curated_dir,
        kpi_path=kpi_path,
        feature_store_path=feature_store_path,
        quality_report_path=quality_report_path,
    )
