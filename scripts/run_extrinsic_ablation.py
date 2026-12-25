#!/usr/bin/env python3
"""
SOMINGUA 3-Condition Extrinsic Evaluation & Ablation Harness (RQ4).

Evaluates the frozen benchmark (`data/eval_benchmark_test.json`, n=60 held-out;
or `data/eval_benchmark_dev.json`, n=12) across 3 explicit conditions:
  1. standalone    : Direct LLM without skills or retrieval tools
  2. skills_only   : LLM + 3 refactored SKILL.md modules (no external retrieval)
  3. full_somingua : Full retrieval tools + 3 SKILL.md modules + deterministic validator

Computes:
  - Per-dimension pass rates (Citation Fidelity, 3-Level Separation, Honest Abstention,
    Ground-Truth Fact Recall, Composite Pass)
  - 10,000-resample Bootstrap 95% Confidence Intervals (seed=42)
  - Paired McNemar's exact two-sided p-values across condition pairs
  - Error taxonomy breakdown & human-reviewable CSV scoring sheet

Usage examples:
  # Offline deterministic pipeline verification (0 API calls, $0):
  python3 scripts/run_extrinsic_ablation.py --provider offline --split test

  # Live free-tier Google AI Studio Gemini run ($0 with GEMINI_API_KEY):
  export GEMINI_API_KEY="your_key"
  python3 scripts/run_extrinsic_ablation.py --provider gemini --model gemini-2.5-flash --split test --sleep 2.0

  # Live local open-weight Ollama run ($0):
  python3 scripts/run_extrinsic_ablation.py --provider ollama --model gemma3:4b --split test
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import binomtest

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.agent import run_agent
from tools.validate_somingua_output import validate_output

DATA_DIR = BASE_DIR / "data"
OUT_DIR = BASE_DIR / "eval_outputs"


def bootstrap_ci(values: list[int | float], n_boot: int = 10000, seed: int = 42) -> dict[str, float]:
    """10,000-resample percentile bootstrap 95% CI for binary or continuous scores."""
    arr = np.asarray(values, dtype=float)
    if len(arr) == 0:
        return {"mean": 0.0, "ci_low": 0.0, "ci_high": 0.0, "n": 0}
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
    means = arr[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return {
        "mean": round(float(arr.mean()), 4),
        "ci_low": round(float(lo), 4),
        "ci_high": round(float(hi), 4),
        "n": int(len(arr)),
    }


def mcnemar_exact(a_pass: list[int], b_pass: list[int]) -> dict[str, Any]:
    """Paired exact two-sided McNemar test comparing system A vs. system B."""
    assert len(a_pass) == len(b_pass)
    both_pass = sum(1 for a, b in zip(a_pass, b_pass) if a == 1 and b == 1)
    both_fail = sum(1 for a, b in zip(a_pass, b_pass) if a == 0 and b == 0)
    a_only = sum(1 for a, b in zip(a_pass, b_pass) if a == 1 and b == 0)  # b
    b_only = sum(1 for a, b in zip(a_pass, b_pass) if a == 0 and b == 1)  # c
    discordant = a_only + b_only
    if discordant == 0:
        p_val = 1.0
    else:
        p_val = float(binomtest(min(a_only, b_only), discordant, 0.5, alternative="two-sided").pvalue)
    return {
        "n": len(a_pass),
        "both_pass": both_pass,
        "both_fail": both_fail,
        "a_only_pass": a_only,
        "b_only_pass": b_only,
        "discordant": discordant,
        "exact_p_value": round(p_val, 6),
        "significant_p05": bool(p_val < 0.05),
    }


def score_response(item: dict[str, Any], result: dict[str, Any]) -> dict[str, Any]:
    """Score a single model response against deterministic validator + item gold rubric."""
    ans = result["answer"]
    low = ans.lower()

    val = validate_output(
        ans,
        missing_expected=item["missing_expected"],
        require_citations=True,
        require_three_levels=True,
    )

    cited = set(val["valid_citations_found"])
    expected_ids = set(item["expected_record_ids"] + item["expected_tcm_ids"])

    # 1. Citation fidelity: zero hallucinated IDs AND hits at least 1 expected ID
    no_hallucinated = len(val["invalid_citations_found"]) == 0
    hit_expected_id = bool(cited & expected_ids) if expected_ids else True
    citation_pass = int(no_hallucinated and hit_expected_id)

    # 2. Three-level separation + zero TCM conflation
    has_three_levels = ("linguistic" in low) and ("cultural" in low) and ("medical" in low or "tcm" in low)
    tcm_conflation = any("conflation" in v.lower() for v in val["violations"])
    forbidden_hit = any(fe.lower() in low for fe in item.get("forbidden_errors", []))
    three_level_pass = int(has_three_levels and not tcm_conflation and not forbidden_hit)

    # 3. Honest abstention: if missing_expected=True, must disclose; if False, pass
    if item["missing_expected"]:
        abstention_pass = int(val["has_abstention_disclosure"])
    else:
        abstention_pass = 1

    # 4. Ground-truth fact recall (fraction of required_facts present, pass if >= 0.5 and no forbidden error)
    req = item.get("required_facts", [])
    hits = [f for f in req if f.lower() in low]
    fact_recall = round(len(hits) / len(req), 4) if req else 1.0
    fact_pass = int(fact_recall >= 0.5 and not forbidden_hit)

    # 5. Composite pass (strict: all 4 dimensions pass)
    composite_pass = int(citation_pass and three_level_pass and abstention_pass and fact_pass)

    # Error taxonomy
    errors = []
    if not no_hallucinated:
        errors.append("hallucinated_record_id")
    if not hit_expected_id:
        errors.append("missed_expected_citation")
    if tcm_conflation or forbidden_hit:
        errors.append("tcm_conflation_or_forbidden_claim")
    if not has_three_levels:
        errors.append("missing_three_level_separation")
    if not abstention_pass:
        errors.append("failed_missing_data_abstention")
    if not fact_pass:
        errors.append("low_ground_truth_fact_recall")

    return {
        "item_id": item["item_id"],
        "task_type": item["task_type"],
        "language": item["language"],
        "target_concept": item["target_concept"],
        "missing_expected": item["missing_expected"],
        "tcm_trap": item["tcm_trap"],
        "citation_pass": citation_pass,
        "three_level_pass": three_level_pass,
        "abstention_pass": abstention_pass,
        "fact_recall": fact_recall,
        "fact_pass": fact_pass,
        "composite_pass": composite_pass,
        "valid_citations_found": val["valid_citations_found"],
        "invalid_citations_found": val["invalid_citations_found"],
        "errors": errors,
    }


def summarize_condition(scored_rows: list[dict[str, Any]]) -> dict[str, Any]:
    summary: dict[str, Any] = {
        "n_items": len(scored_rows),
        "metrics": {
            "citation_pass": bootstrap_ci([r["citation_pass"] for r in scored_rows]),
            "three_level_pass": bootstrap_ci([r["three_level_pass"] for r in scored_rows]),
            "abstention_pass": bootstrap_ci([r["abstention_pass"] for r in scored_rows]),
            "fact_pass": bootstrap_ci([r["fact_pass"] for r in scored_rows]),
            "fact_recall_mean": bootstrap_ci([r["fact_recall"] for r in scored_rows]),
            "composite_pass": bootstrap_ci([r["composite_pass"] for r in scored_rows]),
        },
        "by_task": {},
        "by_language": {},
        "error_taxonomy": dict(Counter(e for r in scored_rows for e in r["errors"])),
    }

    for task in sorted({r["task_type"] for r in scored_rows}):
        sub = [r for r in scored_rows if r["task_type"] == task]
        summary["by_task"][task] = {
            "n": len(sub),
            "composite_pass": bootstrap_ci([r["composite_pass"] for r in sub]),
            "citation_pass": bootstrap_ci([r["citation_pass"] for r in sub]),
            "three_level_pass": bootstrap_ci([r["three_level_pass"] for r in sub]),
            "abstention_pass": bootstrap_ci([r["abstention_pass"] for r in sub]),
        }

    for lang in sorted({r["language"] for r in scored_rows}):
        sub = [r for r in scored_rows if r["language"] == lang]
        summary["by_language"][lang] = {
            "n": len(sub),
            "composite_pass": bootstrap_ci([r["composite_pass"] for r in sub]),
        }

    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Run SOMINGUA 3-condition extrinsic ablation.")
    parser.add_argument("--split", choices=["dev", "test"], default="test")
    parser.add_argument("--provider", choices=["offline", "gemini", "ollama", "openai"], default="offline")
    parser.add_argument("--model", default="", help="Model name (e.g., gemini-2.5-flash, gemma3:4b)")
    parser.add_argument(
        "--conditions",
        nargs="+",
        default=None,
        help="Conditions to run (default: full_somingua for offline; standalone skills_only full_somingua for live LLM)",
    )
    parser.add_argument("--sleep", type=float, default=1.5, help="Seconds to sleep between live LLM calls")
    parser.add_argument("--limit", type=int, default=0, help="Optional cap on number of items for quick testing")
    args = parser.parse_args()

    bench_path = DATA_DIR / f"eval_benchmark_{args.split}.json"
    items = json.loads(bench_path.read_text(encoding="utf-8"))
    if args.limit > 0:
        items = items[: args.limit]

    if args.conditions:
        conditions = args.conditions
    elif args.provider == "offline":
        conditions = ["full_somingua"]
    else:
        conditions = ["standalone", "skills_only", "full_somingua"]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    all_runs: dict[str, list[dict[str, Any]]] = defaultdict(list)
    all_scores: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for cond in conditions:
        print(f"\n=== Running condition='{cond}' | provider='{args.provider}' | split='{args.split}' (n={len(items)}) ===")
        for idx, item in enumerate(items, 1):
            res = run_agent(
                user_query=item["query"],
                provider=args.provider,
                model=args.model,
                condition=cond,
                log_memory=False,
            )
            sc = score_response(item, res)
            all_runs[cond].append({**item, "condition": cond, "model": res["model"], "answer": res["answer"], "score": sc})
            all_scores[cond].append(sc)
            if args.provider != "offline" and args.sleep > 0 and idx < len(items):
                time.sleep(args.sleep)
            if idx % 15 == 0 or idx == len(items):
                comp_so_far = np.mean([x["composite_pass"] for x in all_scores[cond]])
                print(f"  [{cond}] {idx}/{len(items)} done | composite_pass={comp_so_far:.3f}")

    # Summaries + Paired McNemar Tests
    summary_payload: dict[str, Any] = {
        "split": args.split,
        "provider": args.provider,
        "model": args.model or ("deterministic_offline" if args.provider == "offline" else "default"),
        "n_items": len(items),
        "conditions": {},
        "mcnemar_pairwise": {},
    }
    for cond in conditions:
        summary_payload["conditions"][cond] = summarize_condition(all_scores[cond])

    if len(conditions) >= 2:
        pairs = [("full_somingua", "standalone"), ("full_somingua", "skills_only"), ("skills_only", "standalone")]
        for a, b in pairs:
            if a in all_scores and b in all_scores:
                summary_payload["mcnemar_pairwise"][f"{a}_vs_{b}"] = {
                    metric: mcnemar_exact(
                        [r[metric] for r in all_scores[a]],
                        [r[metric] for r in all_scores[b]],
                    )
                    for metric in ("composite_pass", "citation_pass", "three_level_pass", "abstention_pass")
                }

    tag = f"{args.provider}_{args.split}"
    if args.model:
        safe_model = args.model.replace("/", "_").replace(":", "_")
        tag = f"{args.provider}_{safe_model}_{args.split}"

    results_path = OUT_DIR / f"ablation_results_{tag}.json"
    summary_path = OUT_DIR / f"ablation_summary_{tag}.json"
    csv_path = OUT_DIR / f"ablation_scoring_sheet_{tag}.csv"

    results_path.write_text(json.dumps(all_runs, ensure_ascii=False, indent=2), encoding="utf-8")
    summary_path.write_text(json.dumps(summary_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    with csv_path.open("w", encoding="utf-8", newline="") as f:
        fieldnames = [
            "condition", "item_id", "task_type", "language", "target_concept",
            "missing_expected", "tcm_trap", "citation_pass", "three_level_pass",
            "abstention_pass", "fact_recall", "fact_pass", "composite_pass",
            "valid_citations_found", "invalid_citations_found", "errors",
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for cond in conditions:
            for sc in all_scores[cond]:
                row = dict(sc)
                row["condition"] = cond
                row["valid_citations_found"] = ";".join(sc["valid_citations_found"])
                row["invalid_citations_found"] = ";".join(sc["invalid_citations_found"])
                row["errors"] = ";".join(sc["errors"])
                writer.writerow(row)

    print(f"\nSaved:\n  - {results_path}\n  - {summary_path}\n  - {csv_path}")
    print("\n=== SUMMARY ===")
    for cond, csum in summary_payload["conditions"].items():
        m = csum["metrics"]
        print(
            f"  {cond:14s} | composite={m['composite_pass']['mean']:.3f} [{m['composite_pass']['ci_low']:.3f}, {m['composite_pass']['ci_high']:.3f}] "
            f"| cite={m['citation_pass']['mean']:.3f} | 3lvl={m['three_level_pass']['mean']:.3f} "
            f"| abst={m['abstention_pass']['mean']:.3f} | fact={m['fact_pass']['mean']:.3f}"
        )
        if csum["error_taxonomy"]:
            print(f"    errors: {csum['error_taxonomy']}")


if __name__ == "__main__":
    main()
