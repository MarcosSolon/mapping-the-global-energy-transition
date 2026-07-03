"""File and naming helpers for acquisition scripts."""

from __future__ import annotations

import json
import re
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_date_stamp() -> str:
    """Return an ISO-like UTC date stamp suitable for filenames."""
    return datetime.now(timezone.utc).strftime("%Y%m%d")


def utc_timestamp() -> str:
    """Return a UTC timestamp suitable for logs."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def slugify(value: str) -> str:
    """Convert a string into a conservative filename slug."""
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "_", value)
    return value.strip("_")


def ensure_parent_dir(path: Path) -> None:
    """Create the parent directory for a file path."""
    path.parent.mkdir(parents=True, exist_ok=True)


def file_size_bytes(path: Path) -> int:
    """Return file size in bytes."""
    return path.stat().st_size


def sha256_checksum(path: Path) -> str:
    """Return the SHA-256 checksum for a file."""
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: Path, payload: Any) -> None:
    """Write JSON with stable formatting."""
    ensure_parent_dir(path)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def write_bytes(path: Path, payload: bytes) -> None:
    """Write bytes to disk."""
    ensure_parent_dir(path)
    path.write_bytes(payload)
