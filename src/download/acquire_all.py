"""Acquire every approved official raw dataset and generate a report."""

from __future__ import annotations

import argparse
import traceback
from dataclasses import dataclass
from pathlib import Path

from src.configuration import paths, settings
from src.download.base import DownloadResult
from src.download.edgar import MANUAL_DOWNLOAD_INSTRUCTIONS, download_edgar_ghg
from src.download.eia import download_eia_international_bulk
from src.download.irena import MANUAL_DOWNLOAD_INSTRUCTIONS as IRENA_MANUAL_INSTRUCTIONS
from src.download.irena import download_irena_all
from src.download.world_bank import download_country_metadata, download_selected_indicators
from src.metadata.download_log import append_download_result, failed_download_result
from src.metadata.templates import create_templates
from src.utilities.files import utc_date_stamp, utc_timestamp
from src.validation.checks import run_all_checks
from src.validation.raw_datasets import (
    RawValidationResult,
    validate_csv_basic,
    validate_edgar_ghg,
    validate_eia_bulk,
    validate_world_bank_country_metadata,
    validate_world_bank_indicator,
)


@dataclass(frozen=True)
class SourceAcquisition:
    """Acquisition status for one source."""

    source: str
    status: str
    results: tuple[DownloadResult, ...]
    validations: tuple[RawValidationResult, ...]
    notes: str = ""
    manual_instructions: str = ""


def latest_file(directory: Path, pattern: str) -> Path | None:
    matches = sorted(directory.glob(pattern), key=lambda item: item.stat().st_mtime, reverse=True)
    return matches[0] if matches else None


def acquire_world_bank() -> SourceAcquisition:
    started = utc_timestamp()
    try:
        results = list(
            download_selected_indicators(
                settings.WORLD_BANK_INDICATORS,
                start_year=settings.DEFAULT_START_YEAR,
                end_year=settings.DEFAULT_END_YEAR,
            )
        )
        results.append(download_country_metadata())
        for result in results:
            append_download_result(result, started_at_utc=started)
        validations: list[RawValidationResult] = []
        expected_years = {str(year) for year in range(settings.DEFAULT_START_YEAR, settings.DEFAULT_END_YEAR + 1)}
        for indicator in settings.WORLD_BANK_INDICATORS:
            path = latest_file(
                paths.RAW_SOURCE_DIRS["world_bank"],
                f"world_bank_wdi_{indicator.replace('.', '_').lower()}_*_*.json",
            )
            if path:
                validations.append(validate_world_bank_indicator(path, indicator, expected_years))
        metadata_path = latest_file(paths.RAW_SOURCE_DIRS["world_bank"], "world_bank_country_metadata_*.json")
        if metadata_path:
            validations.append(validate_world_bank_country_metadata(metadata_path))
        status = "fully_automated" if all(item.status == "pass" for item in validations) else "acquisition_failed"
        return SourceAcquisition("World Bank", status, tuple(results), tuple(validations))
    except Exception as exc:
        failed = failed_download_result(
            "World Bank",
            "World Development Indicators / Countries API",
            settings.WORLD_BANK_API_BASE_URL,
            "Official API JSON",
            f"{type(exc).__name__}: {exc}",
        )
        append_download_result(failed, started_at_utc=started)
        return SourceAcquisition("World Bank", "acquisition_failed", (failed,), (), traceback.format_exc())


def acquire_irena() -> SourceAcquisition:
    started = utc_timestamp()
    try:
        results = download_irena_all()
        for result in results:
            append_download_result(result, started_at_utc=started)
        capacity_path = latest_file(paths.RAW_SOURCE_DIRS["irena"], "irena_irenastat_capacity_country_technology_*.csv")
        generation_path = latest_file(paths.RAW_SOURCE_DIRS["irena"], "irena_irenastat_generation_country_technology_*.csv")
        validations: list[RawValidationResult] = []
        if capacity_path:
            validations.append(
                validate_csv_basic(
                    capacity_path,
                    "IRENA",
                    "IRENASTAT electricity capacity",
                    {str(year) for year in range(2015, 2025)},
                    {"Country/area", "Technology", "Grid connection", "Year"},
                    180,
                    {"Total renewable energy", "Solar energy", "Wind energy", "Renewable hydropower", "Bioenergy", "Geothermal energy"},
                )
            )
        if generation_path:
            validations.append(
                validate_csv_basic(
                    generation_path,
                    "IRENA",
                    "IRENASTAT electricity generation",
                    {str(year) for year in range(2015, 2024)},
                    {"Country/area", "Technology", "Data Type", "Grid connection", "Year"},
                    180,
                    {"Total renewable", "Solar photovoltaic", "Onshore wind energy", "Renewable hydropower", "Geothermal energy"},
                )
            )
        status = "fully_automated" if all(item.status == "pass" for item in validations) else "acquisition_failed"
        note = "Generation table latest available year is 2023 in the official IRENASTAT table."
        return SourceAcquisition("IRENA", status, tuple(results), tuple(validations), notes=note)
    except Exception as exc:
        failed = failed_download_result(
            "IRENA",
            "IRENASTAT Online Data Query Tool",
            settings.IRENA_PXWEB_BASE_URL,
            "IRENASTAT PxWeb API CSV",
            f"{type(exc).__name__}: {exc}",
        )
        append_download_result(failed, started_at_utc=started)
        return SourceAcquisition("IRENA", "manual_required", (failed,), (), traceback.format_exc(), IRENA_MANUAL_INSTRUCTIONS)


