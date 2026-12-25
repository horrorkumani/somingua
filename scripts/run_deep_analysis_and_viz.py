#!/usr/bin/env python3
"""
SOMINGUA Deep Quantitative Data Analysis & Publication-Grade Visualization Suite.
Computes rigorous typological, intra-national, literary-vs-TCM, KG, and Concepticon
statistics from verified primary datasets and outputs 8 high-res (300 DPI) figures
plus a full JSON statistics summary.
"""

import csv
import io
import json
import math
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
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
import matplotlib.patches as mpatches
import networkx as nx
import numpy as np
from scipy.spatial.distance import jensenshannon, cosine
from scipy.stats import chi2_contingency, fisher_exact

csv.field_size_limit(10**7)

ROOT = Path("/working_dir/c_9b90c1decff1b968/artifacts/file_generation/ttl=63d/intermediate")
SOMINGUA = ROOT / "somingua"
DATA_DIR = SOMINGUA / "data"
EVAL_DIR = SOMINGUA / "eval_outputs"
FIG_DIR = SOMINGUA / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
CLICS4_ZIP = ROOT / "clics4_raw" / "clics4-v1.0.zip"

# Cohesive academic palette
NAVY = "#1B365D"
TEAL = "#2A7B76"
TERRA = "#C85A32"
AMBER = "#D99B26"
PLUM = "#6B4C7A"
SLATE = "#4A5568"
LIGHT_BG = "#F8FAFC"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#CBD5E0",
    "axes.linewidth": 0.8,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})


def load_clics4_raw_maps():
    """Load CLICS4 languages and colexification language-level occurrences directly from zip."""
    with zipfile.ZipFile(CLICS4_ZIP) as z:
        with z.open("clics-clics4-4b8ae9b/cldf/languages.csv") as lf:
            langs = {r["ID"]: r for r in csv.DictReader(io.TextIOWrapper(lf, encoding="utf-8"))}
        with z.open("clics-clics4-4b8ae9b/cldf/colexifications.csv.zip") as zf:
            with zipfile.ZipFile(io.BytesIO(zf.read())) as inner:
                cname = inner.namelist()[0]
                with inner.open(cname) as cf:
                    colex = list(csv.DictReader(io.TextIOWrapper(cf, encoding="utf-8")))
    return langs, colex


def canonicalize_organ(raw: str) -> str:
    s = raw.upper()
    if "HEART" in s or "LÒNG" in s or "TÂM" in s or "GÖNÜL" in s or "YÜREK" in s or "KALP" in s or "CŒUR" in s or "HATI" in s:
        if "HATI" in s:
            return "LIVER/HATI"
        return "HEART/MIND"
    if "HEAD" in s or "ĐẦU" in s or "BAŞ" in s or "TÊTE" in s or "KEPALA" in s:
        return "HEAD"
    if "LIVER" in s or "GAN" in s or "CİĞER" in s or "FOIE" in s:
        return "LIVER/HATI"
    if "GALL" in s or "BILE" in s or "MẬT" in s or "膽" in s:
        return "GALLBLADDER/BILE"
    if "STOMACH" in s or "DẠ" in s or "ESTOMAC" in s or "胃" in s or "MİDE" in s:
        return "STOMACH"
    if "BELLY" in s or "BỤNG" in s or "VENTRE" in s or "PERUT" in s or "KARIN" in s or "肚" in s or "腹" in s:
        return "BELLY"
    if "INTESTIN" in s or "GUT" in s or "RUỘT" in s or "腸" in s or "BAĞIRSAK" in s:
        return "INTESTINES/GUTS"
    if "BRAIN" in s or "NÃO" in s or "CERVEAU" in s or "BEYİN" in s or "OTAK" in s:
        return "BRAIN"
    if "LUNG" in s or "PHỔI" in s or "POUMON" in s or "肺" in s:
        return "LUNG"
    if "KIDNEY" in s or "THẬN" in s or "REIN" in s or "腎" in s or "BÖBREK" in s:
        return "KIDNEY"
    if "SPLEEN" in s or "脾" in s or "RATE" in s or "TỲ" in s:
        return "SPLEEN"
    if "BLOOD" in s or "MÁU" in s or "KAN" in s or "SANG" in s or "血" in s:
        return "BLOOD"
    return "OTHER"


def parse_lang_ids(val: str):
    if not val:
        return []
    return [x.strip() for x in re.split(r"[;\s,]+", val.strip()) if x.strip()]


