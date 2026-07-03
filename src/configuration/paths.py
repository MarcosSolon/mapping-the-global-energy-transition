"""Centralized project path definitions.

All paths are resolved from the project root. The root can be overridden with
ENERGY_TRANSITION_PROJECT_ROOT when running scripts from another working
directory.
"""

from __future__ import annotations

import os
from pathlib import Path


PROJECT_ROOT_ENV_VAR = "ENERGY_TRANSITION_PROJECT_ROOT"


def get_project_root() -> Path:
    """Return the repository root without hardcoding an absolute path."""
    configured_root = os.getenv(PROJECT_ROOT_ENV_VAR)
    if configured_root:
        return Path(configured_root).expanduser().resolve()
    return Path(__file__).resolve().parents[2]


PROJECT_ROOT = get_project_root()

DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
INTERIM_DATA_DIR = DATA_DIR / "interim"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
METADATA_DIR = DATA_DIR / "metadata"
QUALITY_DIR = DATA_DIR / "quality"
EXTERNAL_DATA_DIR = DATA_DIR / "external"

RAW_SOURCE_DIRS = {
    "irena": RAW_DATA_DIR / "irena",
    "world_bank": RAW_DATA_DIR / "world_bank",
    "edgar": RAW_DATA_DIR / "edgar",
    "eia": RAW_DATA_DIR / "eia",
}

REQUIRED_DIRECTORIES = (
    DATA_DIR,
    RAW_DATA_DIR,
    RAW_SOURCE_DIRS["irena"],
    RAW_SOURCE_DIRS["world_bank"],
    RAW_SOURCE_DIRS["edgar"],
    RAW_SOURCE_DIRS["eia"],
    INTERIM_DATA_DIR,
    INTERIM_DATA_DIR / "cleaned_source_tables",
    INTERIM_DATA_DIR / "country_mapping",
    INTERIM_DATA_DIR / "unit_standardized",
    PROCESSED_DATA_DIR,
    PROCESSED_DATA_DIR / "master_country_year",
    PROCESSED_DATA_DIR / "model_input",
    PROCESSED_DATA_DIR / "dashboard_input",
    METADATA_DIR,
    METADATA_DIR / "source_inventory",
    METADATA_DIR / "extraction_log",
    METADATA_DIR / "data_lineage",
    METADATA_DIR / "variable_catalog",
    QUALITY_DIR,
    QUALITY_DIR / "validation_reports",
    QUALITY_DIR / "missing_value_reports",
    QUALITY_DIR / "coverage_reports",
    EXTERNAL_DATA_DIR,
    EXTERNAL_DATA_DIR / "reference_country_codes",
    EXTERNAL_DATA_DIR / "licenses",
    PROJECT_ROOT / "notebooks",
    PROJECT_ROOT / "src",
    PROJECT_ROOT / "reports",
    PROJECT_ROOT / "powerbi",
    PROJECT_ROOT / "website",
    PROJECT_ROOT / "assets",
    PROJECT_ROOT / "docs",
    PROJECT_ROOT / "scripts",
    PROJECT_ROOT / "tests",
    PROJECT_ROOT / "config",
)


def resolve_project_path(*parts: str) -> Path:
    """Resolve a path relative to the configured project root."""
    return PROJECT_ROOT.joinpath(*parts).resolve()


def ensure_required_directories() -> None:
    """Create required directories if they are missing."""
    for directory in REQUIRED_DIRECTORIES:
        directory.mkdir(parents=True, exist_ok=True)

