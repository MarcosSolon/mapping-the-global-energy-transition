"""Create empty metadata templates with approved schemas."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from src.configuration import paths


TEMPLATES: dict[Path, list[str]] = {
    paths.METADATA_DIR / "extraction_log" / "download_log.csv": [
        "download_id",
        "source",
        "dataset",
        "source_url",
        "access_method",
        "download_started_at_utc",
        "download_completed_at_utc",
        "status",
        "raw_file_path",
        "file_size_bytes",
        "checksum_sha256",
        "notes",
    ],
    paths.METADATA_DIR / "data_lineage" / "data_lineage.csv": [
        "lineage_id",
        "source_dataset",
        "source_file",
        "interim_file",
        "processed_file",
        "transformation_stage",
        "transformation_description",
        "created_at_utc",
        "owner",
        "notes",
    ],
    paths.METADATA_DIR / "variable_catalog" / "variable_catalog.csv": [
        "variable_name",
        "display_name",
        "definition",
        "category",
        "unit",
        "source",
        "source_variable_name",
        "transformation",
        "aggregation_rule",
        "missing_value_rule",
        "outlier_rule",
        "used_in_clustering",
        "used_in_dashboard",
        "used_in_storytelling",
        "model_scaling_required",
        "interpretation_note",
        "caveats",
    ],
    paths.INTERIM_DATA_DIR / "country_mapping" / "country_concordance_template.csv": [
        "iso3",
        "iso2",
        "country_name_standard",
        "world_bank_code",
        "world_bank_name",
        "irena_name",
        "edgar_name",
        "eia_code",
        "eia_name",
        "region",
        "income_group",
        "is_country",
        "include_model",
        "exclusion_reason",
        "mapping_status",
        "review_notes",
    ],
}


def write_template(path: Path, columns: list[str], overwrite: bool = False) -> bool:
    """Write a CSV header template. Return True if a file was written."""
    if path.exists() and not overwrite:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(columns)
    return True


def create_templates(overwrite: bool = False) -> list[Path]:
    """Create all metadata templates."""
    paths.ensure_required_directories()
    written: list[Path] = []
    for path, columns in TEMPLATES.items():
        if write_template(path, columns, overwrite=overwrite):
            written.append(path)
    return written


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create metadata CSV templates.")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing templates.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    written = create_templates(overwrite=args.overwrite)
    if written:
        for path in written:
            print(f"Created template: {path}")
    else:
        print("No templates created; all template files already exist.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

