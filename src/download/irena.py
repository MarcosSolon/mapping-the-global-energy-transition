"""Automated IRENASTAT acquisition through the official PxWeb API."""

from __future__ import annotations

import argparse
from pathlib import Path
from urllib.parse import quote

from src.configuration import paths, settings
from src.download.base import DownloadResult, completed_download_result
from src.utilities.files import utc_date_stamp, write_bytes
from src.utilities.http import post_json_for_bytes, request_json


MANUAL_DOWNLOAD_INSTRUCTIONS = """\
IRENA automated acquisition failed.

Official URL:
https://www.irena.org/Data/Downloads/IRENASTAT

Exact navigation:
1. Open the IRENASTAT download page.
2. Open "IRENASTAT Online Data Query Tool".
3. Open "Power Capacity and Generation".
4. Download "Electricity capacity statistics by Country/area, Technology, Grid connection and Year".
5. Filters: all countries; renewable technology labels from Total renewable energy through Geothermal energy; all grid connections; years 2015-2024.
6. Download "Electricity generation statistics by Country/area, Technology, Data Type, Grid connection and Year".
7. Filters: all countries; renewable technology labels from Total renewable through Geothermal energy; Electricity Generation (GWh); all grid connections; years 2015-2023.
8. Save CSV files in data/raw/irena/.

Expected filenames:
irena_irenastat_capacity_country_technology_2015_2024_<YYYYMMDD>.csv
irena_irenastat_generation_country_technology_2015_2023_<YYYYMMDD>.csv

Approximate size:
1-10 MB per CSV.
"""


def table_url(table_name: str) -> str:
    """Return the official PxWeb API URL for one IRENASTAT table."""
    return (
        f"{settings.IRENA_PXWEB_BASE_URL}/"
        f"{quote(settings.IRENA_POWER_PATH)}/"
        f"{quote(table_name)}"
    )


def select_codes_from_labels(
    metadata: dict,
    dimension_code: str,
    target_labels: tuple[str, ...],
) -> list[str]:
    """Return PxWeb codes whose valueTexts match requested display labels."""
    normalized_targets = {label.lower() for label in target_labels}
    for variable in metadata.get("variables", []):
        if variable.get("code") == dimension_code:
            values = variable.get("values", [])
            labels = variable.get("valueTexts", [])
            return [
                code
                for code, label in zip(values, labels)
                if str(label).lower() in normalized_targets
            ]
    raise ValueError(f"Dimension not found in IRENA metadata: {dimension_code}")


def all_codes_for_dimension(metadata: dict, dimension_code: str) -> list[str]:
    """Return all PxWeb codes for a dimension."""
    for variable in metadata.get("variables", []):
        if variable.get("code") == dimension_code:
            return list(variable.get("values", []))
    raise ValueError(f"Dimension not found in IRENA metadata: {dimension_code}")


def year_codes(metadata: dict, required_years: tuple[str, ...]) -> list[str]:
    """Return PxWeb year codes for required display years."""
    selected = select_codes_from_labels(metadata, "Year", required_years)
    missing = set(required_years) - {
        str(label)
        for variable in metadata.get("variables", [])
        if variable.get("code") == "Year"
        for label in variable.get("valueTexts", [])
        if str(label) in required_years
    }
    if missing:
        raise ValueError(f"IRENA table is missing required years: {sorted(missing)}")
    return selected


def pxweb_csv_query(
    metadata: dict,
    technology_codes: tuple[str, ...],
    grid_codes: tuple[str, ...],
    required_years: tuple[str, ...],
    data_type_codes: tuple[str, ...] | None = None,
) -> dict:
    """Build a PxWeb CSV query for the approved IRENASTAT dimensions."""
    query = [
        {
            "code": "Country/area",
            "selection": {
                "filter": "item",
                "values": all_codes_for_dimension(metadata, "Country/area"),
            },
        },
        {
            "code": "Technology",
            "selection": {"filter": "item", "values": list(technology_codes)},
        },
    ]
    if data_type_codes is not None:
        query.append(
            {
                "code": "Data Type",
                "selection": {"filter": "item", "values": list(data_type_codes)},
            }
        )
    query.extend(
        [
            {
                "code": "Grid connection",
                "selection": {"filter": "item", "values": list(grid_codes)},
            },
            {
                "code": "Year",
                "selection": {"filter": "item", "values": year_codes(metadata, required_years)},
            },
        ]
    )
    return {"query": query, "response": {"format": "CSV"}}


