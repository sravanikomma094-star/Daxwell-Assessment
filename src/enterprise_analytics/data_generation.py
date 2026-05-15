from __future__ import annotations

from datetime import date
import json
import random

import pandas as pd


REGIONS = ["West", "East", "Central", "South"]
SKUS = [f"SKU-{i:03d}" for i in range(1, 21)]
CUSTOMERS = [f"CUST-{i:04d}" for i in range(1, 81)]
SUPPLIERS = [f"SUP-{i:03d}" for i in range(1, 9)]


def _month_starts(months: int) -> pd.DatetimeIndex:
    end = pd.Timestamp(date.today().replace(day=1))
    return pd.date_range(end=end, periods=months, freq="MS")


def build_synthetic_enterprise_data(seed: int = 42, months: int = 12) -> dict[str, pd.DataFrame]:
    """Create consistent finance, supply-chain, and operations datasets."""
    rng = random.Random(seed)
    month_starts = _month_starts(months)

    supplier_map = {sku: rng.choice(SUPPLIERS) for sku in SKUS}
    orders = []
    shipments = []
    support_events = []
    order_num = 1

    for month in month_starts:
        for _ in range(rng.randint(45, 65)):
            sku = rng.choice(SKUS)
            quantity = rng.randint(1, 12)
            unit_price = round(rng.uniform(18, 260), 2)
            discount = round(rng.choice([0, 0.03, 0.05, 0.08, 0.12, 0.15]), 2)
            order_date = month + pd.Timedelta(days=rng.randint(0, 26))
            order_id = f"ORD-{order_num:06d}"
            customer_id = rng.choice(CUSTOMERS)
            region = rng.choice(REGIONS)
            promised_days = rng.choice([2, 3, 5, 7])
            delay = rng.choice([-1, 0, 0, 1, 2, 4, 7])
            delivered_date = order_date + pd.Timedelta(days=max(1, promised_days + delay))

            orders.append(
                {
                    "order_id": order_id,
                    "order_date": order_date.date().isoformat(),
                    "customer_id": customer_id,
                    "sku": sku,
                    "region": region,
                    "supplier_id": supplier_map[sku],
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "discount_pct": discount,
                }
            )
            shipments.append(
                {
                    "shipment_id": f"SHP-{order_num:06d}",
                    "order_id": order_id,
                    "promised_date": (order_date + pd.Timedelta(days=promised_days)).date().isoformat(),
                    "delivered_date": delivered_date.date().isoformat(),
                    "carrier": rng.choice(["DHL", "FedEx", "UPS", "Regional Express"]),
                    "freight_cost": round(quantity * rng.uniform(2.5, 9.5), 2),
                }
            )
            if rng.random() < 0.18:
                support_events.append(
                    {
                        "event_id": f"CASE-{order_num:06d}",
                        "order_id": order_id,
                        "customer_id": customer_id,
                        "event_date": (delivered_date + pd.Timedelta(days=rng.randint(0, 10))).date().isoformat(),
                        "issue_type": rng.choice(["late_delivery", "invoice_question", "damaged_item", "return_request"]),
                        "resolution_hours": rng.randint(2, 96),
                    }
                )
            order_num += 1

    orders_df = pd.DataFrame(orders)
    shipments_df = pd.DataFrame(shipments)

    finance_actuals = (
        orders_df.assign(
            month=lambda df: pd.to_datetime(df["order_date"]).dt.to_period("M").astype(str),
            gross_revenue=lambda df: df["quantity"] * df["unit_price"],
            net_revenue=lambda df: df["quantity"] * df["unit_price"] * (1 - df["discount_pct"]),
        )
        .groupby(["month", "region"], as_index=False)
        .agg(gross_revenue=("gross_revenue", "sum"), net_revenue=("net_revenue", "sum"))
    )
    finance_actuals["operating_cost"] = (finance_actuals["net_revenue"] * 0.62).round(2)
    finance_actuals["gross_revenue"] = finance_actuals["gross_revenue"].round(2)
    finance_actuals["net_revenue"] = finance_actuals["net_revenue"].round(2)

    finance_plan = finance_actuals[["month", "region"]].copy()
    finance_plan["planned_revenue"] = (
        finance_actuals["net_revenue"] * [rng.uniform(0.9, 1.12) for _ in range(len(finance_actuals))]
    ).round(2)
    finance_plan["planned_margin_pct"] = [round(rng.uniform(0.26, 0.42), 3) for _ in range(len(finance_plan))]

    inventory = []
    for month in month_starts:
        for sku in SKUS:
            on_hand = rng.randint(20, 400)
            reorder_point = rng.randint(30, 120)
            inventory.append(
                {
                    "month": month.strftime("%Y-%m"),
                    "sku": sku,
                    "supplier_id": supplier_map[sku],
                    "warehouse": rng.choice(["PHX", "ATL", "ORD", "RNO"]),
                    "on_hand_units": on_hand,
                    "reorder_point": reorder_point,
                    "stockout_flag": int(on_hand < reorder_point),
                }
            )

    supplier_contracts = []
    for supplier in SUPPLIERS:
        terms = {
            "payment_terms_days": rng.choice([30, 45, 60, 75]),
            "service_level_pct": round(rng.uniform(0.91, 0.99), 3),
            "rebate_pct": round(rng.uniform(0.01, 0.06), 3),
        }
        supplier_contracts.append(
            {
                "supplier_id": supplier,
                "supplier_name": f"Supplier {supplier[-3:]}",
                "category": rng.choice(["Packaging", "Components", "Finished Goods", "Logistics"]),
                "contract_terms": terms,
                "contract_terms_json": json.dumps(terms),
            }
        )

    return {
        "orders": orders_df,
        "shipments": shipments_df,
        "finance_actuals": finance_actuals,
        "finance_plan": finance_plan,
        "inventory": pd.DataFrame(inventory),
        "supplier_contracts": pd.DataFrame(supplier_contracts),
        "support_events": pd.DataFrame(support_events),
    }
