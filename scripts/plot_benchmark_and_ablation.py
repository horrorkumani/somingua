#!/usr/bin/env python3
"""
Generate standalone 300-DPI publication figures for SOMINGUA Step 4:
  - fig15_benchmark_stratification_matrix.png
  - fig16_offline_pipeline_verification.png
  - (optional, when live LLM ablation summary is passed via --live-summary):
    fig17_live_ablation_comparison.png

Strict project visualization rules:
  - Always 1 standalone full-size plot per PNG file (never multi-panel A/B/C)
  - Sequential numbering (fig15, fig16, fig17...) with zero a/b/c suffixes.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt

import matplotlib as _mpl_scale
_mpl_scale.rcParams.update({
    "font.size": 13.5,
    "axes.titlesize": 15.0,
    "axes.labelsize": 13.5,
    "xtick.labelsize": 12.5,
    "ytick.labelsize": 12.5,
    "legend.fontsize": 12.0,
})
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
EVAL_DIR = BASE_DIR / "eval_outputs"
FIG_DIR = BASE_DIR / "figures"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#334155",
    "axes.linewidth": 0.9,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def plot_fig15_benchmark_matrix() -> Path:
    test_items = json.loads((DATA_DIR / "eval_benchmark_test.json").read_text(encoding="utf-8"))
    langs = ["Vietnamese", "Mandarin", "English", "French", "Turkish", "Indonesian"]
    tasks = ["idiom_translation", "tcm_disambiguation", "factuality_abstention"]
    task_labels = [
        "Idiom & Nuance\nTranslation\n(n = 20)",
        "Everyday vs. TCM\nDisambiguation\n(n = 20)",
        "Factuality & Honest\nAbstention\n(n = 20)",
    ]

    mat = np.zeros((len(langs), len(tasks)), dtype=int)
    miss_mat = np.zeros((len(langs), len(tasks)), dtype=int)
    for it in test_items:
        i = langs.index(it["language"])
        j = tasks.index(it["task_type"])
        mat[i, j] += 1
        if it["missing_expected"]:
            miss_mat[i, j] += 1

    fig, ax = plt.subplots(figsize=(9.5, 6.2), dpi=300)
    im = ax.imshow(mat, cmap="YlGnBu", vmin=0, vmax=5.5, aspect="auto")

    ax.set_xticks(range(len(tasks)))
    ax.set_xticklabels(task_labels, fontsize=15.2, fontweight="bold", color="#0f172a")
    ax.set_yticks(range(len(langs)))
    ax.set_yticklabels([f"{lg} (n = {mat[i].sum()})" for i, lg in enumerate(langs)], fontsize=15.2, fontweight="bold", color="#0f172a")

    for i in range(len(langs)):
        for j in range(len(tasks)):
            val = mat[i, j]
            mval = miss_mat[i, j]
            txt_color = "white" if val >= 4 else "#0f172a"
            ax.text(
                j, i,
                f"{val} items\n({mval} missing-flag)",
                ha="center", va="center",
                fontsize=14.5, fontweight="bold", color=txt_color,
            )

    # Subtle grid borders between cells
    ax.set_xticks(np.arange(-0.5, len(tasks), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(langs), 1), minor=True)
    ax.grid(which="minor", color="white", linestyle="-", linewidth=2.5)
    ax.tick_params(which="minor", bottom=False, left=False)

    cbar = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.04)
    cbar.set_label("Held-Out Test Items per Cell", fontsize=13.8, color="#334155")

    organ_n = len({x["target_concept"] for x in test_items})
    tcm_n = sum(1 for x in test_items if x["tcm_trap"])
    miss_n = sum(1 for x in test_items if x["missing_expected"])
    ax.set_title(
        "SOMINGUA Frozen Held-Out Extrinsic Benchmark Stratification (n = 60)",
        fontsize=16.5, fontweight="bold", color="#0f172a", pad=16,
    )
    fig.text(
        0.5, 0.018,
        f"Balanced across 6 languages (10 each) × 3 tasks (20 each) | All {organ_n} anatomical anchors covered\n"
        f"{tcm_n} TCM-conflation traps | {miss_n} missing-evidence / coverage-gap items (+ 12 separate dev items)",
        ha="center", fontsize=12.7, color="#475569", style="italic", linespacing=1.35,
    )

    plt.tight_layout(rect=[0, 0.075, 1, 1])
    out = FIG_DIR / "fig15_benchmark_stratification_matrix.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def plot_fig16_offline_verification() -> Path:
    summary = json.loads((EVAL_DIR / "ablation_summary_offline_test.json").read_text(encoding="utf-8"))
    m = summary["conditions"]["full_somingua"]["metrics"]
    by_task = summary["conditions"]["full_somingua"]["by_task"]

    labels = [
        "Composite Pass\n(All 4 Criteria)",
        "Citation Fidelity\n(0% Hallucinated IDs)",
        "3-Level Separation\n(0% TCM Conflation)",
        "Honest Abstention\n(Missing / Gap Flags)",
        "Ground-Truth Fact\nRecall (≥ 50% Facts)",
        "Task 1: Idiom &\nNuance Translation",
        "Task 2: Everyday vs.\nTCM Disambiguation",
        "Task 3: Factuality &\nHonest Abstention",
    ]
    entries = [
        m["composite_pass"],
        m["citation_pass"],
        m["three_level_pass"],
        m["abstention_pass"],
        m["fact_pass"],
        by_task["idiom_translation"]["composite_pass"],
        by_task["tcm_disambiguation"]["composite_pass"],
        by_task["factuality_abstention"]["composite_pass"],
    ]

    means = [e["mean"] * 100 for e in entries]
    err_lo = [max(0.0, (e["mean"] - e["ci_low"]) * 100) for e in entries]
    err_hi = [max(0.0, (e["ci_high"] - e["mean"]) * 100) for e in entries]
    colors = [
        "#0f766e", "#1d4ed8", "#1d4ed8", "#1d4ed8", "#1d4ed8",
        "#64748b", "#64748b", "#64748b",
    ]

    fig, ax = plt.subplots(figsize=(10.5, 6.8), dpi=300)
    y = np.array([0.0, 1.0, 2.0, 3.0, 4.0, 5.5, 6.5, 7.5])
    ax.barh(y, means, color=colors, height=0.62, edgecolor="#1e293b", linewidth=0.6, alpha=0.92)
    ax.errorbar(
        means, y, xerr=[err_lo, err_hi],
        fmt="none", ecolor="#0f172a", elinewidth=1.4, capsize=4, capthick=1.2,
    )

    ax.axhline(4.65, color="#94a3b8", linestyle="--", linewidth=1.1)
    ax.text(1.5, 4.98, "Breakdown by Task Category (Composite Pass, n = 20 each)", fontsize=13.1, color="#334155", fontweight="bold")

    for yi, val, e in zip(y, means, entries):
        x_pos = max(val, e["ci_high"] * 100) + 2.2
        ci_str = f"{val:.1f}%  [95% CI: {e['ci_low']*100:.1f}–{e['ci_high']*100:.1f}%]"
        ax.text(x_pos, yi, ci_str, va="center", ha="left", fontsize=13.1, fontweight="bold", color="#0f172a")

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=13.8, color="#0f172a")
    ax.invert_yaxis()
    ax.set_xlim(0, 138)
    ax.set_xlabel("Pass Rate (%) with 10,000-Resample Bootstrap 95% CI", fontsize=14.5, fontweight="bold", color="#0f172a")
    ax.grid(axis="x", linestyle=":", alpha=0.6, color="#cbd5e1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.set_title(
        "SOMINGUA Deterministic Pipeline Verification on Held-Out Benchmark (n = 60)",
        fontsize=16.5, fontweight="bold", color="#0f172a", pad=14,
    )
    fig.text(
        0.5, 0.015,
        "Offline deterministic retrieval + validator audit (0% hallucinated IDs, 0% TCM conflation).\n"
        "Live 3-condition LLM ablation runs via run_extrinsic_ablation.py --provider gemini|ollama.",
        ha="center", fontsize=12.4, color="#475569", style="italic", linespacing=1.35,
    )

    plt.tight_layout(rect=[0, 0.075, 1, 1])
    out = FIG_DIR / "fig16_offline_pipeline_verification.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def plot_fig17_live_ablation(summary_path: Path) -> Path:
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    conds = [c for c in ("standalone", "skills_only", "full_somingua") if c in summary["conditions"]]
    cond_labels = {
        "standalone": "Standalone LLM\n(No Skills / No Retrieval)",
        "skills_only": "LLM + 3 SKILL.md\n(No Retrieval Tools)",
        "full_somingua": "Full SOMINGUA\n(Retrieval + Skills + Validator)",
    }
    metrics = ["composite_pass", "citation_pass", "three_level_pass", "abstention_pass"]
    m_labels = ["Composite\nPass", "Citation\nFidelity", "3-Level\nSeparation", "Honest\nAbstention"]
    palette = {"standalone": "#94a3b8", "skills_only": "#f59e0b", "full_somingua": "#0f766e"}

    fig, ax = plt.subplots(figsize=(10.2, 6.0), dpi=300)
    x = np.arange(len(metrics))
    width = 0.25

    for k, cond in enumerate(conds):
        vals = [summary["conditions"][cond]["metrics"][m]["mean"] * 100 for m in metrics]
        lo = [max(0.0, (summary["conditions"][cond]["metrics"][m]["mean"] - summary["conditions"][cond]["metrics"][m]["ci_low"]) * 100) for m in metrics]
        hi = [max(0.0, (summary["conditions"][cond]["metrics"][m]["ci_high"] - summary["conditions"][cond]["metrics"][m]["mean"]) * 100) for m in metrics]
        offset = (k - (len(conds) - 1) / 2) * width
        ax.bar(x + offset, vals, width, label=cond_labels[cond], color=palette[cond], edgecolor="#1e293b", linewidth=0.6)
        ax.errorbar(x + offset, vals, yerr=[lo, hi], fmt="none", ecolor="#0f172a", elinewidth=1.2, capsize=3)
        for xi, v in zip(x + offset, vals):
            ax.text(xi, v + 2.5, f"{v:.1f}%", ha="center", va="bottom", fontsize=11.7, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(m_labels, fontsize=14.5, fontweight="bold")
    ax.set_ylim(0, 118)
    ax.set_ylabel("Pass Rate (%) with Bootstrap 95% CI", fontsize=14.5, fontweight="bold")
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="white", edgecolor="#cbd5e1", loc="upper left", fontsize=12.7)

    mc = summary.get("mcnemar_pairwise", {}).get("full_somingua_vs_standalone", {}).get("composite_pass", {})
    p_note = f" | Paired McNemar (Full vs. Standalone Composite): exact p = {mc.get('exact_p_value', 'N/A')}" if mc else ""
    ax.set_title(
        f"SOMINGUA 3-Condition Extrinsic Ablation ({summary.get('model', '')}, n = {summary.get('n_items', 60)})",
        fontsize=16.5, fontweight="bold", pad=14,
    )
    fig.text(0.5, 0.015, f"10,000-resample Bootstrap 95% CIs{p_note}", ha="center", fontsize=12.4, color="#475569", style="italic")

    plt.tight_layout(rect=[0, 0.04, 1, 1])
    out = FIG_DIR / "fig17_live_ablation_comparison.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live-summary", default="", help="Optional path to live LLM ablation_summary_*.json to generate fig17")
    args = parser.parse_args()

    FIG_DIR.mkdir(parents=True, exist_ok=True)
    f15 = plot_fig15_benchmark_matrix()
    f16 = plot_fig16_offline_verification()
    print(f"Generated: {f15.name}, {f16.name}")
    if args.live_summary:
        f17 = plot_fig17_live_ablation(Path(args.live_summary))
        print(f"Generated: {f17.name}")


if __name__ == "__main__":
    main()
