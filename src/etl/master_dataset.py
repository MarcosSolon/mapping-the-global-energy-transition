"""Build the production master analytical dataset.

This pipeline reads only approved raw datasets and produces a country-year
master table. It does not perform EDA, feature selection, scaling, clustering,
or storytelling implementation.
"""

from __future__ import annotations

import csv
import json
import re
import sys
import unicodedata
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

from src.configuration import paths
from src.utilities.files import utc_timestamp


PROJECT_ROOT = paths.PROJECT_ROOT
LOCAL_DEPS = PROJECT_ROOT / "work" / "python_deps"
if LOCAL_DEPS.exists() and str(LOCAL_DEPS) not in sys.path:
    sys.path.insert(0, str(LOCAL_DEPS))


START_YEAR = 2015
END_YEAR = 2024
ANCHOR_YEAR = 2023
YEARS = list(range(START_YEAR, END_YEAR + 1))

QBTU_TO_PJ = 1055.05585262

RAW_PATHS = {
    "world_bank_metadata": paths.RAW_SOURCE_DIRS["world_bank"] / "world_bank_country_metadata_20260627.json",
    "world_bank_gdp": paths.RAW_SOURCE_DIRS["world_bank"] / "world_bank_wdi_ny_gdp_mktp_kd_2015_2024_20260627.json",
    "world_bank_gdp_per_capita": paths.RAW_SOURCE_DIRS["world_bank"] / "world_bank_wdi_ny_gdp_pcap_kd_2015_2024_20260627.json",
    "world_bank_population": paths.RAW_SOURCE_DIRS["world_bank"] / "world_bank_wdi_sp_pop_totl_2015_2024_20260627.json",
    "world_bank_access": paths.RAW_SOURCE_DIRS["world_bank"] / "world_bank_wdi_eg_elc_accs_zs_2015_2024_20260627.json",
    "irena_capacity": paths.RAW_SOURCE_DIRS["irena"] / "irena_irenastat_capacity_country_technology_2015_2024_20260627.csv",
    "irena_generation": paths.RAW_SOURCE_DIRS["irena"] / "irena_irenastat_generation_country_technology_2015_2023_20260627.csv",
    "edgar": paths.RAW_SOURCE_DIRS["edgar"] / "edgar_ghg_emissions_all_countries_1970_2024_20260627.xlsx",
    "eia": paths.RAW_SOURCE_DIRS["eia"] / "eia_international_energy_bulk_20260627.zip",
}

PROCESSED_DIR = paths.PROCESSED_DATA_DIR
REPORTS_DIR = PROJECT_ROOT / "reports"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
COUNTRY_MAPPING_DIR = paths.INTERIM_DATA_DIR / "country_mapping"
FEATURE_INVENTORY_PATH = paths.METADATA_DIR / "variable_catalog" / "feature_inventory.csv"


@dataclass
class SourceFrame:
    """Standardized source output with lineage and mapping notes."""

    name: str
    frame: pd.DataFrame
    mapping: pd.DataFrame
    source_rows: int
    usable_rows: int
    notes: str = ""