def acquire_edgar() -> SourceAcquisition:
    started = utc_timestamp()
    try:
        result = download_edgar_ghg()
        append_download_result(result, started_at_utc=started)
        validation = validate_edgar_ghg(result.destination)
        status = "fully_automated" if validation.status == "pass" else "acquisition_failed"
        return SourceAcquisition("EDGAR", status, (result,), (validation,))
    except Exception as exc:
        failed = failed_download_result(
            "EDGAR",
            "EDGAR GHG emissions",
            settings.EDGAR_GHG_XLSX_URL,
            "Official EDGAR XLSX download",
            f"{type(exc).__name__}: {exc}",
        )
        append_download_result(failed, started_at_utc=started)
        return SourceAcquisition("EDGAR", "manual_required", (failed,), (), traceback.format_exc(), MANUAL_DOWNLOAD_INSTRUCTIONS)


def acquire_eia() -> SourceAcquisition:
    started = utc_timestamp()
    try:
        result = download_eia_international_bulk()
        append_download_result(result, started_at_utc=started)
        validation = validate_eia_bulk(result.destination)
        status = "fully_automated" if validation.status == "pass" else "acquisition_failed"
        return SourceAcquisition("U.S. EIA", status, (result,), (validation,))
    except Exception as exc:
        failed = failed_download_result(
            "U.S. EIA",
            "International energy bulk ZIP",
            settings.EIA_INTERNATIONAL_BULK_ZIP_URL,
            "EIA Open Data API bulk ZIP",
            f"{type(exc).__name__}: {exc}",
        )
        append_download_result(failed, started_at_utc=started)
        manual = """U.S. EIA manual fallback

Official URL:
https://www.eia.gov/opendata/browser/international

Exact navigation:
1. Open the EIA Open Data API Browser.
2. Select the "International energy" dataset.
3. Use the API Bulk File Downloads option.
4. Download the International bulk ZIP.
5. Save the file in data/raw/eia/.

Expected filename:
eia_international_energy_bulk_<YYYYMMDD>.zip

Expected size:
Tens of MB compressed.

Required variables in the bulk file:
annual country-level total electricity generation; electricity consumption; total primary energy consumption; total primary energy production.
"""
        return SourceAcquisition("U.S. EIA", "manual_required", (failed,), (), traceback.format_exc(), manual)


def status_icon(status: str) -> str:
    if status == "fully_automated":
        return "🟢"
    if status == "manual_required":
        return "🟡"
    return "🔴"


def build_report(acquisitions: list[SourceAcquisition]) -> str:
    lines: list[str] = [
        "# Data Acquisition Report",
        "",
        f"Generated at: {utc_timestamp()}",
        "",
        "## Status Summary",
        "",
        "| Source | Status | Files | Notes |",
        "|---|---|---:|---|",
    ]
    for acquisition in acquisitions:
        successful_files = sum(1 for result in acquisition.results if result.status == "success")
        lines.append(
            f"| {acquisition.source} | {status_icon(acquisition.status)} {acquisition.status.replace('_', ' ')} | {successful_files} | {acquisition.notes.replace('|', '/')} |"
        )
    lines.extend(["", "## Downloaded Files", ""])
    for acquisition in acquisitions:
        lines.extend([f"### {acquisition.source}", ""])
        for result in acquisition.results:
            lines.extend(
                [
                    f"- Dataset: {result.dataset}",
                    f"- Status: {result.status}",
                    f"- Path: `{result.destination}`",
                    f"- Source URL: {result.source_url}",
                    f"- File size bytes: {result.file_size_bytes or ''}",
                    f"- SHA-256: `{result.checksum_sha256}`",
                    f"- Notes: {result.notes}",
                    "",
                ]
            )
        for validation in acquisition.validations:
            lines.extend(
                [
                    f"Validation for `{validation.path}`: {validation.status}",
                    "",
                    *[f"- {message}" for message in validation.messages],
                    "",
                ]
            )
        if acquisition.manual_instructions:
            lines.extend(["Manual fallback instructions:", "", "```text", acquisition.manual_instructions.strip(), "```", ""])
        if acquisition.notes:
            lines.extend([f"Source note: {acquisition.notes}", ""])
    lines.extend(["## Repository Validation", ""])
    for message in run_all_checks():
        if message.level != "PASS":
            lines.append(f"- [{message.level}] {message.message}")
    if lines[-1] == "## Repository Validation":
        lines.append("- All repository validation checks passed.")
    return "\n".join(lines) + "\n"


def write_report(acquisitions: list[SourceAcquisition]) -> Path:
    report = build_report(acquisitions)
    report_path = paths.PROJECT_ROOT / "reports" / f"acquisition_report_{utc_date_stamp()}.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")
    quality_path = paths.QUALITY_DIR / "validation_reports" / f"acquisition_validation_{utc_date_stamp()}.md"
    quality_path.parent.mkdir(parents=True, exist_ok=True)
    quality_path.write_text(report, encoding="utf-8")
    return report_path


def run_acquisition() -> tuple[list[SourceAcquisition], Path]:
    paths.ensure_required_directories()
    create_templates(overwrite=False)
    acquisitions = [
        acquire_world_bank(),
        acquire_irena(),
        acquire_edgar(),
        acquire_eia(),
    ]
    report_path = write_report(acquisitions)
    return acquisitions, report_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Acquire all approved official raw datasets.")
    return parser.parse_args()


def main() -> int:
    parse_args()
    acquisitions, report_path = run_acquisition()
    for acquisition in acquisitions:
        print(f"{status_icon(acquisition.status)} {acquisition.source}: {acquisition.status.replace('_', ' ')}")
    print(f"Report written: {report_path}")
    return 0 if all(item.status == "fully_automated" for item in acquisitions) else 1


if __name__ == "__main__":
    raise SystemExit(main())
