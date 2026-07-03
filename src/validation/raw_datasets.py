"""Raw dataset validation checks for approved acquisitions."""

from __future__ import annotations

import csv
import json
import zipfile
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree


@dataclass(frozen=True)
class RawValidationResult:
    """Validation result for one raw file."""

    source: str
    dataset: str
    path: Path
    status: str
    messages: tuple[str, ...]


def pass_result(source: str, dataset: str, path: Path, messages: list[str]) -> RawValidationResult:
    return RawValidationResult(source, dataset, path, "pass", tuple(messages))


def fail_result(source: str, dataset: str, path: Path, messages: list[str]) -> RawValidationResult:
    return RawValidationResult(source, dataset, path, "fail", tuple(messages))


def validate_csv_basic(
    path: Path,
    source: str,
    dataset: str,
    required_years: set[str],
    required_columns: set[str],
    minimum_country_count: int,
    required_terms: set[str],
) -> RawValidationResult:
    messages: list[str] = []
    failures: list[str] = []
    if not path.exists():
        return fail_result(source, dataset, path, [f"File does not exist: {path}"])
    encoding_used = ""
    rows = []
    columns: set[str] = set()
    fieldnames: list[str] | None = None
    for encoding in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            with path.open("r", encoding=encoding, newline="") as file:
                reader = csv.DictReader(file)
                fieldnames = reader.fieldnames
                columns = set(fieldnames or [])
                rows = list(reader)
            encoding_used = encoding
            break
        except UnicodeDecodeError:
            continue
    if not encoding_used:
        return fail_result(source, dataset, path, ["CSV is not readable with UTF-8, UTF-8-SIG, or Latin-1."])

    messages.append(f"CSV rows: {len(rows)}")
    messages.append(f"CSV encoding: {encoding_used}")
    messages.append(f"CSV columns: {', '.join(fieldnames or [])}")

    missing_columns = required_columns - columns
    if missing_columns:
        failures.append(f"Missing expected columns: {sorted(missing_columns)}")

    year_values = {str(row.get("Year", "")).strip() for row in rows}
    missing_years = required_years - year_values
    if missing_years:
        failures.append(f"Missing expected years: {sorted(missing_years)}")
    else:
        messages.append(f"Expected years present: {min(required_years)}-{max(required_years)}")

    country_values = {str(row.get("Country/area", "")).strip() for row in rows if row.get("Country/area")}
    if len(country_values) < minimum_country_count:
        failures.append(
            f"Country count below expectation: {len(country_values)} < {minimum_country_count}"
        )
    else:
        messages.append(f"Country/area count: {len(country_values)}")

    text_blob = "\n".join(
        " ".join(str(value) for value in row.values())
        for row in rows[: min(len(rows), 5000)]
    ).lower()
    missing_terms = {term for term in required_terms if term.lower() not in text_blob}
    if missing_terms:
        failures.append(f"Missing expected technology/unit terms: {sorted(missing_terms)}")

    duplicate_keys: set[tuple[str, ...]] = set()
    duplicates = 0
    key_columns = [column for column in ("Country/area", "Technology", "Data Type", "Grid connection", "Year") if column in columns]
    for row in rows:
        key = tuple(str(row.get(column, "")) for column in key_columns)
        if key in duplicate_keys:
            duplicates += 1
        else:
            duplicate_keys.add(key)
    if duplicates:
        failures.append(f"Duplicate logical rows found: {duplicates}")
    else:
        messages.append("No duplicate logical rows found.")

    if failures:
        return fail_result(source, dataset, path, messages + failures)
    return pass_result(source, dataset, path, messages)


def validate_world_bank_indicator(
    path: Path,
    indicator_code: str,
    required_years: set[str],
    minimum_country_count: int = 180,
) -> RawValidationResult:
    source = "World Bank"
    dataset = f"WDI indicator {indicator_code}"
    messages: list[str] = []
    failures: list[str] = []
    if not path.exists():
        return fail_result(source, dataset, path, [f"File does not exist: {path}"])
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return fail_result(source, dataset, path, [f"Invalid JSON: {exc}"])
    if not isinstance(payload, list) or len(payload) < 2 or not isinstance(payload[1], list):
        return fail_result(source, dataset, path, ["Unexpected World Bank API JSON structure."])

    rows = payload[1]
    messages.append(f"JSON records: {len(rows)}")
    years = {str(row.get("date", "")) for row in rows}
    missing_years = required_years - years
    if missing_years:
        failures.append(f"Missing expected years: {sorted(missing_years)}")
    else:
        messages.append(f"Expected years present: {min(required_years)}-{max(required_years)}")

    indicator_values = {
        row.get("indicator", {}).get("id")
        for row in rows
        if isinstance(row.get("indicator"), dict)
    }
    if indicator_code not in indicator_values:
        failures.append(f"Indicator code not found in records: {indicator_code}")

    countries = {
        row.get("countryiso3code") or row.get("country", {}).get("id")
        for row in rows
        if row.get("countryiso3code") or isinstance(row.get("country"), dict)
    }
    if len(countries) < minimum_country_count:
        failures.append(f"Country count below expectation: {len(countries)} < {minimum_country_count}")
    else:
        messages.append(f"Country/economy count: {len(countries)}")

    duplicate_keys = set()
    duplicates = 0
    for row in rows:
        country = row.get("countryiso3code") or row.get("country", {}).get("id")
        key = (country, row.get("date"), indicator_code)
        if key in duplicate_keys:
            duplicates += 1
        else:
            duplicate_keys.add(key)
    if duplicates:
        failures.append(f"Duplicate country-year-indicator records found: {duplicates}")
    else:
        messages.append("No duplicate country-year-indicator records found.")

    if failures:
        return fail_result(source, dataset, path, messages + failures)
    return pass_result(source, dataset, path, messages)


