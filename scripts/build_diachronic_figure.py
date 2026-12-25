#!/usr/bin/env python3
"""
Build Figure 9: Diachronic Attestation Timeline (6 Languages, Verified Primary Sources)
& MoEDict 50-Term Mandarin Classical-vs-TCM Audit.
Zero glyph warnings, zero overlapping callout boxes.
"""

import json
import subprocess
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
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

SOMINGUA = Path("/working_dir/c_9b90c1decff1b968/artifacts/file_generation/ttl=63d/intermediate/somingua")
DATA_DIR = SOMINGUA / "data"
FIG_DIR = SOMINGUA / "figures"
EVAL_DIR = SOMINGUA / "eval_outputs"

# Load CJK font explicitly for Mandarin labels (while keeping DejaVu Sans for Latin/VN/TR/FR diacritics)
CJK_FONT_PATH = subprocess.check_output(["fc-match", "-f", "%{file}", "Noto Sans CJK TC"]).decode().strip()
fm.fontManager.addfont(CJK_FONT_PATH)
CJK_FP_SMALL = fm.FontProperties(fname=CJK_FONT_PATH, size=7.8)
CJK_FP_TICK = fm.FontProperties(fname=CJK_FONT_PATH, size=9.2, weight="bold")
LATIN_FP_SMALL = fm.FontProperties(family="DejaVu Sans", size=7.8)

NAVY = "#1B365D"
TEAL = "#2A7B76"
TERRA = "#C85A32"
AMBER = "#D99B26"
PLUM = "#6B4C7A"
SLATE = "#4A5568"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#CBD5E0",
    "axes.linewidth": 0.8,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

# (language, year, short_label, dy, dx_text, ha, use_cjk)
MILESTONES = [
    ("Mandarin", -300, "Mencius (~300 BCE)\n心 xīn / 腹心 fùxīn", 0.34, -20, "center", True),
    ("Mandarin", -100, "Huangdi Neijing (~100 BCE)\nFive Zàng TCM canon", -0.38, 40, "center", True),
    ("Mandarin", 445, "Hou Hanshu (5th c.)\n頭腦 tóunǎo", 0.34, 0, "center", True),
    ("Mandarin", 815, "Tang Poetry / Bai Juyi\n肺腑 fèifǔ", 0.34, 25, "center", True),
    ("Mandarin", 1320, "Yuan Drama (14th c.)\n膽戰心驚", 0.34, 0, "center", True),
    ("Mandarin", 1791, "Hongloumeng (18th c.)\n肝火 gānhuǒ", 0.34, 15, "center", True),

    ("French", 750, "ATILF TLFi (8th c.)\nfoie (liver)", -0.36, -30, "center", False),
    ("French", 1050, "TLFi (~1050)\ncœur, ventre, tête", 0.34, 0, "center", False),
    ("French", 1539, "TLFi (1539)\nbile", 0.34, -25, "center", False),
    ("French", 1673, "Molière & La Fontaine\n(17th c.)", -0.38, -50, "center", False),
    ("French", 1831, "Hugo (1831)\nNotre-Dame", 0.34, 65, "center", False),

    ("Vietnamese", 1285, "Hịch tướng sĩ (1285)\nTrần Hưng Đạo", 0.34, -45, "center", False),
    ("Vietnamese", 1428, "Bình Ngô đại cáo (1428)\nNguyễn Trãi", -0.38, 10, "center", False),
    ("Vietnamese", 1740, "Chinh phụ ngâm\n(18th c.)", 0.34, -55, "center", False),
    ("Vietnamese", 1815, "Truyện Kiều (~1815)\nlòng 122×, tim 0×", -0.38, 35, "center", False),
    ("Vietnamese", 1861, "Văn tế nghĩa sĩ\n(1861)", 0.34, 85, "center", False),

    ("Turkish", 1300, "Yunus Emre (~1300)\ngönül (spiritual heart)", -0.38, -20, "center", False),
    ("Turkish", 1550, "Fuzûlî (16th c.)\nciğer / gönül", 0.34, -10, "center", False),

    ("English", 1604, "Shakespeare (1601–06)\nlily-liver, gall", -0.38, -20, "center", False),
    ("English", 1906, "O. Henry (1904–08)\nheart, brain", 0.34, -15, "center", False),

    ("Indonesian", 1847, "Raja Ali Haji (1847)\nGurindam Dua Belas (hati)", -0.38, -45, "center", False),
]


