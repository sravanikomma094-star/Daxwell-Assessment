from __future__ import annotations

from pathlib import Path

from enterprise_analytics.pipeline import run_local_pipeline


if __name__ == "__main__":
    output = run_local_pipeline(Path("."), seed=42, months=12)
    print("Enterprise analytics pipeline complete")
    print(f"Raw data: {output.raw_dir}")
    print(f"Staged data: {output.staged_dir}")
    print(f"KPI table: {output.kpi_path}")
    print(f"Feature store: {output.feature_store_path}")
    print(f"Quality report: {output.quality_report_path}")
