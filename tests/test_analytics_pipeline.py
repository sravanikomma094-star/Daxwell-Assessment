import tempfile
import unittest
from pathlib import Path

import pandas as pd

from enterprise_analytics.data_generation import build_synthetic_enterprise_data
from enterprise_analytics.features import build_feature_store
from enterprise_analytics.pipeline import run_local_pipeline
from enterprise_analytics.quality import validate_orders, validate_supplier_contracts


class AnalyticsPipelineTests(unittest.TestCase):
    def test_synthetic_data_contains_required_domains(self):
        datasets = build_synthetic_enterprise_data(seed=7, months=4)

        self.assertEqual(
            {
                "orders",
                "shipments",
                "finance_actuals",
                "finance_plan",
                "inventory",
                "supplier_contracts",
                "support_events",
            },
            set(datasets),
        )
        self.assertGreaterEqual(len(datasets["orders"]), 100)
        self.assertIn("contract_terms", datasets["supplier_contracts"].columns)

    def test_quality_checks_find_invalid_orders_and_contracts(self):
        orders = pd.DataFrame(
            [
                {"order_id": "O-1", "order_date": "2026-01-01", "customer_id": "C-1", "sku": "SKU-1", "region": "West", "quantity": 2, "unit_price": 10.0, "discount_pct": 0.1},
                {"order_id": "O-2", "order_date": "2026-01-02", "customer_id": "C-2", "sku": "SKU-2", "region": "East", "quantity": -1, "unit_price": 15.0, "discount_pct": 1.4},
            ]
        )
        contracts = pd.DataFrame(
            [
                {"supplier_id": "S-1", "contract_terms": {"payment_terms_days": 45, "service_level_pct": 0.96}},
                {"supplier_id": "S-2", "contract_terms": {"payment_terms_days": 120, "service_level_pct": 1.2}},
            ]
        )

        order_report = validate_orders(orders)
        contract_report = validate_supplier_contracts(contracts)

        self.assertFalse(order_report.passed)
        self.assertIn("quantity_positive", order_report.failed_checks)
        self.assertIn("discount_between_0_and_1", order_report.failed_checks)
        self.assertFalse(contract_report.passed)
        self.assertIn("payment_terms_within_policy", contract_report.failed_checks)
        self.assertIn("service_level_between_0_and_1", contract_report.failed_checks)

    def test_pipeline_builds_curated_kpis(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = run_local_pipeline(Path(tmp), seed=11, months=3)

            self.assertTrue(output.kpi_path.exists())
            kpis = pd.read_csv(output.kpi_path)
            self.assertIn("gross_revenue", kpis.columns)
            self.assertIn("on_time_delivery_rate", kpis.columns)
            self.assertIn("plan_variance_pct", kpis.columns)
            self.assertGreater(len(kpis), 0)
            self.assertTrue((kpis["gross_revenue"] >= 0).all())

    def test_feature_store_has_ml_ready_columns(self):
        datasets = build_synthetic_enterprise_data(seed=13, months=3)
        features = build_feature_store(
            datasets["orders"],
            datasets["shipments"],
            datasets["inventory"],
            datasets["support_events"],
        )

        expected_columns = {
            "customer_id",
            "month",
            "order_count_90d",
            "net_revenue_90d",
            "avg_delivery_delay_days",
            "support_ticket_count_90d",
            "stockout_risk_score",
        }
        self.assertTrue(expected_columns.issubset(features.columns))
        self.assertFalse(features[list(expected_columns)].isna().any().any())


if __name__ == "__main__":
    unittest.main()
