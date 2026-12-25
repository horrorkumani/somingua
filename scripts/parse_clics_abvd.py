"""Parse CLICS4 / Concepticon / ABVD CSV exports into a Concepticon-aligned baseline table.

Usage:
    python3 scripts/parse_clics_abvd.py \
        --concepts path/to/clics_concepts.csv \
        --colex path/to/clics_colexifications.csv \
        --out data/clics_baseline.csv
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

TARGET_CONCEPTS = {
    "HEAD",
    "HEART",
    "LIVER",
    "STOMACH",
    "BELLY",
    "BRAIN",
    "LUNG",
    "KIDNEY",
    "GALLBLADDER",
}


def filter_colexifications(colex_csv: Path, out_csv: Path) -> int:
    """Filter a CLICS colexification CSV for rows involving target anatomical concepts."""
    matched = []
    with colex_csv.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row_text = " ".join(str(v).upper() for v in row.values())
            if any(concept in row_text for concept in TARGET_CONCEPTS):
                matched.append(row)

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    if matched:
        with out_csv.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(matched[0].keys()))
            writer.writeheader()
            writer.writerows(matched)
    return len(matched)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Filter CLICS4/ABVD exports for SOMINGUA target concepts.")
    parser.add_argument("--colex", type=Path, required=True, help="Path to CLICS colexifications CSV")
    parser.add_argument("--out", type=Path, default=Path("data/clics_baseline.csv"))
    args = parser.parse_args()
    count = filter_colexifications(args.colex, args.out)
    print(f"Wrote {count} filtered rows to {args.out}")
