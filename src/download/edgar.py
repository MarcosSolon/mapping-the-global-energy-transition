"""Automated acquisition for the approved EDGAR GHG emissions workbook."""

from __future__ import annotations

import argparse
from pathlib import Path

from src.configuration import paths, settings
from src.download.base import DownloadResult, completed_download_result
from src.utilities.files import utc_date_stamp, write_bytes
from src.utilities.http import request_bytes


MANUAL_DOWNLOAD_INSTRUCTIONS = """\
EDGAR automated acquisition failed.

Official URL:
https://edgar.jrc.ec.europa.eu/report_2025

Exact navigation:
1. Open the official EDGAR 2025 report page.
2. Go to the Data Download section.
3. Download the dataset named "EDGAR GHG emissions".
4. Do not download the separate "IEA-EDGAR fossil CO2 emissions" workbook for the core build.
5. Save the file in data/raw/edgar/.

Exact expected file:
edgar_ghg_emissions_all_countries_1970_2024_<YYYYMMDD>.xlsx

Approximate size:
4-6 MB.
"""


def download_edgar_ghg(
    destination_dir: Path = paths.RAW_SOURCE_DIRS["edgar"],
) -> DownloadResult:
    """Download the approved EDGAR GHG emissions XLSX workbook."""
    paths.ensure_required_directories()
    destination = (
        destination_dir
        / f"edgar_ghg_emissions_all_countries_1970_2024_{utc_date_stamp()}.xlsx"
    )
    payload = request_bytes(settings.EDGAR_GHG_XLSX_URL)
    write_bytes(destination, payload)
    return completed_download_result(
        source="EDGAR",
        dataset="EDGAR GHG emissions",
        destination=destination,
        source_url=settings.EDGAR_GHG_XLSX_URL,
        access_method="Official EDGAR XLSX download",
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Download approved EDGAR GHG workbook.")
    return parser.parse_args()


def main() -> int:
    parse_args()
    result = download_edgar_ghg()
    print(f"Downloaded {result.dataset}: {result.destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