def validate_world_bank_country_metadata(path: Path, minimum_country_count: int = 250) -> RawValidationResult:
    source = "World Bank"
    dataset = "Country metadata"
    messages: list[str] = []
    failures: list[str] = []
    if not path.exists():
        return fail_result(source, dataset, path, [f"File does not exist: {path}"])
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return fail_result(source, dataset, path, [f"Invalid JSON: {exc}"])
    if not isinstance(payload, list) or len(payload) < 2 or not isinstance(payload[1], list):
        return fail_result(source, dataset, path, ["Unexpected World Bank country metadata structure."])

    rows = payload[1]
    messages.append(f"Metadata records: {len(rows)}")
    if len(rows) < minimum_country_count:
        failures.append(f"Metadata country/economy count below expectation: {len(rows)} < {minimum_country_count}")
    required_keys = {"id", "iso2Code", "name", "region", "incomeLevel"}
    if rows:
        missing_keys = required_keys - set(rows[0])
        if missing_keys:
            failures.append(f"Missing expected metadata keys: {sorted(missing_keys)}")
    if failures:
        return fail_result(source, dataset, path, messages + failures)
    return pass_result(source, dataset, path, messages)


def xlsx_shared_strings(path: Path, limit: int = 200000) -> list[str]:
    """Read shared strings from an XLSX workbook without third-party dependencies."""
    strings: list[str] = []
    with zipfile.ZipFile(path) as workbook:
        try:
            raw = workbook.read("xl/sharedStrings.xml")
        except KeyError:
            return strings
    root = ElementTree.fromstring(raw)
    for item in root.iter():
        if item.tag.endswith("}t") and item.text:
            strings.append(item.text)
            if len(strings) >= limit:
                break
    return strings


def validate_edgar_ghg(path: Path) -> RawValidationResult:
    source = "EDGAR"
    dataset = "EDGAR GHG emissions"
    messages: list[str] = []
    failures: list[str] = []
    if not path.exists():
        return fail_result(source, dataset, path, [f"File does not exist: {path}"])
    if path.suffix.lower() != ".xlsx":
        failures.append(f"Unexpected EDGAR file extension: {path.suffix}")
    try:
        with zipfile.ZipFile(path) as workbook:
            bad_member = workbook.testzip()
            names = workbook.namelist()
    except zipfile.BadZipFile:
        return fail_result(source, dataset, path, ["XLSX is corrupted or not a valid ZIP archive."])
    if bad_member:
        failures.append(f"Corrupted XLSX member: {bad_member}")
    messages.append(f"XLSX members: {len(names)}")
    required_parts = {"xl/workbook.xml", "xl/sharedStrings.xml"}
    missing_parts = required_parts - set(names)
    if missing_parts:
        failures.append(f"Missing required XLSX workbook parts: {sorted(missing_parts)}")
    strings = " ".join(xlsx_shared_strings(path)).lower()
    with zipfile.ZipFile(path) as workbook:
        xml_blob = b" ".join(
            workbook.read(name)
            for name in names
            if name.endswith(".xml") and name.startswith("xl/")
        )
    xml_text = xml_blob.decode("utf-8", errors="ignore").lower()
    searchable_text = f"{strings} {xml_text}"
    for term in ("2023", "2024", "ghg", "co2eq", "country"):
        if term not in searchable_text:
            failures.append(f"Expected workbook text not found: {term}")
    if failures:
        return fail_result(source, dataset, path, messages + failures)
    messages.append("Workbook text contains expected EDGAR GHG/year terms.")
    return pass_result(source, dataset, path, messages)


def validate_eia_bulk(path: Path) -> RawValidationResult:
    source = "U.S. EIA"
    dataset = "International energy bulk ZIP"
    messages: list[str] = []
    failures: list[str] = []
    if not path.exists():
        return fail_result(source, dataset, path, [f"File does not exist: {path}"])
    if path.suffix.lower() != ".zip":
        failures.append(f"Unexpected EIA file extension: {path.suffix}")
    try:
        with zipfile.ZipFile(path) as archive:
            bad_member = archive.testzip()
            names = archive.namelist()
    except zipfile.BadZipFile:
        return fail_result(source, dataset, path, ["ZIP is corrupted or not a valid archive."])
    if bad_member:
        failures.append(f"Corrupted ZIP member: {bad_member}")
    if not names:
        failures.append("EIA bulk ZIP is empty.")
    else:
        messages.append(f"ZIP members: {len(names)}")
        messages.append(f"First ZIP member: {names[0]}")
    if not any(name.lower().endswith((".txt", ".json", ".csv")) for name in names):
        failures.append("No machine-readable TXT, JSON, or CSV members found in EIA ZIP.")
    if failures:
        return fail_result(source, dataset, path, messages + failures)
    messages.append("ZIP structure is readable and contains machine-readable member(s).")
    return pass_result(source, dataset, path, messages)
