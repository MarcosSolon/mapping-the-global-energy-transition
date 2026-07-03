"""Generic U.S. EIA Open Data API acquisition.

EIA API routes and facets vary by dataset. This module intentionally provides a
route-based downloader so the final project can add specific EIA International
Energy queries without rewriting acquisition logic.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Any

from src.configuration import paths, settings
from src.download.base import DownloadResult, completed_download_result
from src.utilities.files import slugify, utc_date_stamp, write_bytes, write_json
from src.utilities.http import request_bytes, request_json


EIA_API_KEY_ENV_VAR = "EIA_API_KEY"


def parse_key_value(values: list[str] | None) -> dict[str, str]:
    """Parse repeated key=value CLI options into a dictionary."""
    parsed: dict[str, str] = {}
    for value in values or []:
        if "=" not in value:
            raise ValueError(f"Expected key=value but received: {value}")
        key, item = value.split("=", 1)
        parsed[key.strip()] = item.strip()
    return parsed


def build_eia_params(
    api_key: str | None,
    frequency: str | None,
    data_columns: list[str] | None,
    facets: dict[str, str] | None,
    start: str | None,
    end: str | None,
    sort: str | None,
    length: int,
    offset: int,
) -> dict[str, Any]:
    """Build EIA API query parameters."""
    params: dict[str, Any] = {"length": length, "offset": offset}
    if api_key:
        params["api_key"] = api_key
    if frequency:
        params["frequency"] = frequency
    if data_columns:
        params["data[]"] = data_columns
    if start:
        params["start"] = start
    if end:
        params["end"] = end
    if sort:
        params["sort[0][column]"] = sort
        params["sort[0][direction]"] = "asc"
    for key, value in (facets or {}).items():
        params[f"facets[{key}][]"] = value
    return params


def download_eia_route(
    route: str,
    output_name: str | None = None,
    frequency: str | None = None,
    data_columns: list[str] | None = None,
    facets: dict[str, str] | None = None,
    start: str | None = None,
    end: str | None = None,
    sort: str | None = "period",
    api_key: str | None = None,
    page_size: int = 5000,
    destination_dir: Path = paths.RAW_SOURCE_DIRS["eia"],
) -> DownloadResult:
    """Download a route from the EIA API, following pagination when available."""
    paths.ensure_required_directories()
    clean_route = route.strip("/")
    endpoint = f"{settings.EIA_API_BASE_URL}/{clean_route}/data/"
    api_key = api_key or os.getenv(EIA_API_KEY_ENV_VAR)

    offset = 0
    all_rows: list[dict[str, Any]] = []
    first_payload: dict[str, Any] | None = None

    while True:
        params = build_eia_params(
            api_key=api_key,
            frequency=frequency,
            data_columns=data_columns,
            facets=facets,
            start=start,
            end=end,
            sort=sort,
            length=page_size,
            offset=offset,
        )
        payload = request_json(endpoint, params=params)
        if first_payload is None:
            first_payload = payload

        response = payload.get("response", {}) if isinstance(payload, dict) else {}
        rows = response.get("data", [])
        if not isinstance(rows, list):
            raise ValueError("EIA response did not contain response.data as a list.")
        all_rows.extend(rows)

        total_raw = response.get("total", len(all_rows))
        total = int(total_raw) if str(total_raw).isdigit() else len(all_rows)
        if not rows or len(all_rows) >= total:
            break
        offset += page_size

    final_payload = dict(first_payload or {})
    final_payload["response"] = dict(final_payload.get("response", {}))
    final_payload["response"]["data"] = all_rows
    final_payload["response"]["downloaded_rows"] = len(all_rows)

    output_slug = slugify(output_name or clean_route.replace("/", "_"))
    destination = destination_dir / f"eia_{output_slug}_{utc_date_stamp()}.json"
    write_json(destination, final_payload)
    return completed_download_result(
        source="U.S. EIA",
        dataset=clean_route,
        destination=destination,
        source_url=endpoint,
        access_method="EIA Open Data API JSON",
        records=len(all_rows),
    )


def download_eia_international_bulk(
    destination_dir: Path = paths.RAW_SOURCE_DIRS["eia"],
) -> DownloadResult:
    """Download the approved EIA International Energy bulk ZIP."""
    paths.ensure_required_directories()
    destination = destination_dir / f"eia_international_energy_bulk_{utc_date_stamp()}.zip"
    payload = request_bytes(settings.EIA_INTERNATIONAL_BULK_ZIP_URL)
    write_bytes(destination, payload)
    return completed_download_result(
        source="U.S. EIA",
        dataset="International energy bulk ZIP",
        destination=destination,
        source_url=settings.EIA_INTERNATIONAL_BULK_ZIP_URL,
        access_method="EIA Open Data API bulk ZIP",
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Download data from the EIA Open Data API.")
    parser.add_argument("--route", help="EIA API route, e.g. international.")
    parser.add_argument("--output-name", help="Stable output name without extension.")
    parser.add_argument("--frequency", help="EIA frequency parameter, e.g. annual.")
    parser.add_argument("--data", action="append", dest="data_columns", help="Data column.")
    parser.add_argument("--facet", action="append", help="Facet filter as key=value.")
    parser.add_argument("--start", help="Start period.")
    parser.add_argument("--end", help="End period.")
    parser.add_argument("--sort", default="period", help="Sort column.")
    parser.add_argument("--page-size", type=int, default=5000)
    parser.add_argument("--api-key", help="EIA API key. Defaults to EIA_API_KEY.")
    parser.add_argument(
        "--international-bulk",
        action="store_true",
        help="Download the approved EIA International Energy bulk ZIP.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.international_bulk:
        result = download_eia_international_bulk()
        print(f"Downloaded {result.dataset}: {result.destination}")
        return 0
    if not args.route:
        print("Use --international-bulk or provide --route for a route-based API download.")
        return 2
    result = download_eia_route(
        route=args.route,
        output_name=args.output_name,
        frequency=args.frequency,
        data_columns=args.data_columns,
        facets=parse_key_value(args.facet),
        start=args.start,
        end=args.end,
        sort=args.sort,
        api_key=args.api_key,
        page_size=args.page_size,
    )
    print(f"Downloaded {result.dataset} ({result.records} records): {result.destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
