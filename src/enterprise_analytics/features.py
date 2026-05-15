from __future__ import annotations

import pandas as pd


def build_feature_store(
    orders: pd.DataFrame,
    shipments: pd.DataFrame,
    inventory: pd.DataFrame,
    support_events: pd.DataFrame,
) -> pd.DataFrame:
    """Create customer-month features suitable for forecasting or ML models."""
    orders_enriched = orders.copy()
    orders_enriched["month"] = pd.to_datetime(orders_enriched["order_date"]).dt.to_period("M").astype(str)
    orders_enriched["net_revenue"] = (
        orders_enriched["quantity"] * orders_enriched["unit_price"] * (1 - orders_enriched["discount_pct"])
    )

    shipment_delays = shipments.copy()
    shipment_delays["promised_date"] = pd.to_datetime(shipment_delays["promised_date"])
    shipment_delays["delivered_date"] = pd.to_datetime(shipment_delays["delivered_date"])
    shipment_delays["delivery_delay_days"] = (
        shipment_delays["delivered_date"] - shipment_delays["promised_date"]
    ).dt.days.clip(lower=0)

    orders_with_shipments = orders_enriched.merge(
        shipment_delays[["order_id", "delivery_delay_days"]], on="order_id", how="left"
    )
    base = (
        orders_with_shipments.groupby(["customer_id", "month"], as_index=False)
        .agg(
            order_count_90d=("order_id", "count"),
            net_revenue_90d=("net_revenue", "sum"),
            avg_delivery_delay_days=("delivery_delay_days", "mean"),
        )
        .round({"net_revenue_90d": 2, "avg_delivery_delay_days": 2})
    )

    support = support_events.copy()
    if support.empty:
        support_counts = base[["customer_id", "month"]].assign(support_ticket_count_90d=0)
    else:
        support["month"] = pd.to_datetime(support["event_date"]).dt.to_period("M").astype(str)
        support_counts = (
            support.groupby(["customer_id", "month"], as_index=False)
            .agg(support_ticket_count_90d=("event_id", "count"))
        )

    inv_risk = inventory.groupby("month", as_index=False).agg(stockout_risk_score=("stockout_flag", "mean"))
    features = base.merge(support_counts, on=["customer_id", "month"], how="left").merge(inv_risk, on="month", how="left")
    features["support_ticket_count_90d"] = features["support_ticket_count_90d"].fillna(0).astype(int)
    features["stockout_risk_score"] = features["stockout_risk_score"].fillna(0).round(3)
    return features.sort_values(["month", "customer_id"]).reset_index(drop=True)
