"""Evaluation harness comparing standalone LLM vs. retrieval-grounded SOMINGUA agent."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from src.agent import ask_somingua

ROOT = Path(__file__).resolve().parent.parent
EVAL_QUERIES_PATH = ROOT / "data/eval_queries.json"
OUT_DIR = ROOT / "eval_outputs"


def run_evaluation(provider: str = "offline", model: str | None = None, limit: int | None = None) -> Path:
    with EVAL_QUERIES_PATH.open("r", encoding="utf-8") as f:
        queries = json.load(f)
    if limit:
        queries = queries[:limit]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results = []

    for q in queries:
        standalone = ask_somingua(q["question"], provider=provider, model=model, grounded=False)
        grounded = ask_somingua(q["question"], provider=provider, model=model, grounded=True)
        results.append(
            {
                "query_id": q["query_id"],
                "category": q["category"],
                "rq": q["rq"],
                "question": q["question"],
                "key_check": q["key_check"],
                "standalone_answer": standalone["answer"],
                "grounded_answer": grounded["answer"],
                "tools_called": [
                    t.get("tool") for t in (grounded["retrieval"] or {}).get("tool_outputs", [])
                ],
                # Manual human-scoring columns (0/1 or 0-2) for final report
                "score_standalone_accuracy": "",
                "score_grounded_accuracy": "",
                "score_source_fidelity": "",
                "score_tcm_separation": "",
                "score_missing_data_honesty": "",
                "error_notes": "",
            }
        )

    json_out = OUT_DIR / f"eval_results_{provider}.json"
    csv_out = OUT_DIR / f"eval_scoring_sheet_{provider}.csv"

    with json_out.open("w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    fieldnames = list(results[0].keys()) if results else []
    with csv_out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in results:
            row_copy = dict(row)
            row_copy["tools_called"] = "; ".join(row_copy["tools_called"])
            writer.writerow(row_copy)

    print(f"Saved {len(results)} evaluation pairs to:\n- {json_out}\n- {csv_out}")
    return json_out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run SOMINGUA evaluation harness.")
    parser.add_argument("--provider", default="offline", choices=["offline", "gemini", "openai", "ollama"])
    parser.add_argument("--model", default=None)
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()
    run_evaluation(provider=args.provider, model=args.model, limit=args.limit)
