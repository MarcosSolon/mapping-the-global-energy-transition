"""Validation checks for the processed master analytical dataset."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from src.configuration import paths


LOCAL_DEPS = paths.PROJECT_ROOT / "work" / "python_deps"
if LOCAL_DEPS.exists() and str(LOCAL_DEPS) not in sys.path:
    sys.path.insert(0, str(LOCAL_DEPS))


MASTER_CSV = paths.PROCESSED_DATA_DIR / "master_dataset.csv"
MASTER_PARQUET = paths.PROCESSED_DATA_DIR / "master_dataset.parquet"
EXPECTED_YEARS = set(range(2015, 2025))
EXPECTED_ANCHOR_YEAR = 2023
MIN_EXPECTED_COUNTRIES = 180


def validate_master_dataset() -> list[str]:
    """Return validation failure messages. Empty list means pass."""
    failures: list[str] = []
    if not MASTER_CSV.exists():
        failures.append(f"Missing CSV: {MASTER_CSV}")
        return failures
    if not MASTER_PARQUET.exists():
        failures.append(f"Missing Parquet: {MASTER_PARQUET}")
        return failures

    csv_frame = pd.read_csv(MASTER_CSV)
    try:
        import pyarrow.parquet as pq
    except ImportError as exc:
        failures.append(f"Cannot validate Parquet because pyarrow is unavailable: {exc}")
        return failures
    parquet_table = pq.read_table(MASTER_PARQUET)
    parquet_shape = (parquet_table.num_rows, parquet_table.num_columns)

    if csv_frame.shape != parquet_shape:
        failures.append(f"CSV and Parquet shapes differ: {csv_frame.shape} vs {parquet_shape}")
    if len(csv_frame.columns) != len(set(csv_frame.columns)):
        failures.append("CSV contains duplicated variable names.")
    if csv_frame.duplicated(["iso3", "year"]).any():
        failures.append("Duplicated iso3-year records found.")
    if not csv_frame["iso3"].astype(str).str.match(r"^[A-Z]{3}$").all():
        failures.append("Invalid ISO-3 codes found.")
    if set(csv_frame["year"].dropna().astype(int)) != EXPECTED_YEARS:
        failures.append(f"Unexpected year coverage: {sorted(csv_frame['year'].dropna().unique())}")
    if csv_frame["iso3"].nunique() < MIN_EXPECTED_COUNTRIES:
        failures.append(f"Country count below threshold: {csv_frame['iso3'].nunique()}")
    anchor_rows = csv_frame[csv_frame["year"].eq(EXPECTED_ANCHOR_YEAR)]
    if len(anchor_rows) != csv_frame["iso3"].nunique():
        failures.append("Anchor year does not contain exactly one row per country.")
    if "is_analytical_anchor_year" not in csv_frame.columns:
        failures.append("Missing analytical anchor flag.")
    else:
        anchor_flag_count = int(csv_frame["is_analytical_anchor_year"].astype(bool).sum())
        if anchor_flag_count != csv_frame["iso3"].nunique():
            failures.append("Analytical anchor flag count does not match country count.")
    return failures


def main() -> int:
    failures = validate_master_dataset()
    if failures:
        for failure in failures:
            print(f"[FAIL] {failure}")
        print(f"Master dataset validation failed with {len(failures)} issue(s).")
        return 1
    print("Master dataset validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
