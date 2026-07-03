"""Validation checks for the data acquisition foundation."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

from src.configuration import paths, settings
from src.metadata.templates import TEMPLATES


IGNORED_CONTROL_FILENAMES = {".gitkeep", "README.md"}


@dataclass(frozen=True)
class ValidationMessage:
    """A validation message emitted by a check."""

    level: str
    message: str


def validate_required_directories() -> list[ValidationMessage]:
    messages: list[ValidationMessage] = []
    for directory in paths.REQUIRED_DIRECTORIES:
        if directory.exists() and directory.is_dir():
            messages.append(ValidationMessage("PASS", f"Directory exists: {directory}"))
        else:
            messages.append(ValidationMessage("FAIL", f"Missing directory: {directory}"))
    return messages


def validate_metadata_templates() -> list[ValidationMessage]:
    messages: list[ValidationMessage] = []
    for path, columns in TEMPLATES.items():
        if not path.exists():
            messages.append(ValidationMessage("FAIL", f"Missing metadata template: {path}"))
            continue
        header = path.read_text(encoding="utf-8").splitlines()[0].split(",")
        if header == columns:
            messages.append(ValidationMessage("PASS", f"Template schema valid: {path}"))
        else:
            messages.append(ValidationMessage("FAIL", f"Template schema mismatch: {path}"))
    return messages


def validate_downloaded_files() -> list[ValidationMessage]:
    messages: list[ValidationMessage] = []
    for source, directory in paths.RAW_SOURCE_DIRS.items():
        files = [
            path
            for path in directory.iterdir()
            if path.is_file() and path.name not in IGNORED_CONTROL_FILENAMES
        ]
        if files:
            messages.append(ValidationMessage("PASS", f"{source}: {len(files)} raw file(s) present."))
        else:
            messages.append(ValidationMessage("INFO", f"{source}: no raw files downloaded yet."))
    return messages


def validate_duplicate_filenames(root: Path = paths.DATA_DIR) -> list[ValidationMessage]:
    messages: list[ValidationMessage] = []
    seen: dict[str, list[Path]] = {}
    for path in root.rglob("*"):
        if path.is_file() and path.name not in IGNORED_CONTROL_FILENAMES:
            seen.setdefault(path.name, []).append(path)
    duplicates = {name: items for name, items in seen.items() if len(items) > 1}
    if not duplicates:
        return [ValidationMessage("PASS", "No duplicate filenames found under data/.")]
    for name, items in sorted(duplicates.items()):
        locations = "; ".join(str(item) for item in items)
        messages.append(ValidationMessage("WARN", f"Duplicate filename '{name}': {locations}"))
    return messages


def validate_supported_formats(root: Path = paths.RAW_DATA_DIR) -> list[ValidationMessage]:
    messages: list[ValidationMessage] = []
    unsupported: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file() or path.name in IGNORED_CONTROL_FILENAMES:
            continue
        if path.suffix.lower() not in settings.ALLOWED_DATA_EXTENSIONS:
            unsupported.append(path)
    if not unsupported:
        return [ValidationMessage("PASS", "All raw files use supported formats.")]
    for path in unsupported:
        messages.append(ValidationMessage("FAIL", f"Unsupported raw file format: {path}"))
    return messages


def run_all_checks() -> list[ValidationMessage]:
    """Run all validation checks."""
    return [
        *validate_required_directories(),
        *validate_metadata_templates(),
        *validate_downloaded_files(),
        *validate_duplicate_filenames(),
        *validate_supported_formats(),
    ]


def print_messages(messages: list[ValidationMessage], verbose: bool = False) -> None:
    """Print validation messages with concise defaults."""
    for item in messages:
        if verbose or item.level in {"FAIL", "WARN", "INFO"}:
            print(f"[{item.level}] {item.message}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate data acquisition foundation.")
    parser.add_argument("--verbose", action="store_true", help="Print PASS messages too.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    messages = run_all_checks()
    print_messages(messages, verbose=args.verbose)
    failures = [item for item in messages if item.level == "FAIL"]
    if failures:
        print(f"Validation completed with {len(failures)} failure(s).")
        return 1
    print("Validation completed successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
