"""High-level acquisition configuration object."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.configuration import paths, settings


@dataclass(frozen=True)
class AcquisitionConfig:
    """Shared configuration for data acquisition scripts."""

    project_root: Path
    start_year: int
    end_year: int
    model_anchor_year: int
    allowed_data_extensions: set[str]
    world_bank_api_base_url: str
    eia_api_base_url: str


CONFIG = AcquisitionConfig(
    project_root=paths.PROJECT_ROOT,
    start_year=settings.DEFAULT_START_YEAR,
    end_year=settings.DEFAULT_END_YEAR,
    model_anchor_year=settings.DEFAULT_MODEL_ANCHOR_YEAR,
    allowed_data_extensions=settings.ALLOWED_DATA_EXTENSIONS,
    world_bank_api_base_url=settings.WORLD_BANK_API_BASE_URL,
    eia_api_base_url=settings.EIA_API_BASE_URL,
)

