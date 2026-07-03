"""Print manual download instructions for sources without stable scripted acquisition."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.download.edgar import MANUAL_DOWNLOAD_INSTRUCTIONS as EDGAR_INSTRUCTIONS
from src.download.irena import MANUAL_DOWNLOAD_INSTRUCTIONS as IRENA_INSTRUCTIONS


def main() -> int:
    parser = argparse.ArgumentParser(description="Show manual source download instructions.")
    parser.add_argument("source", choices=("irena", "edgar", "all"))
    args = parser.parse_args()
    if args.source in {"irena", "all"}:
        print(IRENA_INSTRUCTIONS)
    if args.source == "all":
        print()
    if args.source in {"edgar", "all"}:
        print(EDGAR_INSTRUCTIONS)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

