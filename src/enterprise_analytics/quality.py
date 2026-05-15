from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import pandas as pd


@dataclass(frozen=True)
class QualityReport:
    dataset: str
    checks: dict[str, bool]

    @property
    def passed(self) -> bool:
        return all(self.checks.values())

    @property
    def failed_checks(self) -> list[str]:
        return [name for name, passed in self.checks.items() if not passed]

    def to_frame(self) -> pd.DataFrame:
        return pd.DataFrame(
            [{"dataset": self.dataset, "check_name": name, "passed": passed} for name, passed in self.checks.items()]
        )


def _run_checks(dataset: str, checks: dict[str, Callable[[], bool]]) -> QualityReport:
    return QualityReport(dataset=dataset, checks={name: bool(check()) for name, check in checks.items()})


def validate_orders(orders: pd.DataFrame) -> QualityReport:
    required = {"order_id", "order_date", "customer_id", "sku", "region", "quantity", "unit_price", "discount_pct"}
    return _run_checks(
        "orders",
        {
            "required_columns_present": lambda: required.issubset(orders.columns),
            "order_id_unique": lambda: orders["order_id"].is_unique,
            "quantity_positive": lambda: (orders["quantity"] > 0).all(),
            "unit_price_positive": lambda: (orders["unit_price"] > 0).all(),
            "discount_between_0_and_1": lambda: orders["discount_pct"].between(0, 1).all(),
            "order_date_parseable": lambda: pd.to_datetime(orders["order_date"], errors="coerce").notna().all(),
        },
    )


def validate_supplier_contracts(contracts: pd.DataFrame) -> QualityReport:
    def term(name: str) -> pd.Series:
        return contracts["contract_terms"].map(lambda item: item.get(name) if isinstance(item, dict) else None)

    return _run_checks(
        "supplier_contracts",
        {
            "supplier_id_unique": lambda: contracts["supplier_id"].is_unique,
            "contract_terms_present": lambda: contracts["contract_terms"].notna().all(),
            "payment_terms_within_policy": lambda: term("payment_terms_days").between(1, 90).all(),
            "service_level_between_0_and_1": lambda: term("service_level_pct").between(0, 1).all(),
        },
    )
