"""World Bank World Development Indicators acquisition.

This module downloads selected WDI indicators through the official World Bank
Indicators API. It stores raw JSON exactly as returned by the API.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable

from src.configuration import paths, settings
from src.download.base import DownloadResult, completed_download_result
from src.utilities.files import utc_date_stamp, write_json
from src.utilities.http import request_json


def indicator_endpoint(indicator: str) -> str:
    """Return the API endpoint for one WDI indicator."""
    return f"{settings.WORLD_BANK_API_BASE_URL}/country/all/indicator/{indicator}"


def country_metadata_endpoint() -> str:
    """Return the API endpoint for World Bank country metadata."""
    return f"{settings.WORLD_BANK_API_BASE_URL}/country"


def download_indicator(
    indicator: str,
    start_year: int = settings.DEFAULT_START_YEAR,
    end_year: int = settings.DEFAULT_END_YEAR,
    destination_dir: Path = paths.RAW_SOURCE_DIRS["world_bank"],
) -> DownloadResult:
    """Download one WDI indicator as raw JSON."""
    params = {
        "format": "json",
        "per_page": 20000,
        "date": f"{start_year}:{end_year}",
    }
    source_url = indicator_endpoint(indicator)
    payload = request_json(source_url, params=params)
    filename = (
        f"world_bank_wdi_{indicator.replace('.', '_').lower()}_"
        f"{start_year}_{end_year}_{utc_date_stamp()}.json"
    )
    destination = destination_dir / filename
    write_json(destination, payload)

    records = None
    if isinstance(payload, list) and len(payload) > 1 and isinstance(payload[1], list):
        records = len(payload[1])

    return completed_download_result(
        source="World Bank",
        dataset=f"WDI indicator {indicator}",
        destination=destination,
        source_url=source_url,
        access_method="World Bank Indicators API JSON",
        records=records,
    )


def download_country_metadata(
    destination_dir: Path = paths.RAW_SOURCE_DIRS["world_bank"],
) -> DownloadResult:
    """Download World Bank country metadata as raw JSON."""
    source_url = country_metadata_endpoint()
    payload = request_json(
        source_url,
        params={"format": "json", "per_page": 400},
    )
    destination = destination_dir / f"world_bank_country_metadata_{utc_date_stamp()}.json"
    write_json(destination, payload)

    records = None
    if isinstance(payload, list) and len(payload) > 1 and isinstance(payload[1], list):
        records = len(payload[1])

    return completed_download_result(
        source="World Bank",
        dataset="Country metadata",
        destination=destination,
        source_url=source_url,
        access_method="World Bank Countries API JSON",
        records=records,
    )


def download_selected_indicators(
    indicators: Iterable[str],
    start_year: int = settings.DEFAULT_START_YEAR,
    end_year: int = settings.DEFAULT_END_YEAR,
) -> list[DownloadResult]:
    """Download all selected WDI indicators."""
    paths.ensure_required_directories()
    return [
        download_indicator(indicator, start_year=start_year, end_year=end_year)
        for indicator in indicators
    ]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Download selected World Bank WDI data.")
    parser.add_argument("--start-year", type=int, default=settings.DEFAULT_START_YEAR)
    parser.add_argument("--end-year", type=int, default=settings.DEFAULT_END_YEAR)
    parser.add_argument(
        "--indicator",
        action="append",
        dest="indicators",
        help="WDI indicator code. Repeat to download multiple indicators.",
    )
    parser.add_argument(
        "--all-default-indicators",
        action="store_true",
        help="Download the default project WDI indicator set.",
    )
    parser.add_argument(
        "--include-country-metadata",
        action="store_true",
        help="Also download World Bank country metadata.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    selected_indicators = args.indicators or []
    if args.all_default_indicators:
        selected_indicators = list(settings.WORLD_BANK_INDICATORS)
    if not selected_indicators and not args.include_country_metadata:
        print("No World Bank download requested. Use --all-default-indicators or --indicator.")
        return 2

    results: list[DownloadResult] = []
    if selected_indicators:
        results.extend(
            download_selected_indicators(
                selected_indicators,
                start_year=args.start_year,
                end_year=args.end_year,
            )
        )
    if args.include_country_metadata:
        results.append(download_country_metadata())

    for result in results:
        record_text = f" ({result.records} records)" if result.records is not None else ""
        print(f"Downloaded {result.dataset}{record_text}: {result.destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
