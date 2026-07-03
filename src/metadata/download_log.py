"""Download log management."""

from __future__ import annotations

import csv
from pathlib import Path
from uuid import uuid4

from src.configuration import paths
from src.download.base import DownloadResult
from src.utilities.files import utc_timestamp


DOWNLOAD_LOG_PATH = paths.METADATA_DIR / "extraction_log" / "download_log.csv"

DOWNLOAD_LOG_COLUMNS = [
    "download_id",
    "source",
    "dataset",
    "source_url",
    "access_method",
    "download_started_at_utc",
    "download_completed_at_utc",
    "status",
    "raw_file_path",
    "file_size_bytes",
    "checksum_sha256",
    "notes",
]


def ensure_download_log(path: Path = DOWNLOAD_LOG_PATH) -> None:
    """Create the download log with the approved schema when absent."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.stat().st_size > 0:
        return
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(DOWNLOAD_LOG_COLUMNS)


def append_download_result(
    result: DownloadResult,
    started_at_utc: str,
    completed_at_utc: str | None = None,
    path: Path = DOWNLOAD_LOG_PATH,
) -> None:
    """Append a successful or failed acquisition result to the download log."""
    ensure_download_log(path)
    completed_at_utc = completed_at_utc or utc_timestamp()
    row = {
        "download_id": str(uuid4()),
        "source": result.source,
        "dataset": result.dataset,
        "source_url": result.source_url,
        "access_method": result.access_method,
        "download_started_at_utc": started_at_utc,
        "download_completed_at_utc": completed_at_utc,
        "status": result.status,
        "raw_file_path": str(result.destination),
        "file_size_bytes": result.file_size_bytes or "",
        "checksum_sha256": result.checksum_sha256,
        "notes": result.notes,
    }
    with path.open("a", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=DOWNLOAD_LOG_COLUMNS)
        writer.writerow(row)


def failed_download_result(
    source: str,
    dataset: str,
    source_url: str,
    access_method: str,
    notes: str,
) -> DownloadResult:
    """Create a failed DownloadResult suitable for logging."""
    return DownloadResult(
        source=source,
        dataset=dataset,
        destination=Path(""),
        source_url=source_url,
        access_method=access_method,
        status="failed",
        notes=notes,
    )