def download_irena_capacity(
    destination_dir: Path = paths.RAW_SOURCE_DIRS["irena"],
) -> DownloadResult:
    """Download country-level renewable capacity from IRENASTAT."""
    paths.ensure_required_directories()
    url = table_url(settings.IRENA_CAPACITY_TABLE)
    metadata = request_json(url)
    payload = pxweb_csv_query(
        metadata=metadata,
        technology_codes=settings.IRENA_CAPACITY_RENEWABLE_TECH_CODES,
        grid_codes=tuple(all_codes_for_dimension(metadata, "Grid connection")),
        required_years=settings.IRENA_ACQUISITION_YEARS,
    )
    csv_bytes = post_json_for_bytes(url, payload)
    destination = (
        destination_dir
        / f"irena_irenastat_capacity_country_technology_2015_2024_{utc_date_stamp()}.csv"
    )
    write_bytes(destination, csv_bytes)
    return completed_download_result(
        source="IRENA",
        dataset="IRENASTAT electricity capacity by country technology grid year",
        destination=destination,
        source_url=url,
        access_method="IRENASTAT PxWeb API CSV",
        notes="Renewable technology codes 0-15; grid connection all available codes; years 2015-2024.",
    )


def download_irena_generation(
    destination_dir: Path = paths.RAW_SOURCE_DIRS["irena"],
) -> DownloadResult:
    """Download country-level renewable electricity generation from IRENASTAT."""
    paths.ensure_required_directories()
    url = table_url(settings.IRENA_GENERATION_TABLE)
    metadata = request_json(url)
    payload = pxweb_csv_query(
        metadata=metadata,
        technology_codes=settings.IRENA_GENERATION_RENEWABLE_TECH_CODES,
        grid_codes=tuple(all_codes_for_dimension(metadata, "Grid connection")),
        required_years=tuple(str(year) for year in range(settings.DEFAULT_START_YEAR, settings.DEFAULT_MODEL_ANCHOR_YEAR + 1)),
        data_type_codes=tuple(all_codes_for_dimension(metadata, "Data Type")),
    )
    csv_bytes = post_json_for_bytes(url, payload)
    destination = (
        destination_dir
        / f"irena_irenastat_generation_country_technology_2015_2023_{utc_date_stamp()}.csv"
    )
    write_bytes(destination, csv_bytes)
    return completed_download_result(
        source="IRENA",
        dataset="IRENASTAT electricity generation by country technology data type grid year",
        destination=destination,
        source_url=url,
        access_method="IRENASTAT PxWeb API CSV",
        notes="Renewable generation table currently provides years through 2023; renewable technology codes 0-12.",
    )


def download_irena_all() -> list[DownloadResult]:
    """Download all approved IRENASTAT raw datasets."""
    return [download_irena_capacity(), download_irena_generation()]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Download approved IRENASTAT datasets.")
    parser.add_argument("--capacity", action="store_true", help="Download capacity table only.")
    parser.add_argument("--generation", action="store_true", help="Download generation table only.")
    parser.add_argument("--all", action="store_true", help="Download all approved IRENASTAT tables.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    results: list[DownloadResult] = []
    if args.all or (not args.capacity and not args.generation):
        results = download_irena_all()
    else:
        if args.capacity:
            results.append(download_irena_capacity())
        if args.generation:
            results.append(download_irena_generation())
    for result in results:
        print(f"Downloaded {result.dataset}: {result.destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