def normalize_text(value: object) -> str:
    """Normalize country labels for conservative matching."""
    text = "" if value is None else str(value)
    text = text.strip().lower()
    text = "".join(
        char
        for char in unicodedata.normalize("NFKD", text)
        if not unicodedata.combining(char)
    )
    replacements = {
        "&": " and ",
        "’": "'",
        "‘": "'",
        "´": "'",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    text = re.sub(r"\([^)]*\)", " ", text)
    text = re.sub(r"[^a-z0-9]+", " ", text)
    stopwords = {
        "the",
        "of",
        "and",
        "state",
        "states",
        "republic",
        "kingdom",
        "plurinational",
        "islamic",
        "federated",
        "democratic",
        "special",
        "administrative",
        "region",
        "province",
        "french",
        "dutch",
        "part",
    }
    tokens = [token for token in text.split() if token not in stopwords]
    return " ".join(tokens)


def numeric(value: object) -> float:
    """Convert source numeric values, preserving missing/withheld values as NaN."""
    if value is None:
        return np.nan
    if isinstance(value, (int, float, np.number)):
        return float(value)
    text = str(value).strip()
    if text in {"", "-", "--", "NA", "NaN", "nan", "w"}:
        return np.nan
    try:
        return float(text.replace(",", ""))
    except ValueError:
        return np.nan


def load_json_records(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as file:
        payload = json.load(file)
    if not isinstance(payload, list) or len(payload) < 2 or not isinstance(payload[1], list):
        raise ValueError(f"Unexpected World Bank JSON structure: {path}")
    return payload[1]


def load_country_spine() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build the canonical World Bank country-year spine."""
    records = load_json_records(RAW_PATHS["world_bank_metadata"])
    rows = []
    excluded = []
    for record in records:
        iso3 = record.get("id")
        region = record.get("region", {}).get("value", "")
        is_country = region != "Aggregates" and isinstance(iso3, str) and len(iso3) == 3
        row = {
            "iso3": iso3,
            "iso2": record.get("iso2Code"),
            "country_name": record.get("name"),
            "region": region.strip() if isinstance(region, str) else region,
            "income_group": record.get("incomeLevel", {}).get("value", ""),
            "lending_type": record.get("lendingType", {}).get("value", ""),
            "longitude": numeric(record.get("longitude")),
            "latitude": numeric(record.get("latitude")),
            "is_canonical_country": is_country,
        }
        rows.append(row)
        if not is_country:
            excluded.append(
                {
                    "source": "World Bank Countries API",
                    "source_identifier": iso3,
                    "source_label": record.get("name"),
                    "reason": "world_bank_aggregate_or_invalid_iso3",
                }
            )
    countries = pd.DataFrame(rows)
    countries = countries[countries["is_canonical_country"]].copy()
    countries = countries.drop_duplicates(subset=["iso3"])
    spine = countries.merge(pd.DataFrame({"year": YEARS}), how="cross")
    spine["is_analytical_anchor_year"] = spine["year"].eq(ANCHOR_YEAR)
    return spine, pd.DataFrame(excluded)


def world_bank_name_lookup(countries: pd.DataFrame) -> dict[str, str]:
    lookup = {}
    for _, row in countries.drop_duplicates("iso3").iterrows():
        lookup[normalize_text(row["country_name"])] = row["iso3"]
    return lookup


def canonical_codes(countries: pd.DataFrame) -> set[str]:
    return set(countries["iso3"].dropna().astype(str))


def alias_map() -> dict[str, str]:
    """Manual country-name aliases for official source labels."""
    aliases = {
        # Common abbreviations and official-name variants.
        "amer samoa": "ASM",
        "american samoa": "ASM",
        "antigua barb": "ATG",
        "antigua barbuda": "ATG",
        "bahamas": "BHS",
        "bahamas the": "BHS",
        "bosnia herzg": "BIH",
        "bosnia herzegovina": "BIH",
        "br virgin is": "VGB",
        "british virgin islands": "VGB",
        "brunei darsm": "BRN",
        "brunei darussalam": "BRN",
        "cabo verde": "CPV",
        "cayman is": "CYM",
        "cayman islands": "CYM",
        "cent afr rep": "CAF",
        "central african": "CAF",
        "china hk sar": "HKG",
        "china hong kong": "HKG",
        "hong kong": "HKG",
        "congo dr": "COD",
        "democratic people s congo": "COD",
        "democratic congo": "COD",
        "democratic congo the": "COD",
        "congo rep": "COG",
        "congo": "COG",
        "congo the": "COG",
        "cote d ivoire": "CIV",
        "ivory coast": "CIV",
        "curacao": "CUW",
        "dominican rep": "DOM",
        "dominican": "DOM",
        "egypt": "EGY",
        "eq guinea": "GNQ",
        "equatorial guinea": "GNQ",
        "eswatini": "SWZ",
        "gambia": "GMB",
        "gambia the": "GMB",
        "iran ir": "IRN",
        "iran": "IRN",
        "korea dpr": "PRK",
        "democratic people s korea": "PRK",
        "north korea": "PRK",
        "korea rep": "KOR",
        "republic korea": "KOR",
        "south korea": "KOR",
        "kyrgyzstan": "KGZ",
        "lao pdr": "LAO",
        "lao people s": "LAO",
        "moldova rep": "MDA",
        "republic moldova": "MDA",
        "micronesia": "FSM",
        "micronesia federated": "FSM",
        "north macedonia": "MKD",
        "papua n guin": "PNG",
        "papua new guinea": "PNG",
        "palestine": "PSE",
        "state palestine": "PSE",
        "russian fed": "RUS",
        "russian federation": "RUS",
        "sao tome prn": "STP",
        "sao tome principe": "STP",
        "slovakia": "SVK",
        "solomon is": "SLB",
        "solomon islands": "SLB",
        "st kitts nevis": "KNA",
        "saint kitts nevis": "KNA",
        "st lucia": "LCA",
        "saint lucia": "LCA",
        "st martin": "MAF",
        "st pierre mq": "SPM",
        "saint pierre miquelon": "SPM",
        "st vincent gren": "VCT",
        "saint vincent grenadines": "VCT",
        "syrian ar": "SYR",
        "syrian arab": "SYR",
        "tanzania": "TZA",
        "united republic tanzania": "TZA",
        "turkiye": "TUR",
        "uk": "GBR",
        "united arab em": "ARE",
        "united arab emirates": "ARE",
        "usa": "USA",
        "united states america": "USA",
        "us virgin is": "VIR",
        "united states virgin islands": "VIR",
        "venezuela": "VEN",
        "venezuela bolivarian": "VEN",
        "viet nam": "VNM",
        "yemen": "YEM",
        # EDGAR historical/special code labels.
        "ant": "CUW",
    }
    return {normalize_text(key): value for key, value in aliases.items()}


def aggregate_labels() -> set[str]:
    return {
        normalize_text(label)
        for label in {
            "World",
            "Eurasia",
            "Oceania",
            "International Aviation",
            "International Shipping",
            "EU27",
            "GLOBAL TOTAL",
            "Non-OPEC",
            "OPEC",
        }
    }


def map_label_to_iso3(
    label: object,
    source: str,
    wb_lookup: dict[str, str],
    aliases: dict[str, str],
    valid_codes: set[str],
) -> tuple[str | None, str, str]:
    normalized = normalize_text(label)
    if not normalized:
        return None, "excluded", "blank_country_label"
    if normalized in aggregate_labels():
        return None, "excluded", "aggregate_or_region"
    if normalized in aliases:
        iso3 = aliases[normalized]
        if iso3 in valid_codes:
            return iso3, "manual_alias", ""
        return None, "excluded", f"manual_alias_not_in_canonical_spine:{iso3}"
    if normalized in wb_lookup:
        return wb_lookup[normalized], "normalized_name_match", ""
    if isinstance(label, str) and label.upper() in valid_codes:
        return label.upper(), "source_code_match", ""
    return None, "excluded", "unmapped_to_canonical_spine"


def map_code_to_iso3(
    code: object,
    label: object,
    source: str,
    valid_codes: set[str],
    aliases: dict[str, str],
) -> tuple[str | None, str, str]:
    code_text = "" if code is None else str(code).strip().upper()
    if code_text in valid_codes:
        return code_text, "source_code_match", ""
    normalized_code = normalize_text(code_text)
    if normalized_code in aliases and aliases[normalized_code] in valid_codes:
        return aliases[normalized_code], "manual_code_alias", ""
    normalized_label = normalize_text(label)
    if normalized_label in aggregate_labels() or code_text in {"AIR", "SEA", "GLOBAL TOTAL", "EU27"}:
        return None, "excluded", "aggregate_or_international_transport"
    return None, "excluded", "source_code_not_in_canonical_spine"


def make_mapping_records(
    labels: Iterable[object],
    source: str,
    wb_lookup: dict[str, str],
    aliases: dict[str, str],
    valid_codes: set[str],
) -> pd.DataFrame:
    records = []
    for label in sorted({str(item) for item in labels if pd.notna(item)}):
        iso3, method, reason = map_label_to_iso3(label, source, wb_lookup, aliases, valid_codes)
        records.append(
            {
                "source": source,
                "source_identifier": "",
                "source_label": label,
                "iso3": iso3,
                "mapping_method": method,
                "mapping_status": "mapped" if iso3 else "excluded",
                "exclusion_reason": reason,
            }
        )
    return pd.DataFrame(records)


def load_world_bank_indicators(valid_codes: set[str]) -> SourceFrame:
    indicator_files = {
        "NY.GDP.MKTP.KD": ("gdp_constant_2015_usd", RAW_PATHS["world_bank_gdp"]),
        "NY.GDP.PCAP.KD": ("gdp_per_capita_constant_2015_usd", RAW_PATHS["world_bank_gdp_per_capita"]),
        "SP.POP.TOTL": ("population", RAW_PATHS["world_bank_population"]),
        "EG.ELC.ACCS.ZS": ("access_to_electricity_pct", RAW_PATHS["world_bank_access"]),
    }
    frames = []
    mapping_records = []
    source_rows = 0
    for indicator, (column, path) in indicator_files.items():
        records = load_json_records(path)
        source_rows += len(records)
        rows = []
        for record in records:
            iso3 = record.get("countryiso3code") or record.get("country", {}).get("id")
            country_name = record.get("country", {}).get("value")
            year = int(record["date"])
            status = "mapped" if iso3 in valid_codes else "excluded"
            reason = "" if status == "mapped" else "world_bank_aggregate_or_not_in_spine"
            mapping_records.append(
                {
                    "source": f"World Bank {indicator}",
                    "source_identifier": iso3,
                    "source_label": country_name,
                    "iso3": iso3 if status == "mapped" else None,
                    "mapping_method": "source_iso3" if status == "mapped" else "excluded",
                    "mapping_status": status,
                    "exclusion_reason": reason,
                }
            )
            if status == "mapped" and START_YEAR <= year <= END_YEAR:
                rows.append({"iso3": iso3, "year": year, column: numeric(record.get("value"))})
        frames.append(pd.DataFrame(rows))
    result = frames[0]
    for frame in frames[1:]:
        result = result.merge(frame, on=["iso3", "year"], how="outer")
    mapping = pd.DataFrame(mapping_records).drop_duplicates()
    return SourceFrame("World Bank WDI", result, mapping, source_rows, len(result))


def load_irena_capacity(
    wb_lookup: dict[str, str],
    aliases: dict[str, str],
    valid_codes: set[str],
) -> SourceFrame:
    source = "IRENA capacity"
    df = pd.read_csv(RAW_PATHS["irena_capacity"], encoding="latin-1")
    source_rows = len(df)
    mapping = make_mapping_records(df["Country/area"], source, wb_lookup, aliases, valid_codes)
    mapped = df.merge(mapping[["source_label", "iso3"]], left_on="Country/area", right_on="source_label", how="left")
    mapped["value_mw"] = mapped["Electricity capacity statistics"].map(numeric)
    mapped = mapped[mapped["iso3"].notna()].copy()
    mapped = mapped[mapped["Year"].between(START_YEAR, END_YEAR)]

    technology_to_metric = {
        "Total renewable energy": "renewable_capacity_gw",
        "Solar energy": "solar_capacity_gw",
        "Wind energy": "wind_capacity_gw",
        "Renewable hydropower": "hydropower_capacity_gw",
        "Mixed hydropower": "hydropower_capacity_gw",
        "Bioenergy": "bioenergy_capacity_gw",
        "Geothermal energy": "geothermal_capacity_gw",
    }
    mapped["metric"] = mapped["Technology"].map(technology_to_metric)
    mapped = mapped[mapped["metric"].notna()].copy()
    grouped = (
        mapped.groupby(["iso3", "Year", "metric"], dropna=False)["value_mw"]
        .sum(min_count=1)
        .reset_index()
    )
    grouped["value"] = grouped["value_mw"] / 1000.0
    pivot = grouped.pivot_table(index=["iso3", "Year"], columns="metric", values="value", aggfunc="sum")
    pivot = pivot.reset_index().rename(columns={"Year": "year"})
    pivot.columns.name = None
    return SourceFrame(source, pivot, mapping, source_rows, len(mapped), "Capacity converted from MW to GW.")


def load_irena_generation(
    wb_lookup: dict[str, str],
    aliases: dict[str, str],
    valid_codes: set[str],
) -> SourceFrame:
    source = "IRENA generation"
    df = pd.read_csv(RAW_PATHS["irena_generation"], encoding="latin-1")
    source_rows = len(df)
    mapping = make_mapping_records(df["Country/area"], source, wb_lookup, aliases, valid_codes)
    mapped = df.merge(mapping[["source_label", "iso3"]], left_on="Country/area", right_on="source_label", how="left")
    mapped["value_gwh"] = mapped["Electricity generation statistics"].map(numeric)
    mapped = mapped[mapped["iso3"].notna()].copy()
    mapped = mapped[mapped["Year"].between(START_YEAR, ANCHOR_YEAR)]
    mapped = mapped[mapped["Grid connection"].eq("All")].copy()

    technology_to_metric = {
        "Total renewable": "renewable_generation_gwh",
        "Solar photovoltaic": "solar_generation_gwh",
        "Solar thermal energy": "solar_generation_gwh",
        "Onshore wind energy": "wind_generation_gwh",
        "Offshore wind energy": "wind_generation_gwh",
        "Renewable hydropower": "hydropower_generation_gwh",
        "Mixed Hydro Plants": "hydropower_generation_gwh",
        "Solid biofuels": "bioenergy_generation_gwh",
        "Liquid biofuels": "bioenergy_generation_gwh",
        "Biogas": "bioenergy_generation_gwh",
        "Renewable municipal waste": "bioenergy_generation_gwh",
        "Geothermal energy": "geothermal_generation_gwh",
    }
    mapped["metric"] = mapped["Technology"].map(technology_to_metric)
    mapped = mapped[mapped["metric"].notna()].copy()
    grouped = (
        mapped.groupby(["iso3", "Year", "metric"], dropna=False)["value_gwh"]
        .sum(min_count=1)
        .reset_index()
    )
    pivot = grouped.pivot_table(index=["iso3", "Year"], columns="metric", values="value_gwh", aggfunc="sum")
    pivot = pivot.reset_index().rename(columns={"Year": "year"})
    pivot.columns.name = None
    return SourceFrame(source, pivot, mapping, source_rows, len(mapped), "Generation retained in GWh.")


def read_edgar_sheet(sheet_name: str, value_name: str) -> pd.DataFrame:
    df = pd.read_excel(RAW_PATHS["edgar"], sheet_name=sheet_name, header=0)
    year_cols = [col for col in df.columns if isinstance(col, (int, np.integer)) and START_YEAR <= int(col) <= END_YEAR]
    long = df.melt(
        id_vars=["EDGAR Country Code", "Country"],
        value_vars=year_cols,
        var_name="year",
        value_name=value_name,
    )
    long["year"] = long["year"].astype(int)
    long[value_name] = long[value_name].map(numeric)
    return long


def load_edgar(valid_codes: set[str], aliases: dict[str, str]) -> SourceFrame:
    source = "EDGAR GHG"
    sheets = {
        "GHG_totals_by_country": "ghg_total_mt_co2eq",
        "GHG_per_capita_by_country": "ghg_per_capita_t_co2eq_per_capita",
        "GHG_per_GDP_by_country": "ghg_per_gdp_t_co2eq_per_kusd",
    }
    frames = []
    mapping_records = []
    source_rows = 0
    for sheet, value_name in sheets.items():
        wide = pd.read_excel(RAW_PATHS["edgar"], sheet_name=sheet, header=0)
        source_rows += len(wide)
        for _, row in wide[["EDGAR Country Code", "Country"]].drop_duplicates().iterrows():
            iso3, method, reason = map_code_to_iso3(row["EDGAR Country Code"], row["Country"], source, valid_codes, aliases)
            mapping_records.append(
                {
                    "source": f"{source} {sheet}",
                    "source_identifier": row["EDGAR Country Code"],
                    "source_label": row["Country"],
                    "iso3": iso3,
                    "mapping_method": method,
                    "mapping_status": "mapped" if iso3 else "excluded",
                    "exclusion_reason": reason,
                }
            )
        long = read_edgar_sheet(sheet, value_name)
        map_df = pd.DataFrame(mapping_records)
        current_map = map_df[map_df["source"].eq(f"{source} {sheet}")][["source_identifier", "iso3"]].drop_duplicates()
        long = long.merge(current_map, left_on="EDGAR Country Code", right_on="source_identifier", how="left")
        long = long[long["iso3"].notna()][["iso3", "year", value_name]].copy()
        frames.append(long)
    result = frames[0]
    for frame in frames[1:]:
        result = result.merge(frame, on=["iso3", "year"], how="outer")
    mapping = pd.DataFrame(mapping_records).drop_duplicates()
    return SourceFrame(
        source,
        result,
        mapping,
        source_rows,
        len(result),
        "EDGAR units retained from workbook: Mt CO2eq, t CO2eq/capita, t CO2eq/kUSD.",
    )


def parse_eia_bulk(valid_codes: set[str]) -> SourceFrame:
    source = "U.S. EIA International"
    patterns = {
        "electricity_net_generation_twh": re.compile(r"^INTL\.2-12-([A-Z0-9]+)-BKWH\.A$"),
        "electricity_net_consumption_twh": re.compile(r"^INTL\.2-2-([A-Z0-9]+)-BKWH\.A$"),
        "total_energy_consumption_pj": re.compile(r"^INTL\.44-2-([A-Z0-9]+)-QBTU\.A$"),
        "total_energy_production_pj": re.compile(r"^INTL\.44-1-([A-Z0-9]+)-QBTU\.A$"),
    }
    records = []
    mapping_records = []
    source_rows = 0
    selected_series = 0
    with zipfile.ZipFile(RAW_PATHS["eia"]) as archive:
        member = archive.namelist()[0]
        with archive.open(member) as file:
            for raw_line in file:
                source_rows += 1
                series = json.loads(raw_line)
                if series.get("f") != "A":
                    continue
                series_id = series.get("series_id", "")
                metric = None
                geo_code = None
                for candidate_metric, pattern in patterns.items():
                    match = pattern.match(series_id)
                    if match:
                        metric = candidate_metric
                        geo_code = match.group(1)
                        break
                if not metric:
                    continue
                is_valid_country = isinstance(geo_code, str) and len(geo_code) == 3 and geo_code in valid_codes
                mapping_records.append(
                    {
                        "source": source,
                        "source_identifier": geo_code,
                        "source_label": series.get("name"),
                        "iso3": geo_code if is_valid_country else None,
                        "mapping_method": "series_id_iso3" if is_valid_country else "excluded",
                        "mapping_status": "mapped" if is_valid_country else "excluded",
                        "exclusion_reason": "" if is_valid_country else "aggregate_or_not_in_canonical_spine",
                    }
                )
                if not is_valid_country:
                    continue
                selected_series += 1
                for year_text, value in series.get("data", []):
                    if not str(year_text).isdigit():
                        continue
                    year = int(year_text)
                    if not START_YEAR <= year <= END_YEAR:
                        continue
                    converted = numeric(value)
                    if metric.endswith("_pj"):
                        converted = converted * QBTU_TO_PJ if pd.notna(converted) else np.nan
                    # EIA electricity input is billion kWh; 1 billion kWh = 1 TWh.
                    records.append({"iso3": geo_code, "year": year, "metric": metric, "value": converted})
    raw = pd.DataFrame(records)
    if raw.empty:
        result = pd.DataFrame(columns=["iso3", "year", *patterns])
    else:
        result = raw.pivot_table(index=["iso3", "year"], columns="metric", values="value", aggfunc="first").reset_index()
        result.columns.name = None
    mapping = pd.DataFrame(mapping_records).drop_duplicates()
    return SourceFrame(
        source,
        result,
        mapping,
        source_rows,
        selected_series,
        "Electricity converted from billion kWh to TWh; energy converted from quadrillion Btu to PJ.",
    )


def merge_sources(spine: pd.DataFrame, source_frames: list[SourceFrame]) -> tuple[pd.DataFrame, list[dict]]:
    master = spine.copy()
    merge_records = []
    for source in source_frames:
        before_rows = len(master)
        before_cols = set(master.columns)
        source_keys = source.frame[["iso3", "year"]].drop_duplicates() if not source.frame.empty else pd.DataFrame(columns=["iso3", "year"])
        matched_keys = source_keys.merge(master[["iso3", "year"]], on=["iso3", "year"], how="inner")
        dropped_keys = len(source_keys) - len(matched_keys)
        master = master.merge(source.frame, on=["iso3", "year"], how="left", validate="one_to_one")
        added_cols = sorted(set(master.columns) - before_cols)
        merge_records.append(
            {
                "source": source.name,
                "join_type": "left join onto World Bank country-year spine",
                "merge_keys": "iso3, year",
                "master_rows_before": before_rows,
                "master_rows_after": len(master),
                "source_country_year_keys": len(source_keys),
                "matched_country_year_keys": len(matched_keys),
                "dropped_source_country_year_keys": dropped_keys,
                "added_columns": ", ".join(added_cols),
                "notes": source.notes,
            }
        )
    return master, merge_records


def reorder_master(master: pd.DataFrame) -> pd.DataFrame:
    front = [
        "iso3",
        "iso2",
        "country_name",
        "region",
        "income_group",
        "lending_type",
        "longitude",
        "latitude",
        "year",
        "is_analytical_anchor_year",
    ]
    remaining = [col for col in master.columns if col not in front and col != "is_canonical_country"]
    return master[front + sorted(remaining)].sort_values(["iso3", "year"]).reset_index(drop=True)


def feature_inventory() -> pd.DataFrame:
    rows = [
        ("iso3", "ISO-3166 Alpha-3 country/economy code", "code", "World Bank Countries API", "Canonical key"),
        ("iso2", "ISO-3166 Alpha-2 country/economy code where available", "code", "World Bank Countries API", "Metadata"),
        ("country_name", "Standard display country/economy name", "text", "World Bank Countries API", "Metadata"),
        ("region", "World Bank region", "text", "World Bank Countries API", "Metadata"),
        ("income_group", "World Bank income group", "text", "World Bank Countries API", "Metadata"),
        ("lending_type", "World Bank lending type", "text", "World Bank Countries API", "Metadata"),
        ("longitude", "Capital longitude from World Bank metadata", "decimal degrees", "World Bank Countries API", "Metadata"),
        ("latitude", "Capital latitude from World Bank metadata", "decimal degrees", "World Bank Countries API", "Metadata"),
        ("year", "Calendar year", "year", "All sources", "Canonical key"),
        ("is_analytical_anchor_year", "Flag for the approved analytical anchor year 2023", "boolean", "Project specification", "Derived metadata flag"),
        ("gdp_constant_2015_usd", "GDP in constant 2015 US dollars", "constant 2015 USD", "World Bank WDI NY.GDP.MKTP.KD", "Raw API value"),
        ("gdp_per_capita_constant_2015_usd", "GDP per capita in constant 2015 US dollars", "constant 2015 USD/person", "World Bank WDI NY.GDP.PCAP.KD", "Raw API value"),
        ("population", "Total population", "persons", "World Bank WDI SP.POP.TOTL", "Raw API value"),
        ("access_to_electricity_pct", "Access to electricity", "percent of population, 0-100", "World Bank WDI EG.ELC.ACCS.ZS", "Raw API value"),
        ("renewable_capacity_gw", "Installed renewable electricity capacity", "GW", "IRENASTAT", "MW divided by 1000; grid connections summed"),
        ("solar_capacity_gw", "Installed solar electricity capacity", "GW", "IRENASTAT", "MW divided by 1000; grid connections summed"),
        ("wind_capacity_gw", "Installed wind electricity capacity", "GW", "IRENASTAT", "MW divided by 1000; grid connections summed"),
        ("hydropower_capacity_gw", "Installed renewable and mixed hydropower capacity", "GW", "IRENASTAT", "MW divided by 1000; selected hydropower categories summed"),
        ("bioenergy_capacity_gw", "Installed bioenergy electricity capacity", "GW", "IRENASTAT", "MW divided by 1000; grid connections summed"),
        ("geothermal_capacity_gw", "Installed geothermal electricity capacity", "GW", "IRENASTAT", "MW divided by 1000; grid connections summed"),
        ("renewable_generation_gwh", "Renewable electricity generation", "GWh", "IRENASTAT", "All-grid generation value"),
        ("solar_generation_gwh", "Solar electricity generation", "GWh", "IRENASTAT", "Solar PV and solar thermal summed"),
        ("wind_generation_gwh", "Wind electricity generation", "GWh", "IRENASTAT", "Onshore and offshore wind summed"),
        ("hydropower_generation_gwh", "Renewable and mixed hydropower generation", "GWh", "IRENASTAT", "Selected hydropower categories summed"),
        ("bioenergy_generation_gwh", "Bioenergy electricity generation", "GWh", "IRENASTAT", "Bioenergy subcategories summed"),
        ("geothermal_generation_gwh", "Geothermal electricity generation", "GWh", "IRENASTAT", "All-grid generation value"),
        ("ghg_total_mt_co2eq", "Total greenhouse gas emissions", "Mt CO2eq/year", "EDGAR GHG emissions", "Workbook value"),
        ("ghg_per_capita_t_co2eq_per_capita", "Greenhouse gas emissions per capita", "t CO2eq/capita/year", "EDGAR GHG emissions", "Workbook value"),
        ("ghg_per_gdp_t_co2eq_per_kusd", "Greenhouse gas emissions intensity of GDP", "t CO2eq/kUSD/year", "EDGAR GHG emissions", "Workbook value"),
        ("electricity_net_generation_twh", "Electricity net generation", "TWh", "U.S. EIA International energy", "Billion kWh retained as TWh"),
        ("electricity_net_consumption_twh", "Electricity net consumption", "TWh", "U.S. EIA International energy", "Billion kWh retained as TWh"),
        ("total_energy_consumption_pj", "Total energy consumption", "PJ", "U.S. EIA International energy", "Quadrillion Btu multiplied by 1055.05585262"),
        ("total_energy_production_pj", "Total energy production", "PJ", "U.S. EIA International energy", "Quadrillion Btu multiplied by 1055.05585262"),
    ]
    return pd.DataFrame(
        rows,
        columns=["variable_name", "definition", "unit", "source", "transformation"],
    ).assign(
        used_in_master_dataset="Yes",
        used_in_eda="Yes",
        used_in_modeling="Candidate only; final feature selection happens later",
        notes="No scaling, clustering, or model feature selection performed in this milestone.",
    )


def missing_value_table(master: pd.DataFrame) -> pd.DataFrame:
    total_rows = len(master)
    rows = []
    for col in master.columns:
        missing = int(master[col].isna().sum())
        rows.append(
            {
                "variable_name": col,
                "missing_count": missing,
                "missing_pct": round((missing / total_rows) * 100, 2) if total_rows else 0,
                "non_missing_count": total_rows - missing,
                "non_missing_pct": round(((total_rows - missing) / total_rows) * 100, 2) if total_rows else 0,
                "anchor_2023_missing_count": int(master.loc[master["year"].eq(ANCHOR_YEAR), col].isna().sum()),
                "anchor_2023_missing_pct": round(
                    master.loc[master["year"].eq(ANCHOR_YEAR), col].isna().mean() * 100,
                    2,
                ),
            }
        )
    return pd.DataFrame(rows)


def numeric_quality_table(master: pd.DataFrame) -> pd.DataFrame:
    rows = []
    numeric_cols = master.select_dtypes(include=[np.number]).columns.tolist()
    for col in numeric_cols:
        if col in {"year", "longitude", "latitude"}:
            continue
        series = master[col].dropna()
        if series.empty:
            rows.append({"variable_name": col, "non_missing": 0})
            continue
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 3 * iqr
        upper = q3 + 3 * iqr
        rows.append(
            {
                "variable_name": col,
                "non_missing": int(series.count()),
                "min": series.min(),
                "p01": series.quantile(0.01),
                "median": series.median(),
                "p99": series.quantile(0.99),
                "max": series.max(),
                "iqr_outlier_count_3x": int(((series < lower) | (series > upper)).sum()),
            }
        )
    return pd.DataFrame(rows)


def write_csv(path: Path, frame: pd.DataFrame) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False, encoding="utf-8", quoting=csv.QUOTE_MINIMAL)


def write_parquet(path: Path, frame: pd.DataFrame) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError as exc:
        raise RuntimeError(
            "pyarrow is required to write master_dataset.parquet. "
            "Install it into work/python_deps or the active Python environment."
        ) from exc
    table = pa.Table.from_pandas(frame, preserve_index=False)
    pq.write_table(table, path)


def markdown_table(frame: pd.DataFrame, max_rows: int | None = None) -> str:
    if frame.empty:
        return "_No records._"
    render = frame if max_rows is None else frame.head(max_rows)
    render = render.fillna("")
    columns = [str(column) for column in render.columns]

    def clean_cell(value: object) -> str:
        text = "" if value is None else str(value)
        text = text.replace("\n", " ").replace("|", "/")
        return text

    lines = [
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join(["---"] * len(columns)) + " |",
    ]
    for _, row in render.iterrows():
        lines.append("| " + " | ".join(clean_cell(row[column]) for column in render.columns) + " |")
    return "\n".join(lines)


def write_reports(
    master: pd.DataFrame,
    country_mapping: pd.DataFrame,
    source_frames: list[SourceFrame],
    merge_records: list[dict],
    missing_values: pd.DataFrame,
    numeric_quality: pd.DataFrame,
    inventory: pd.DataFrame,
    output_paths: dict[str, Path],
) -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    merge_df = pd.DataFrame(merge_records)
    merge_report = [
        "# Merge Report",
        "",
        f"Generated at: {utc_timestamp()}",
        "",
        "## Merge Strategy",
        "",
        "The master dataset uses the World Bank Countries API non-aggregate country/economy list as the canonical ISO-3 spine. The grain is one row per `iso3 + year` for years 2015-2024. All source facts were left-joined onto this spine using `iso3` and `year`.",
        "",
        "No source row was merged without a documented country mapping. Source country-year keys outside the canonical spine were excluded from the master table and recorded in the country mapping report.",
        "",
        "## Merge Summary",
        "",
        markdown_table(merge_df),
    ]
    output_paths["merge_report"].write_text("\n".join(merge_report) + "\n", encoding="utf-8")

    quality_sections = [
        "# Data Quality Report",
        "",
        f"Generated at: {utc_timestamp()}",
        "",
        "## Validation Summary",
        "",
        f"- Final rows: {len(master):,}",
        f"- Final countries/economies: {master['iso3'].nunique():,}",
        f"- Year range: {master['year'].min()}-{master['year'].max()}",
        f"- Analytical anchor year: {ANCHOR_YEAR}",
        f"- Duplicate `iso3 + year` records: {int(master.duplicated(['iso3', 'year']).sum())}",
        f"- Duplicate variable names: {len(master.columns) - len(set(master.columns))}",
        f"- Invalid ISO-3 codes: {int((~master['iso3'].astype(str).str.match(r'^[A-Z]{3}$')).sum())}",
        "",
        "## Source Quality Notes",
        "",
    ]
    for source in source_frames:
        quality_sections.extend(
            [
                f"### {source.name}",
                "",
                f"- Raw/source rows inspected: {source.source_rows:,}",
                f"- Usable rows or selected series after mapping/filtering: {source.usable_rows:,}",
                f"- Notes: {source.notes or 'None'}",
                "",
            ]
        )
    quality_sections.extend(
        [
            "## Descriptive Outlier Scan",
            "",
            "Outliers were flagged descriptively using a broad 3x IQR rule. No observations were removed.",
            "",
            markdown_table(numeric_quality, max_rows=80),
        ]
    )
    output_paths["data_quality_report"].write_text("\n".join(quality_sections) + "\n", encoding="utf-8")

    mapping_summary = (
        country_mapping.groupby(["source", "mapping_status", "exclusion_reason"], dropna=False)
        .size()
        .reset_index(name="records")
        .sort_values(["source", "mapping_status", "exclusion_reason"])
    )
    unmapped = country_mapping[country_mapping["mapping_status"].eq("excluded")].copy()
    country_report = [
        "# Country Mapping Report",
        "",
        f"Generated at: {utc_timestamp()}",
        "",
        "## Canonical Identifier",
        "",
        "The canonical identifier is ISO-3166 Alpha-3. The World Bank Countries API non-aggregate entries define the project country/economy spine.",
        "",
        "## Mapping Summary",
        "",
        markdown_table(mapping_summary, max_rows=120),
        "",
        "## Excluded Source Labels and Codes",
        "",
        markdown_table(
            unmapped[["source", "source_identifier", "source_label", "exclusion_reason"]].drop_duplicates().head(200),
            max_rows=200,
        ),
    ]
    output_paths["country_mapping_report"].write_text("\n".join(country_report) + "\n", encoding="utf-8")

    missing_report = [
        "# Missing Values Report",
        "",
        f"Generated at: {utc_timestamp()}",
        "",
        "Missing values are preserved as null/blank values. No imputation was performed.",
        "",
        markdown_table(missing_values, max_rows=120),
    ]
    output_paths["missing_values_report"].write_text("\n".join(missing_report) + "\n", encoding="utf-8")

    coverage = missing_values[["variable_name", "non_missing_count", "non_missing_pct", "anchor_2023_missing_pct"]].copy()
    excluded_countries = country_mapping[country_mapping["mapping_status"].eq("excluded")][
        ["source", "source_identifier", "source_label", "exclusion_reason"]
    ].drop_duplicates()
    audit = [
        "# Executive Data Audit",
        "",
        f"Generated at: {utc_timestamp()}",
        "",
        "## Final Dataset",
        "",
        f"- Final number of countries/economies: {master['iso3'].nunique():,}",
        f"- Final analytical year: {ANCHOR_YEAR}",
        f"- Historical years preserved: {master['year'].min()}-{master['year'].max()}",
        f"- Final rows: {len(master):,}",
        f"- Final variables: {len(master.columns):,}",
        "",
        "## Variables Available",
        "",
        markdown_table(inventory[["variable_name", "definition", "unit", "source", "transformation"]], max_rows=120),
        "",
        "## Coverage Per Variable",
        "",
        markdown_table(coverage, max_rows=120),
        "",
        "## Countries or Source Entities Excluded",
        "",
        "The master spine keeps canonical World Bank non-aggregate countries/economies. Source entities outside that spine, aggregates, and international transport categories were excluded from source merges.",
        "",
        markdown_table(excluded_countries.head(220), max_rows=220),
        "",
        "## Variables Removed",
        "",
        "No approved source variable required for the master dataset was removed. Sub-technology and sector fields not listed in the acquisition manual were retained only in raw files and were not promoted into the master table.",
    ]
    output_paths["executive_data_audit"].write_text("\n".join(audit) + "\n", encoding="utf-8")


def build_master_dataset() -> dict[str, Path]:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    COUNTRY_MAPPING_DIR.mkdir(parents=True, exist_ok=True)
    FEATURE_INVENTORY_PATH.parent.mkdir(parents=True, exist_ok=True)

    spine, wb_excluded = load_country_spine()
    countries = spine.drop_duplicates("iso3")
    valid_codes = canonical_codes(countries)
    wb_lookup = world_bank_name_lookup(countries)
    aliases = alias_map()

    source_frames = [
        load_world_bank_indicators(valid_codes),
        load_irena_capacity(wb_lookup, aliases, valid_codes),
        load_irena_generation(wb_lookup, aliases, valid_codes),
        load_edgar(valid_codes, aliases),
        parse_eia_bulk(valid_codes),
    ]
    master, merge_records = merge_sources(spine, source_frames)
    master = reorder_master(master)

    country_mapping = pd.concat([wb_excluded, *[source.mapping for source in source_frames]], ignore_index=True, sort=False)
    country_mapping = country_mapping.drop_duplicates().sort_values(["source", "source_label", "source_identifier"], na_position="last")

    inventory = feature_inventory()
    missing_values = missing_value_table(master)
    numeric_quality = numeric_quality_table(master)

    output_paths = {
        "master_csv": PROCESSED_DIR / "master_dataset.csv",
        "master_parquet": PROCESSED_DIR / "master_dataset.parquet",
        "country_concordance": COUNTRY_MAPPING_DIR / "country_concordance.csv",
        "feature_inventory": FEATURE_INVENTORY_PATH,
        "merge_report": REPORTS_DIR / "merge_report.md",
        "data_quality_report": REPORTS_DIR / "data_quality_report.md",
        "country_mapping_report": REPORTS_DIR / "country_mapping_report.md",
        "missing_values_report": REPORTS_DIR / "missing_values_report.md",
        "executive_data_audit": REPORTS_DIR / "executive_data_audit.md",
    }

    write_csv(output_paths["master_csv"], master)
    write_parquet(output_paths["master_parquet"], master)
    write_csv(output_paths["country_concordance"], country_mapping)
    write_csv(output_paths["feature_inventory"], inventory)
    write_reports(master, country_mapping, source_frames, merge_records, missing_values, numeric_quality, inventory, output_paths)

    return output_paths


def main() -> int:
    output_paths = build_master_dataset()
    print("Master dataset build completed.")
    for name, path in output_paths.items():
        print(f"{name}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
