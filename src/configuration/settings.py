"""Project acquisition settings and source-level constants."""

from __future__ import annotations


PROJECT_NAME = "Mapping the Global Energy Transition"
DEFAULT_START_YEAR = 2015
DEFAULT_END_YEAR = 2024
DEFAULT_MODEL_ANCHOR_YEAR = 2023

WORLD_BANK_API_BASE_URL = "https://api.worldbank.org/v2"
EIA_API_BASE_URL = "https://api.eia.gov/v2"

HTTP_TIMEOUT_SECONDS = 60
HTTP_RETRY_ATTEMPTS = 3
HTTP_RETRY_BACKOFF_SECONDS = 2
HTTP_USER_AGENT = (
    "global-energy-transition-data-acquisition/0.1 "
    "(consulting portfolio project)"
)

ALLOWED_DATA_EXTENSIONS = {
    ".csv",
    ".json",
    ".xlsx",
    ".xls",
    ".zip",
    ".pdf",
    ".txt",
    ".xml",
}

RAW_SOURCE_IDS = ("irena", "world_bank", "edgar", "eia")

WORLD_BANK_INDICATORS = {
    "NY.GDP.MKTP.KD": "GDP, constant local currency or constant USD depending on WDI metadata",
    "NY.GDP.PCAP.KD": "GDP per capita, constant USD",
    "SP.POP.TOTL": "Population, total",
    "EG.ELC.ACCS.ZS": "Access to electricity (% of population)",
}

IRENA_PXWEB_BASE_URL = "https://pxweb.irena.org/api/v1/en/IRENASTAT"
IRENA_POWER_PATH = "Power Capacity and Generation"
IRENA_CAPACITY_TABLE = "Country_ELECCAP_2026_H1_v-PX 1.px"
IRENA_GENERATION_TABLE = "Country_ELECGEN_2025_H2_v-PX 1.px"

IRENA_ACQUISITION_YEARS = tuple(str(year) for year in range(DEFAULT_START_YEAR, DEFAULT_END_YEAR + 1))

# PxWeb uses code values rather than display labels in POST selections.
IRENA_CAPACITY_RENEWABLE_TECH_CODES = tuple(str(code) for code in range(0, 16))
IRENA_GENERATION_RENEWABLE_TECH_CODES = tuple(str(code) for code in range(0, 13))

EDGAR_GHG_XLSX_URL = "https://edgar.jrc.ec.europa.eu/booklet/EDGAR_2025_GHG_booklet_2025.xlsx"
EIA_INTERNATIONAL_BULK_ZIP_URL = "https://www.eia.gov/opendata/bulk/INTL.zip"
