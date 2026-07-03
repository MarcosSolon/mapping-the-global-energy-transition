"""Shared acquisition primitives."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.utilities.files import file_size_bytes, sha256_checksum, write_json


@dataclass(frozen=True)
class DownloadResult:
    """Summary of a completed download."""

    source: str
    dataset: str
    destination: Path
    source_url: str = ""
    access_method: str = ""
    records: int | None = None
    status: str = "success"
    checksum_sha256: str = ""
    file_size_bytes: int | None = None
    notes: str = ""


def completed_download_result(
    source: str,
    dataset: str,
    destination: Path,
    source_url: str,
    access_method: str,
    records: int | None = None,
    notes: str = "",
) -> DownloadResult:
    """Build a DownloadResult with checksum and file size metadata."""
    return DownloadResult(
        source=source,
        dataset=dataset,
        destination=destination,
        source_url=source_url,
        access_method=access_method,
        records=records,
        status="success",
        checksum_sha256=sha256_checksum(destination),
        file_size_bytes=file_size_bytes(destination),
        notes=notes,
    )


def save_json_payload(destination: Path, payload: Any) -> DownloadResult:
    """Persist a JSON payload and return a generic result."""
    write_json(destination, payload)
    return DownloadResult(
        source="unknown",
        dataset=destination.stem,
        destination=destination,
    )