def main():
    stats = {}

    # Load CLICS4 raw languages & colexifications
    langs, colex_rows = load_clics4_raw_maps()
    total_varieties = len(langs)
    austro_ids = {lid for lid, info in langs.items() if info.get("Family") in ("Austronesian", "aust1307")}
    non_austro_ids = set(langs.keys()) - austro_ids

    # Map pair -> set of language IDs (Varieties column)
    pair_to_varids = {}
    for row in colex_rows:
        ca = row.get("Concept_A") or row.get("ConceptA") or ""
        cb = row.get("Concept_B") or row.get("ConceptB") or ""
        if not ca and "Name" in row and "/" in row["Name"]:
            ca, cb = row["Name"].split("/", 1)
        pair_key = f"{ca}/{cb}"
        var_str = row.get("Varieties") or row.get("Languages") or ""
        vids = {x.replace("clics4-", "") for x in parse_lang_ids(var_str)}
        # Match against langs keys if possible
        pair_to_varids[pair_key] = (vids, row)

    def find_pair(a, b):
        for k in (f"{a}/{b}", f"{b}/{a}"):
            if k in pair_to_varids:
                return k, pair_to_varids[k]
        return None, (set(), None)

    # =========================================================================
    # FIG 1: Macroarea Colexification Heatmap + Chi-Square
    # =========================================================================
    target_pairs = [
        ("STOMACH", "BELLY"),
        ("HEART", "SOUL"),
        ("HEART", "LIVER"),
        ("BRAIN", "MIND"),
        ("HEAD", "CHIEFTAIN"),
        ("INTESTINES", "BELLY"),
        ("CHEST", "HEART"),
        ("LUNG", "LIVER"),
    ]
    macroareas = ["Africa", "Eurasia", "Papunesia", "North America", "South America", "Australia"]
    macro_totals = Counter(info.get("Macroarea", "") for info in langs.values())

    matrix_counts = []
    matrix_pct = []
    pair_labels = []
    macro_stats_dict = {}

    for a, b in target_pairs:
        pkey, (vids, row) = find_pair(a, b)
        if not pkey:
            continue
        pair_labels.append(f"{a} / {b}")
        row_counts = []
        row_pcts = []
        for m in macroareas:
            c = sum(1 for vid in vids if langs.get(vid, {}).get("Macroarea") == m)
            row_counts.append(c)
            denom = macro_totals[m] or 1
            row_pcts.append(100.0 * c / denom)
        matrix_counts.append(row_counts)
        matrix_pct.append(row_pcts)
        macro_stats_dict[f"{a}/{b}"] = {m: row_counts[i] for i, m in enumerate(macroareas)}

    mat_counts_np = np.array(matrix_counts)
    mat_pct_np = np.array(matrix_pct)
    chi2, p_val, dof, _ = chi2_contingency(mat_counts_np)
    stats["fig1_macroarea_chi2"] = {
        "pairs": pair_labels,
        "macroareas": macroareas,
        "macroarea_variety_totals": {m: macro_totals[m] for m in macroareas},
        "counts": macro_stats_dict,
        "chi2": round(float(chi2), 4),
        "dof": int(dof),
        "p_value": float(p_val),
    }

    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    im = ax.imshow(mat_pct_np, cmap="YlGnBu", aspect="auto")
    ax.set_xticks(range(len(macroareas)))
    ax.set_xticklabels([f"{m}\n(n={macro_totals[m]})" for m in macroareas], fontsize=13.1)
    ax.set_yticks(range(len(pair_labels)))
    ax.set_yticklabels(pair_labels, fontsize=13.8, fontweight="bold")
    for i in range(len(pair_labels)):
        for j in range(len(macroareas)):
            pct = mat_pct_np[i, j]
            cnt = mat_counts_np[i, j]
            color = "white" if pct > mat_pct_np.max() * 0.55 else "#1A202C"
            ax.text(j, i, f"{pct:.1f}%\n({cnt})", ha="center", va="center", color=color, fontsize=11.7, fontweight="bold" if cnt >= 15 else "normal")
    cbar = plt.colorbar(im, ax=ax, shrink=0.85)
    cbar.set_label("Prevalence (% of Macroarea Varieties)", fontsize=13.1)
    ax.set_title(
        f"Global Macroarea Distribution of Embodied Organ Colexifications (CLICS⁴ v1.0, N={total_varieties:,} varieties)\n"
        f"Independence Test: χ² = {chi2:.2f}, df = {dof}, p = {p_val:.2e}",
        fontsize=15.9, fontweight="bold", pad=14, color=NAVY
    )
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig1_macroarea_colexification_heatmap.png")
    plt.close(fig)

    # =========================================================================
    # FIG 2: Global Geographic World Map of Key Embodied Colexifications
    # =========================================================================
    fig, ax = plt.subplots(figsize=(12.5, 6.2))
    # Plot background of all CLICS4 languages lightly
    all_lons, all_lats = [], []
    for info in langs.values():
        try:
            la, lo = float(info["Latitude"]), float(info["Longitude"])
            all_lats.append(la)
            all_lons.append(lo)
        except (ValueError, KeyError):
            continue
    ax.scatter(all_lons, all_lats, s=6, c="#E2E8F0", alpha=0.65, label=f"All CLICS⁴ varieties (n={len(all_lats):,})", zorder=1)

    map_pairs = [
        ("STOMACH", "BELLY", NAVY, "o", 26),
        ("HEART", "SOUL", TERRA, "^", 38),
        ("INTESTINES", "BELLY", TEAL, "s", 34),
        ("HEART", "LIVER", AMBER, "D", 42),
        ("BRAIN", "MIND", PLUM, "P", 44),
    ]
    map_counts = {}
    for a, b, col, marker, sz in map_pairs:
        pkey, (vids, _) = find_pair(a, b)
        plons, plats = [], []
        for vid in vids:
            info = langs.get(vid, {})
            try:
                la, lo = float(info["Latitude"]), float(info["Longitude"])
                plats.append(la)
                plons.append(lo)
            except (ValueError, KeyError):
                continue
        map_counts[f"{a}/{b}"] = len(plats)
        ax.scatter(plons, plats, s=sz, c=col, marker=marker, alpha=0.82, edgecolors="white", linewidths=0.4,
                   label=f"{a}/{b} (n={len(plats)})", zorder=3)

    ax.set_xlim(-175, 185)
    ax.set_ylim(-58, 78)
    ax.axhline(0, color="#CBD5E0", linestyle="--", linewidth=0.7, zorder=0)
    ax.grid(True, linestyle=":", alpha=0.45, zorder=0)
    ax.set_xlabel("Longitude (°)", fontsize=13.8)
    ax.set_ylabel("Latitude (°)", fontsize=13.8)
    ax.set_title(
        "Geographic Clustering (Sprachbünde) of Major Anatomical Colexifications Worldwide (CLICS⁴ v1.0)",
        fontsize=16.5, fontweight="bold", pad=12, color=NAVY
    )
    ax.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.92, fontsize=12.4, ncol=2)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig2_global_organ_map.png")
    plt.close(fig)
    stats["fig2_map_geolocated_counts"] = map_counts

    # =========================================================================
    # FIG 3: Austronesian vs Non-Austronesian Odds Ratio Forest Plot
    # =========================================================================
    fisher_results = []
    for a, b in target_pairs:
        pkey, (vids, _) = find_pair(a, b)
        if not pkey:
            continue
        a_yes = len(vids & austro_ids)
        a_no = len(austro_ids) - a_yes
        na_yes = len(vids & non_austro_ids)
        na_no = len(non_austro_ids) - na_yes
        odds_r, p_f = fisher_exact([[a_yes, a_no], [na_yes, na_no]])
        # Haldane-Anscombe correction for 95% CI on log(OR)
        aa, ab, ba, bb = a_yes + 0.5, a_no + 0.5, na_yes + 0.5, na_no + 0.5
        log_or = math.log((aa * bb) / (ab * ba))
        se = math.sqrt(1/aa + 1/ab + 1/ba + 1/bb)
        ci_low = math.exp(log_or - 1.96 * se)
        ci_high = math.exp(log_or + 1.96 * se)
        fisher_results.append({
            "pair": f"{a}/{b}",
            "austro_yes": a_yes,
            "non_austro_yes": na_yes,
            "odds_ratio": round(float(odds_r), 4),
            "ci_low": round(ci_low, 4),
            "ci_high": round(ci_high, 4),
            "p_value": float(p_f),
        })

    fisher_results.sort(key=lambda x: x["odds_ratio"])
    stats["fig3_austronesian_fisher"] = {
        "austronesian_n": len(austro_ids),
        "non_austronesian_n": len(non_austro_ids),
        "tests": fisher_results,
    }

    fig, ax = plt.subplots(figsize=(10.2, 5.4))
    y_pos = np.arange(len(fisher_results))
    for i, r in enumerate(fisher_results):
        or_plot = max(r["odds_ratio"], 0.02)
        col = TEAL if r["odds_ratio"] > 1 and r["p_value"] < 0.05 else (TERRA if r["odds_ratio"] < 1 and r["p_value"] < 0.05 else SLATE)
        ax.errorbar(
            or_plot, i,
            xerr=[[max(0, or_plot - r["ci_low"])], [max(0, r["ci_high"] - or_plot)]],
            fmt="o", color=col, ecolor=col, elinewidth=2, capsize=4, markersize=8
        )
        sig = "***" if r["p_value"] < 0.001 else ("**" if r["p_value"] < 0.01 else ("*" if r["p_value"] < 0.05 else "ns"))
        ax.text(
            max(r["ci_high"], or_plot) * 1.15, i,
            f"OR={r['odds_ratio']:.2f} (p={r['p_value']:.1e}, {sig})  [AN:{r['austro_yes']} vs Non-AN:{r['non_austro_yes']}]",
            va="center", fontsize=11.7, color="#1A202C"
        )
    ax.axvline(1.0, color="#1A202C", linestyle="--", linewidth=1.1)
    ax.set_xscale("log")
    ax.set_xlim(0.015, 500)
    ax.set_yticks(y_pos)
    ax.set_yticklabels([r["pair"] for r in fisher_results], fontsize=13.8, fontweight="bold")
    ax.set_xlabel("Odds Ratio (Log Scale) — Left (<1): Depleted in Austronesian | Right (>1): Enriched in Austronesian", fontsize=13.1)
    ax.set_title(
        f"Austronesian (n={len(austro_ids)}) vs. Non-Austronesian (n={len(non_austro_ids)}) Embodied Colexification Enrichment\n"
        "Fisher's Exact Tests with 95% Confidence Intervals (CLICS⁴ v1.0)",
        fontsize=15.9, fontweight="bold", pad=12, color=NAVY
    )
    ax.grid(True, axis="x", linestyle=":", alpha=0.5)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig3_austronesian_odds_ratios.png")
    plt.close(fig)

    # =========================================================================
    # FIG 4: Intra-National & Minority Language Comparison Panel
    # =========================================================================
    with open(DATA_DIR / "clics4_anatomical_forms.csv", encoding="utf-8") as f:
        clics_forms = list(csv.DictReader(f))

    india_vars = defaultdict(set)
    vn_vars = defaultdict(set)
    for r in clics_forms:
        try:
            la, lo = float(r["Latitude"]), float(r["Longitude"])
        except (ValueError, KeyError):
            continue
        fam = r["Family"] or "Unclassified"
        if fam == "sino1245":
            fam = "Sino-Tibetan"
        elif fam == "indo1319":
            fam = "Indo-European"
        elif fam == "aust1305":
            fam = "Austronesian"
        elif fam == "taik1256":
            fam = "Tai-Kadai"

        if 7.5 <= la <= 35.5 and 68.0 <= lo <= 97.5:
            india_vars[fam].add(r["Language_Name"])
        if 8.5 <= la <= 23.4 and 102.1 <= lo <= 109.5:
            vn_vars[fam].add(r["Language_Name"])

    india_counts = sorted([(k, len(v)) for k, v in india_vars.items()], key=lambda x: -x[1])[:6]
    vn_counts = sorted([(k, len(v)) for k, v in vn_vars.items()], key=lambda x: -x[1])[:6]

    # ABVD Formosan vs Indonesian/Malay cognacy diversity per concept
    with open(DATA_DIR / "abvd_anatomical_forms.csv", encoding="utf-8") as f:
        abvd_rows = list(csv.DictReader(f))

    formosan_cog = defaultdict(set)
    indo_cog = defaultdict(set)
    for r in abvd_rows:
        gloss = r["Concepticon_Gloss"]
        cog = (r["Cognacy"] or "").strip()
        if not cog:
            continue
        if r["Is_Formosan"] == "yes":
            formosan_cog[gloss].add(cog)
        if r["Is_Indonesian_Malay"] == "yes":
            indo_cog[gloss].add(cog)

    abvd_concepts = sorted(set(formosan_cog.keys()) | set(indo_cog.keys()))
    stats["fig4_intranational_contrasts"] = {
        "india_families_clics4": dict(india_counts),
        "vietnam_families_clics4": dict(vn_counts),
        "abvd_unique_cognate_sets_formosan": {c: len(formosan_cog[c]) for c in abvd_concepts},
        "abvd_unique_cognate_sets_indonesian_malay": {c: len(indo_cog[c]) for c in abvd_concepts},
    }

    fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.8))
    # Panel A: India
    ax = axes[0]
    labels_i = [x[0] for x in india_counts][::-1]
    vals_i = [x[1] for x in india_counts][::-1]
    ax.barh(labels_i, vals_i, color=NAVY, alpha=0.88)
    for idx, v in enumerate(vals_i):
        ax.text(v + 2, idx, str(v), va="center", fontsize=12.4, fontweight="bold")
    ax.set_title("A. India / South Asia (CLICS⁴)\nCross-Family Intra-National Diversity", fontsize=14.5, fontweight="bold", color=NAVY)
    ax.set_xlabel("Distinct Varieties")
    ax.set_xlim(0, max(vals_i) * 1.18)

    # Panel B: Vietnam
    ax = axes[1]
    labels_v = [x[0] for x in vn_counts][::-1]
    vals_v = [x[1] for x in vn_counts][::-1]
    ax.barh(labels_v, vals_v, color=TEAL, alpha=0.88)
    for idx, v in enumerate(vals_v):
        ax.text(v + 0.4, idx, str(v), va="center", fontsize=12.4, fontweight="bold")
    ax.set_title("B. Vietnam Region (CLICS⁴)\n5 Co-Territorial Language Families", fontsize=14.5, fontweight="bold", color=NAVY)
    ax.set_xlabel("Distinct Varieties")
    ax.set_xlim(0, max(vals_v) * 1.2)

    # Panel C: Taiwan Formosan vs Indonesian/Malay ABVD Cognate Diversity
    ax = axes[2]
    x = np.arange(len(abvd_concepts))
    w = 0.38
    f_vals = [len(formosan_cog[c]) for c in abvd_concepts]
    m_vals = [len(indo_cog[c]) for c in abvd_concepts]
    ax.bar(x - w/2, f_vals, width=w, color=TERRA, label="Taiwan Formosan (80 varieties)")
    ax.bar(x + w/2, m_vals, width=w, color=AMBER, label="Indonesian / Malay")
    ax.set_xticks(x)
    ax.set_xticklabels(abvd_concepts, rotation=35, ha="right", fontsize=11.7)
    ax.set_ylabel("Unique Cognate Sets (ABVD)")
    ax.set_title("C. Intra-Austronesian Divergence (ABVD)\nTaiwan Formosan vs. Indonesian/Malay", fontsize=14.5, fontweight="bold", color=NAVY)
    ax.legend(fontsize=11.5, loc="upper right")

    fig.suptitle("Tier 2 Typological Contrasts: Intra-National & Intra-Family Anatomical Diversity", fontsize=16.5, fontweight="bold", color=NAVY, y=1.02)
    fig.subplots_adjust(wspace=0.38)
    fig.savefig(FIG_DIR / "fig4_intranational_family_contrasts.png")
    plt.close(fig)

    # =========================================================================
    # FIG 5: 6-Language Classic Literary Corpus Organ Heatmap
    # =========================================================================
    with open(DATA_DIR / "classic_corpus_attestations.csv", encoding="utf-8") as f:
        lit_rows = list(csv.DictReader(f))

    langs_order = ["Mandarin", "English", "Vietnamese", "Turkish", "French", "Indonesian"]
    organs_order = ["HEART/MIND", "HEAD", "LIVER/HATI", "BELLY", "STOMACH", "GALLBLADDER/BILE", "INTESTINES/GUTS", "BRAIN", "LUNG", "KIDNEY", "SPLEEN"]

    lit_counts = np.zeros((len(langs_order), len(organs_order)), dtype=int)
    for r in lit_rows:
        lang = r["language"]
        org = canonicalize_organ(r["body_concept"])
        if lang in langs_order and org in organs_order:
            lit_counts[langs_order.index(lang), organs_order.index(org)] += 1

    row_sums = lit_counts.sum(axis=1, keepdims=True)
    lit_pct = np.divide(lit_counts * 100.0, np.where(row_sums == 0, 1, row_sums))

    stats["fig5_literary_corpus_matrix"] = {
        "total_rows": len(lit_rows),
        "languages": langs_order,
        "organs": organs_order,
        "counts": {langs_order[i]: {organs_order[j]: int(lit_counts[i, j]) for j in range(len(organs_order))} for i in range(len(langs_order))},
    }

    fig, ax = plt.subplots(figsize=(12.2, 5.4))
    im = ax.imshow(lit_pct, cmap="OrRd", aspect="auto")
    ax.set_xticks(range(len(organs_order)))
    ax.set_xticklabels(organs_order, rotation=32, ha="right", fontsize=13.1, fontweight="bold")
    ax.set_yticks(range(len(langs_order)))
    ax.set_yticklabels([f"{l} (n={int(row_sums[i,0])})" for i, l in enumerate(langs_order)], fontsize=13.8, fontweight="bold")
    for i in range(len(langs_order)):
        for j in range(len(organs_order)):
            cnt = lit_counts[i, j]
            pct = lit_pct[i, j]
            color = "white" if pct > lit_pct.max() * 0.55 else "#1A202C"
            ax.text(j, i, f"{cnt}\n({pct:.0f}%)" if cnt > 0 else "0", ha="center", va="center", color=color, fontsize=11.5, fontweight="bold" if cnt >= 10 else "normal")
    cbar = plt.colorbar(im, ax=ax, shrink=0.85)
    cbar.set_label("Share of Language's Literary Attestations (%)", fontsize=13.1)
    ax.set_title(
        f"6-Language Classic Literary & Dictionary Corpus: Anatomical Distribution (N={len(lit_rows)} verbatim attestations)",
        fontsize=16.5, fontweight="bold", pad=12, color=NAVY
    )
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig5_literary_corpus_organ_heatmap.png")
    plt.close(fig)

    # =========================================================================
    # FIG 6: RQ3 Quantitative Test — Everyday Literary vs. TCM Divergence
    # =========================================================================
    with open(DATA_DIR / "truyen_kieu_organ_counts.json", encoding="utf-8") as f:
        tk = json.load(f)
    tk_counts = tk["organ_line_counts"]

    # Compare 5-Zang + Gallbladder/Intestines distribution across:
    # (1) TCM-marked Mandarin (Huangdi Neijing + MoEDict TCM) vs (2) Non-TCM Mandarin Poetry/Canon vs (3) Vietnamese Classic Lit
    zang_bins = ["HEART/MIND", "LIVER/HATI", "SPLEEN", "LUNG", "KIDNEY", "GALLBLADDER/BILE", "INTESTINES/GUTS"]
    dist_tcm = Counter()
    dist_zh_lit = Counter()
    dist_vi_lit = Counter()

    for r in lit_rows:
        org = canonicalize_organ(r["body_concept"])
        if org not in zang_bins:
            continue
        work = r["author_and_work"]
        if r["language"] == "Mandarin":
            if "Huangdi Neijing" in work or "TCM" in work or "素問" in work:
                dist_tcm[org] += 1
            else:
                dist_zh_lit[org] += 1
        elif r["language"] == "Vietnamese":
            dist_vi_lit[org] += 1

    # Also add MoEDict TCM-marked entries
    with open(DATA_DIR / "moedict_mandarin_idioms.json", encoding="utf-8") as f:
        moe = json.load(f)
    for item in moe if isinstance(moe, list) else moe.get("entries", []):
        if item.get("has_tcm_reference") or item.get("tcm_marked"):
            org = canonicalize_organ(item.get("body_concept", "") + " " + item.get("term", ""))
            if org in zang_bins:
                dist_tcm[org] += 1

    v_tcm = np.array([dist_tcm[b] for b in zang_bins], dtype=float)
    v_zh = np.array([dist_zh_lit[b] for b in zang_bins], dtype=float)
    v_vi = np.array([dist_vi_lit[b] for b in zang_bins], dtype=float)

    p_tcm = v_tcm / max(v_tcm.sum(), 1)
    p_zh = v_zh / max(v_zh.sum(), 1)
    p_vi = v_vi / max(v_vi.sum(), 1)

    jsd_tcm_zh = float(jensenshannon(p_tcm, p_zh))
    jsd_tcm_vi = float(jensenshannon(p_tcm, p_vi))
    cos_tcm_zh = float(1.0 - cosine(v_tcm, v_zh)) if v_tcm.sum() > 0 and v_zh.sum() > 0 else 0.0
    cos_tcm_vi = float(1.0 - cosine(v_tcm, v_vi)) if v_tcm.sum() > 0 and v_vi.sum() > 0 else 0.0

    stats["fig6_rq3_tcm_vs_literary"] = {
        "bins": zang_bins,
        "tcm_counts": {b: int(dist_tcm[b]) for b in zang_bins},
        "zh_literary_counts": {b: int(dist_zh_lit[b]) for b in zang_bins},
        "vi_literary_counts": {b: int(dist_vi_lit[b]) for b in zang_bins},
        "jsd_tcm_vs_zh_lit": round(jsd_tcm_zh, 4),
        "jsd_tcm_vs_vi_lit": round(jsd_tcm_vi, 4),
        "cosine_tcm_vs_zh_lit": round(cos_tcm_zh, 4),
        "cosine_tcm_vs_vi_lit": round(cos_tcm_vi, 4),
        "truyen_kieu_total_lines": tk["total_verse_lines_parsed"],
        "truyen_kieu_organ_counts": tk_counts,
    }

    fig, axes = plt.subplots(1, 2, figsize=(13.8, 5.2))
    # Panel A: Truyện Kiều vernacular vs Sino-Vietnamese vs anatomical
    ax = axes[0]
    tk_items = sorted(tk_counts.items(), key=lambda x: x[1])
    tk_labels = [k for k, _ in tk_items]
    tk_vals = [v for _, v in tk_items]
    tk_colors = [TERRA if "lòng" in k else (AMBER if "tâm" in k else (SLATE if v == 0 else NAVY)) for k, v in tk_items]
    ax.barh(tk_labels, tk_vals, color=tk_colors, alpha=0.9)
    for idx, v in enumerate(tk_vals):
        ax.text(v + 1.8, idx, str(v), va="center", fontsize=12.4, fontweight="bold")
    ax.set_xlim(0, max(tk_vals) * 1.15)
    ax.set_xlabel("Verse Lines Containing Term (Total = 2,605 lines)")
    ax.set_title("A. Truyện Kiều (Nguyễn Du): Vernacular vs. Anatomical\nlòng (122) >> tâm (16) > ruột (12) > gan (10) | tim (0)", fontsize=14.5, fontweight="bold", color=NAVY)

    # Panel B: TCM vs Mandarin Literary vs Vietnamese Literary
    ax = axes[1]
    x = np.arange(len(zang_bins))
    w = 0.26
    ax.bar(x - w, p_tcm * 100, width=w, color=PLUM, label=f"TCM Canon / Marked (n={int(v_tcm.sum())})")
    ax.bar(x, p_zh * 100, width=w, color=NAVY, label=f"Mandarin Literary (n={int(v_zh.sum())})")
    ax.bar(x + w, p_vi * 100, width=w, color=TEAL, label=f"Vietnamese Literary (n={int(v_vi.sum())})")
    ax.set_xticks(x)
    short_bins = ["HEART/\nMIND", "LIVER/\nHATI", "SPLEEN", "LUNG", "KIDNEY", "GALL/\nBILE", "GUTS/\nINTEST."]
    ax.set_xticklabels(short_bins, fontsize=11.7, fontweight="bold")
    ax.set_ylabel("Proportion of Attestations (%)")
    ax.set_title(
        f"B. RQ3 Alignment Test: TCM Theory vs. Literary Usage\n"
        f"TCM↔ZH: JSD={jsd_tcm_zh:.2f}, cos={cos_tcm_zh:.2f} | TCM↔VI: JSD={jsd_tcm_vi:.2f}, cos={cos_tcm_vi:.2f}",
        fontsize=14.5, fontweight="bold", color=NAVY
    )
    ax.legend(fontsize=11.7, loc="upper right")
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig6_tcm_vs_literary_divergence.png")
    plt.close(fig)

    # =========================================================================
    # FIG 7: Knowledge Graph Topology & Betweenness Centrality
    # =========================================================================
    with open(EVAL_DIR / "somingua_kg.json", encoding="utf-8") as f:
        kg_data = json.load(f)
    with open(EVAL_DIR / "intrinsic_stats_summary.json", encoding="utf-8") as f:
        intr = json.load(f)

    G = nx.Graph()
    for n in kg_data.get("nodes", []):
        G.add_node(n["id"], **{k: v for k, v in n.items() if k != "id"})
    for e in kg_data.get("edges", kg_data.get("links", [])):
        G.add_edge(e["source"], e["target"], **{k: v for k, v in e.items() if k not in ("source", "target")})

    btw = nx.betweenness_centrality(G)
    deg = dict(G.degree())
    top_btw = sorted(btw.items(), key=lambda x: -x[1])[:12]

    fig, axes = plt.subplots(1, 2, figsize=(14.0, 5.8), gridspec_kw={"width_ratios": [1.35, 1.0]})
    # Left: Network plot
    ax = axes[0]
    pos = nx.spring_layout(G, k=0.42, iterations=60, seed=42)
    type_colors = {
        "organ": TERRA,
        "core_organ": TERRA,
        "body_part": TERRA,
        "concept": NAVY,
        "semantic_domain": TEAL,
        "emotion": TEAL,
        "language": AMBER,
        "tcm": PLUM,
    }
    node_cols = []
    node_sizes = []
    for nid, attrs in G.nodes(data=True):
        ntype = str(attrs.get("type", attrs.get("node_type", "concept"))).lower()
        col = SLATE
        for k, c in type_colors.items():
            if k in ntype:
                col = c
                break
        node_cols.append(col)
        node_sizes.append(65 + 900 * btw.get(nid, 0))

    nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.22, edge_color="#718096", width=0.8)
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=node_cols, node_size=node_sizes, alpha=0.88, edgecolors="white", linewidths=0.5)
    # Label top 14 hubs
    top_hubs = {nid for nid, _ in sorted(btw.items(), key=lambda x: -x[1])[:14]}
    labels = {nid: G.nodes[nid].get("label", str(nid)).split(":")[-1] for nid in top_hubs}
    nx.draw_networkx_labels(G, pos, labels=labels, ax=ax, font_size=8, font_weight="bold", font_color="#1A202C")
    q_val = intr.get("knowledge_graph", {}).get("louvain_modularity_Q", 0.5488)
    ax.set_title(
        f"A. SOMINGUA Typed Multi-Layer Knowledge Graph\n({G.number_of_nodes()} nodes, {G.number_of_edges()} edges, Louvain Q = {q_val:.4f})",
        fontsize=14.5, fontweight="bold", color=NAVY
    )
    ax.axis("off")

    # Right: Betweenness centrality
    ax = axes[1]
    b_labels = [G.nodes[nid].get("label", str(nid)).split(":")[-1] for nid, _ in top_btw][::-1]
    b_vals = [val for _, val in top_btw][::-1]
    ax.barh(b_labels, b_vals, color=NAVY, alpha=0.88)
    for idx, v in enumerate(b_vals):
        ax.text(v + 0.008, idx, f"{v:.3f}", va="center", fontsize=11.7, fontweight="bold")
    ax.set_xlim(0, max(b_vals) * 1.2)
    ax.set_xlabel("Betweenness Centrality")
    ax.set_title("B. Top-12 Structural Hubs in Knowledge Graph\n(Semantic Bridges Across Languages & Domains)", fontsize=14.5, fontweight="bold", color=NAVY)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig7_kg_network_and_centrality.png")
    plt.close(fig)

    # =========================================================================
    # FIG 8: Concepticon Cross-Resource Coverage & Honest Gap Audit
    # =========================================================================
    with open(DATA_DIR / "concepticon_summary.json", encoding="utf-8") as f:
        csum = json.load(f)

    fields_ord = ["The body", "Emotions and values", "Sense perception", "Cognition", "Religion and belief"]
    c_tot = [csum["counts_by_semantic_field"][f]["concepticon_total"] for f in fields_ord]
    c_clics = [csum["counts_by_semantic_field"][f]["in_clics4"] for f in fields_ord]
    c_abvd = [csum["counts_by_semantic_field"][f]["in_abvd"] for f in fields_ord]

    fig, ax = plt.subplots(figsize=(11.0, 5.2))
    x = np.arange(len(fields_ord))
    w = 0.26
    b1 = ax.bar(x - w, c_tot, width=w, color=NAVY, label=f"Concepticon Total (n={sum(c_tot)})")
    b2 = ax.bar(x, c_clics, width=w, color=TEAL, label=f"Covered in CLICS⁴ v1.0 (n={sum(c_clics)})")
    b3 = ax.bar(x + w, c_abvd, width=w, color=AMBER, label=f"Covered in ABVD (n={sum(c_abvd)})")
    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, h + 4, str(int(h)), ha="center", va="bottom", fontsize=11.7, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(fields_ord, fontsize=13.8, fontweight="bold")
    ax.set_ylabel("Number of Concepts")
    ax.set_ylim(0, max(c_tot) * 1.18)
    ax.set_title(
        "Concepticon Cross-Resource Coverage Audit (836 Embodied & Semantic Concepts Across 5 Fields)\n"
        "Verified CLICS⁴ v1.0 Gaps: GALL BLADDER (3372), COURAGE (3049), THINK (2271, in ABVD), THOUGHT (2975)",
        fontsize=15.2, fontweight="bold", pad=12, color=NAVY
    )
    ax.legend(loc="upper right", fontsize=13.1)
    ax.grid(True, axis="y", linestyle=":", alpha=0.45)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig8_concepticon_coverage_audit.png")
    plt.close(fig)

    # Save full deep analysis JSON
    out_json = EVAL_DIR / "deep_analysis_summary.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

    print("SUCCESS! Generated 8 publication-grade figures in:", FIG_DIR)
    for p in sorted(FIG_DIR.glob("fig*.png")):
        print(f"  {p.name} ({p.stat().st_size // 1024} KB)")
    print("\nKey RQ3 Divergence Metrics:")
    print(json.dumps(stats["fig6_rq3_tcm_vs_literary"], indent=2))


if __name__ == "__main__":
    main()
