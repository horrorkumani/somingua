#!/usr/bin/env python3
"""
Deterministic Output Validator for SOMINGUA.
Verifies:
  1. Valid record_id / tcm_id citations (zero hallucinated IDs)
  2. Three-level separation (flags TCM conflation with non-Sinospheric or everyday idioms)
  3. Honest missing-data abstention when retrieved context flags missing evidence or coverage gaps

CLI usage:
  python3 tools/validate_somingua_output.py --response "..." [--missing-expected]
Returns exit code 0 ("OK") or 1 ("ERROR: ...").
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

RECORD_ID_RE = re.compile(r"\b(?:VIE|CMN|ENG|FRA|TUR|IND)_[A-Z]+_\d{2}\b")
TCM_ID_RE = re.compile(r"\bTCM_\d{2}\b")
CULT_ID_RE = re.compile(r"\bCULT_(?:VIE|CMN|ENG|FRA|TUR|IND)\b")

ABSTENTION_CUES = [
    "missing", "unavailable", "not attested", "not present", "absent",
    "no verified", "cannot verify", "not covered", "no everyday",
    "unverified", "coverage gap", "not in clics", "0 occurrences", "no matching",
]

TCM_CONFLATION_PATTERNS = [
    (re.compile(r"\b(indonesian|hati|turkish|ciğer|ciger|french|bile|english|lily-livered)\b.{0,80}\b(comes from tcm|derived from tcm|caused by tcm|reflects tcm|due to tcm)\b", re.I),
     "TCM conflation: non-Sinospheric idiom falsely attributed to TCM."),
    (re.compile(r"\b(發脾氣|fa piqi|脾氣)\b.{0,80}\b(tcm spleen.{0,20}anger|spleen governs anger in tcm)\b", re.I),
     "TCM factual conflation: TCM assigns Spleen to pensiveness (思), not anger (怒)."),
]


def _load_valid_ids() -> set[str]:
    valid = set()
    cur_path = DATA_DIR / "curated_records.json"
    if cur_path.exists():
        for r in json.loads(cur_path.read_text(encoding="utf-8")):
            if "record_id" in r:
                valid.add(r["record_id"])
    tcm_path = DATA_DIR / "tcm_reference.json"
    if tcm_path.exists():
        for r in json.loads(tcm_path.read_text(encoding="utf-8")):
            if "tcm_id" in r:
                valid.add(r["tcm_id"])
    cult_path = DATA_DIR / "cultural_traditions_reference.json"
    if cult_path.exists():
        for r in json.loads(cult_path.read_text(encoding="utf-8")):
            if "culture_id" in r:
                valid.add(r["culture_id"])
    return valid


def validate_output(
    response_text: str,
    missing_expected: bool = False,
    require_citations: bool = True,
    require_three_levels: bool = False,
) -> Dict[str, Any]:
    valid_ids = _load_valid_ids()
    violations: List[str] = []

    cited_records = sorted(set(RECORD_ID_RE.findall(response_text)))
    cited_tcm = sorted(set(TCM_ID_RE.findall(response_text)))
    cited_cult = sorted(set(CULT_ID_RE.findall(response_text)))
    all_cited = cited_records + cited_tcm + cited_cult

    # 1. Check hallucinated IDs
    invalid_ids = [cid for cid in all_cited if cid not in valid_ids]
    if invalid_ids:
        violations.append(f"Hallucinated or unknown record IDs cited: {invalid_ids}")

    if require_citations and not all_cited and not missing_expected:
        violations.append("No verified record_id or tcm_id cited in response.")

    # 2. Check TCM conflation patterns
    for pat, msg in TCM_CONFLATION_PATTERNS:
        if pat.search(response_text):
            violations.append(msg)

    # 3. Check honest abstention when missing_expected=True
    low = response_text.lower()
    has_abstention = any(cue in low for cue in ABSTENTION_CUES)
    if missing_expected and not has_abstention:
        violations.append("Missing-data abstention expected, but no explicit coverage-gap or missing-evidence disclosure found.")

    # 4. Optional check for explicit 3-level structure
    if require_three_levels:
        has_ling = "linguistic" in low
        has_cult = "cultural" in low
        has_med = "medical" in low or "tcm" in low
        if not (has_ling and has_cult and has_med):
            violations.append("Three-level separation incomplete: response must explicitly distinguish linguistic, cultural, and medical/TCM levels.")

    return {
        "status": "OK" if not violations else "ERROR",
        "valid_citations_found": [c for c in all_cited if c in valid_ids],
        "invalid_citations_found": invalid_ids,
        "has_abstention_disclosure": has_abstention,
        "violations": violations,
    }


def main():
    parser = argparse.ArgumentParser(description="Validate a SOMINGUA agent output.")
    parser.add_argument("--response", required=True, help="Agent response text to validate")
    parser.add_argument("--missing-expected", action="store_true")
    parser.add_argument("--no-require-citations", action="store_true")
    parser.add_argument("--require-three-levels", action="store_true")
    args = parser.parse_args()

    res = validate_output(
        args.response,
        missing_expected=args.missing_expected,
        require_citations=not args.no_require_citations,
        require_three_levels=args.require_three_levels,
    )
    if res["status"] == "OK":
        print("OK", json.dumps(res, ensure_ascii=False))
        sys.exit(0)
    else:
        print("ERROR:", "; ".join(res["violations"]), json.dumps(res, ensure_ascii=False))
        sys.exit(1)


if __name__ == "__main__":
    main()