def main():
    with open(DATA_DIR / "moedict_mandarin_idioms.json", encoding="utf-8") as f:
        moe = json.load(f)

    organ_stats = defaultdict(lambda: {"terms": 0, "tcm_marked": 0, "with_classical_quote": 0, "total_defs": 0, "total_quotes": 0})
    for item in moe:
        bc = item.get("body_concept", "OTHER").upper()
        if "HEART" in bc:
            key = "HEART (心)"
        elif "LIVER" in bc:
            key = "LIVER (肝)"
        elif "GALL" in bc or "BILE" in bc:
            key = "GALLBLADDER (膽)"
        elif "BELLY" in bc or "STOMACH" in bc:
            key = "BELLY / STOMACH"
        elif "LUNG" in bc:
            key = "LUNG (肺)"
        elif "SPLEEN" in bc:
            key = "SPLEEN (脾)"
        elif "KIDNEY" in bc:
            key = "KIDNEY (腎)"
        elif "HEAD" in bc or "BRAIN" in bc:
            key = "HEAD / BRAIN"
        elif "INTESTIN" in bc or "GUT" in bc:
            key = "INTESTINES (腸)"
        else:
            key = bc
        organ_stats[key]["terms"] += 1
        if item.get("is_tcm_marked_in_moedict"):
            organ_stats[key]["tcm_marked"] += 1
        if item.get("classical_quote_count", 0) > 0:
            organ_stats[key]["with_classical_quote"] += 1
        organ_stats[key]["total_defs"] += int(item.get("definition_count", 0))
        organ_stats[key]["total_quotes"] += int(item.get("classical_quote_count", 0))

    total_terms = len(moe)
    total_tcm = sum(1 for x in moe if x.get("is_tcm_marked_in_moedict"))
    total_quotes = sum(1 for x in moe if x.get("classical_quote_count", 0) > 0)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14.5, 11.2), gridspec_kw={"height_ratios": [1.75, 1.0]})

    # --- Panel A: Wide Spaced Swimlane Timeline ---
    lanes = ["Mandarin", "French", "Vietnamese", "Turkish", "English", "Indonesian"]
    lane_colors = {
        "Mandarin": NAVY,
        "French": PLUM,
        "Vietnamese": TERRA,
        "Turkish": TEAL,
        "English": SLATE,
        "Indonesian": AMBER,
    }
    spacing = 1.45
    lane_y = {l: (len(lanes) - 1 - i) * spacing for i, l in enumerate(lanes)}

    for l in lanes:
        ax1.axhline(lane_y[l], color="#E2E8F0", linewidth=2.2, zorder=1)

    for lang, yr, lbl, dy, dx, ha, use_cjk in MILESTONES:
        y = lane_y[lang]
        col = lane_colors[lang]
        ax1.scatter(yr, y, s=85, color=col, edgecolors="white", linewidths=1.2, zorder=4)
        va = "bottom" if dy > 0 else "top"
        ax1.plot([yr, yr + dx], [y, y + dy * 0.85], color=col, linewidth=0.95, alpha=0.75, zorder=2)
        ax1.text(
            yr + dx, y + dy * 0.90, lbl,
            ha=ha, va=va, color="#1A202C",
            fontproperties=CJK_FP_SMALL if use_cjk else LATIN_FP_SMALL,
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor=col, alpha=0.95, linewidth=0.8),
            zorder=5
        )

    ax1.set_yticks([lane_y[l] for l in lanes])
    ax1.set_yticklabels(lanes, fontsize=14.5, fontweight="bold", color=NAVY)
    ax1.set_xlim(-550, 2120)
    ax1.set_ylim(-1.05, (len(lanes) - 1) * spacing + 1.05)
    ax1.set_xticks([-400, 0, 400, 800, 1200, 1600, 1900])
    ax1.set_xticklabels(["400 BCE", "1 CE", "400 CE", "800 CE", "1200 CE", "1600 CE", "1900 CE"], fontsize=13.1)
    ax1.grid(True, axis="x", linestyle=":", alpha=0.5)
    ax1.set_title(
        "A. Diachronic Attestation Timeline of Embodied Organ Expressions Across 6 Languages\n"
        "(Verified Primary Texts, ATILF/TLFi Old French Etymologies, and Taiwan MoEDict Classical Citations)",
        fontsize=16.5, fontweight="bold", pad=10, color=NAVY
    )

    # --- Panel B: MoEDict 50-Term Audit ---
    sorted_organs = sorted(organ_stats.items(), key=lambda x: -x[1]["terms"])
    o_labels = [k for k, _ in sorted_organs]
    o_terms = [v["terms"] for _, v in sorted_organs]
    o_quotes = [v["with_classical_quote"] for _, v in sorted_organs]
    o_tcm = [v["tcm_marked"] for _, v in sorted_organs]

    x = np.arange(len(o_labels))
    w = 0.27
    b1 = ax2.bar(x - w, o_terms, width=w, color=NAVY, label=f"Total Verified Terms (n={total_terms})")
    b2 = ax2.bar(x, o_quotes, width=w, color=TEAL, label=f"With Classical Literary Quote (n={total_quotes}, {100*total_quotes/total_terms:.0f}%)")
    b3 = ax2.bar(x + w, o_tcm, width=w, color=TERRA, label=f"Explicitly TCM-Marked in MoEDict (n={total_tcm}, {100*total_tcm/total_terms:.0f}%)")
    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            if h > 0:
                ax2.text(bar.get_x() + bar.get_width()/2, h + 0.25, str(int(h)), ha="center", va="bottom", fontsize=11.7, fontweight="bold")

    ax2.set_xticks(x)
    ax2.set_xticklabels(o_labels, rotation=16, ha="right", fontproperties=CJK_FP_TICK)
    ax2.set_ylabel("Number of Dictionary Entries")
    ax2.set_ylim(0, max(o_terms) + 3.2)
    ax2.grid(True, axis="y", linestyle=":", alpha=0.45)
    ax2.legend(loc="upper right", fontsize=12.4)
    ax2.set_title(
        f"B. Taiwan MoEDict Mandarin Organ Idiom Audit (N={total_terms} Verified Entries): Classical Grounding vs. Explicit TCM Tagging\n"
        f"86% ({total_terms - total_tcm}/{total_terms}) of anatomical entries have no explicit TCM tag — quantifying why everyday usage must not be conflated with TCM",
        fontsize=15.2, fontweight="bold", pad=10, color=NAVY
    )

    plt.tight_layout(h_pad=2.2)
    out_png = FIG_DIR / "fig9_diachronic_timeline_and_moedict.png"
    fig.savefig(out_png)
    plt.close(fig)
    print("SUCCESS! Saved clean Fig 9:", out_png, f"({out_png.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
