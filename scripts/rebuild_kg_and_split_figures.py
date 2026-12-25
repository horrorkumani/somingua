#!/usr/bin/env python3
"""
Rebuild SOMINGUA multi-layer Knowledge Graph on expanded data (90 curated records,
11 TCM Five Zang + Six Fu, CLICS4 incl. SPLEEN, Concepticon project relations)
and generate standalone single-plot 300-DPI figures (STRICTLY 1 plot per file).
"""

import csv
import json
import subprocess
from collections import Counter, defaultdict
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
import networkx as nx
import numpy as np
from scipy.spatial.distance import cosine, jensenshannon

SOMINGUA = Path("/working_dir/c_9b90c1decff1b968/artifacts/file_generation/ttl=63d/intermediate/somingua")
DATA_DIR = SOMINGUA / "data"
EVAL_DIR = SOMINGUA / "eval_outputs"
FIG_DIR = SOMINGUA / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

CJK_FONT_PATH = subprocess.check_output(["fc-match", "-f", "%{file}", "Noto Sans CJK TC"]).decode().strip()
fm.fontManager.addfont(CJK_FONT_PATH)
CJK_FP_SMALL = fm.FontProperties(fname=CJK_FONT_PATH, size=8.5)
CJK_FP_TICK = fm.FontProperties(fname=CJK_FONT_PATH, size=10, weight="bold")
LATIN_FP_SMALL = fm.FontProperties(family="DejaVu Sans", size=8.5)

NAVY = "#1B365D"
TEAL = "#2A7B76"
TERRA = "#C85A32"
AMBER = "#D99B26"
PLUM = "#6B4C7A"
SLATE = "#4A5568"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#CBD5E0",
    "axes.linewidth": 0.9,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})


def rebuild_knowledge_graph():
    """Build upgraded typed multi-layer KG from 90 curated records, 11 TCM, CLICS4 (incl SPLEEN), Concepticon."""
    G = nx.Graph()

    with open(DATA_DIR / "curated_records.json", encoding="utf-8") as f:
        curated = json.load(f)
    with open(DATA_DIR / "tcm_reference.json", encoding="utf-8") as f:
        tcm = json.load(f)
    with open(DATA_DIR / "clics4_anatomical_colexifications.csv", encoding="utf-8") as f:
        colex = list(csv.DictReader(f))
    with open(DATA_DIR / "concepticon_project_relations.csv", encoding="utf-8") as f:
        crels = list(csv.DictReader(f))

    core5 = {"HEAD", "HEART", "LIVER", "STOMACH", "BELLY"}

    # 1. Curated 90 records (organ -> semantic_domain, organ -> language, organ -> tradition)
    for r in curated:
        org = r["body_concept"]
        lang = r["language"]
        dom = r["semantic_domain"]
        lvl = r["analytical_level"]
        G.add_node(f"organ:{org}", label=org, node_type="core_organ" if org in core5 else "extended_organ")
        G.add_node(f"lang:{lang}", label=lang, node_type="language")
        G.add_node(f"domain:{dom}", label=dom, node_type="semantic_domain")
        G.add_edge(f"organ:{org}", f"domain:{dom}", relation=f"extends_to_{lvl}", weight=1.0)
        G.add_edge(f"organ:{org}", f"lang:{lang}", relation="attested_in", weight=1.0)

    # 2. Full 11 TCM Five Zang + Six Fu
    for t in tcm:
        org = t["body_concept"].split(" ")[0]
        tid = t["tcm_id"]
        G.add_node(f"tcm:{tid}", label=f"TCM {t['body_concept']}", node_type="tcm")
        if f"organ:{org}" in G:
            G.add_edge(f"organ:{org}", f"tcm:{tid}", relation="tcm_doctrine_link", weight=1.0)

    # 3. Top CLICS4 colexifications (language_count >= 5, plus top SPLEEN edges)
    for row in colex:
        lc = int(row.get("Language_Count", 0) or 0)
        a = row["Anchor_Concept"]
        b = row["Colexified_Concept"]
        if lc >= 5 or (a == "SPLEEN" and lc >= 2):
            na = f"organ:{a}" if a in core5 or a in {"BRAIN", "LUNG", "KIDNEY", "SPLEEN", "INTESTINES", "BILE", "GUTS", "CHEST"} else f"concept:{a}"
            nb = f"organ:{b}" if b in core5 or b in {"BRAIN", "LUNG", "KIDNEY", "SPLEEN", "INTESTINES", "BILE", "GUTS", "CHEST"} else f"concept:{b}"
            if na not in G:
                G.add_node(na, label=a, node_type="concept")
            if nb not in G:
                G.add_node(nb, label=b, node_type="concept")
            G.add_edge(na, nb, relation="clics4_colexifies", weight=float(lc))

    # 4. Concepticon ontological relations touching our organs
    organ_names = {"HEAD", "HEART", "LIVER", "STOMACH", "BELLY", "BRAIN", "LUNG", "KIDNEY", "SPLEEN", "INTESTINES", "GALL BLADDER", "BILE", "MIND", "SOUL"}
    for r in crels:
        sg, tg = r["Source_Gloss"], r["Target_Gloss"]
        if sg in organ_names and tg in organ_names:
            ns = f"organ:{sg}" if f"organ:{sg}" in G else f"concept:{sg}"
            nt = f"organ:{tg}" if f"organ:{tg}" in G else f"concept:{tg}"
            if ns not in G:
                G.add_node(ns, label=sg, node_type="concept")
            if nt not in G:
                G.add_node(nt, label=tg, node_type="concept")
            G.add_edge(ns, nt, relation=f"concepticon_{r['Relation']}", weight=1.0)

    # Compute Louvain modularity & centrality
    comms = nx.community.louvain_communities(G, seed=42)
    q_val = nx.community.modularity(G, comms)
    btw = nx.betweenness_centrality(G)
    deg = dict(G.degree())
    top_btw = sorted(btw.items(), key=lambda x: -x[1])[:15]

    # Save GraphML & JSON
    nx.write_graphml(G, EVAL_DIR / "somingua_kg.graphml")
    kg_json = {
        "nodes": [{"id": nid, **attrs} for nid, attrs in G.nodes(data=True)],
        "edges": [{"source": u, "target": v, **attrs} for u, v, attrs in G.edges(data=True)],
        "summary": {
            "num_nodes": G.number_of_nodes(),
            "num_edges": G.number_of_edges(),
            "louvain_communities": len(comms),
            "louvain_modularity_Q": round(float(q_val), 4),
            "top_betweenness": [
                {"id": nid, "label": G.nodes[nid].get("label", nid), "betweenness": round(val, 4), "degree": deg[nid]}
                for nid, val in top_btw
            ],
        },
    }
    with open(EVAL_DIR / "somingua_kg.json", "w", encoding="utf-8") as f:
        json.dump(kg_json, f, ensure_ascii=False, indent=2)

    # Update intrinsic_stats_summary.json
    intr_path = EVAL_DIR / "intrinsic_stats_summary.json"
    intr = json.loads(intr_path.read_text(encoding="utf-8")) if intr_path.exists() else {}
    intr["knowledge_graph"] = kg_json["summary"]
    intr_path.write_text(json.dumps(intr, ensure_ascii=False, indent=2), encoding="utf-8")

    return G, btw, q_val, kg_json["summary"]


def main():
    G, btw, q_val, kg_sum = rebuild_knowledge_graph()
    print("Rebuilt KG:", json.dumps(kg_sum, indent=2))

    with open(EVAL_DIR / "deep_analysis_summary.json", encoding="utf-8") as f:
        deep = json.load(f)

    # -------------------------------------------------------------------------
    # FIG 4a: India Intra-National Diversity (Standalone)
    # -------------------------------------------------------------------------
    india = sorted(deep["fig4_intranational_contrasts"]["india_families_clics4"].items(), key=lambda x: x[1])
    fig, ax = plt.subplots(figsize=(8.8, 5.2))
    ax.barh([k for k, _ in india], [v for _, v in india], color=NAVY, alpha=0.9)
    for i, (_, v) in enumerate(india):
        ax.text(v + 2.5, i, str(v), va="center", fontsize=13.8, fontweight="bold")
    ax.set_xlim(0, max(v for _, v in india) * 1.15)
    ax.set_xlabel("Distinct Language Varieties in CLICS⁴ Anatomical Dataset", fontsize=14.5)
    ax.set_title("India / South Asia: Cross-Family Intra-National Diversity (CLICS⁴ v1.0)", fontsize=16.5, fontweight="bold", color=NAVY, pad=12)
    ax.grid(True, axis="x", linestyle=":", alpha=0.45)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig4a_india_intranational_diversity.png")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # FIG 4b: Vietnam Intra-National Diversity (Standalone)
    # -------------------------------------------------------------------------
    vn = sorted(deep["fig4_intranational_contrasts"]["vietnam_families_clics4"].items(), key=lambda x: x[1])
    fig, ax = plt.subplots(figsize=(8.8, 5.0))
    ax.barh([k for k, _ in vn], [v for _, v in vn], color=TEAL, alpha=0.9)
    for i, (_, v) in enumerate(vn):
        ax.text(v + 0.4, i, str(v), va="center", fontsize=13.8, fontweight="bold")
    ax.set_xlim(0, max(v for _, v in vn) * 1.18)
    ax.set_xlabel("Distinct Language Varieties in CLICS⁴ Anatomical Dataset", fontsize=14.5)
    ax.set_title("Vietnam Region: 5 Co-Territorial Language Families (CLICS⁴ v1.0)", fontsize=16.5, fontweight="bold", color=NAVY, pad=12)
    ax.grid(True, axis="x", linestyle=":", alpha=0.45)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig4b_vietnam_intranational_diversity.png")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # FIG 4c: Intra-Austronesian ABVD Cognate Diversity (Standalone)
    # -------------------------------------------------------------------------
    f_cog = deep["fig4_intranational_contrasts"]["abvd_unique_cognate_sets_formosan"]
    m_cog = deep["fig4_intranational_contrasts"]["abvd_unique_cognate_sets_indonesian_malay"]
    concepts = sorted(f_cog.keys())
    x = np.arange(len(concepts))
    w = 0.36
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    b1 = ax.bar(x - w/2, [f_cog[c] for c in concepts], width=w, color=TERRA, label="Taiwan Formosan (80 varieties)")
    b2 = ax.bar(x + w/2, [m_cog[c] for c in concepts], width=w, color=AMBER, label="Indonesian / Malay")
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, h + 0.25, str(int(h)), ha="center", va="bottom", fontsize=12.4, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(concepts, rotation=22, ha="right", fontsize=13.8, fontweight="bold")
    ax.set_ylabel("Unique Cognate Sets in ABVD", fontsize=14.5)
    ax.set_ylim(0, max(f_cog.values()) + 2.5)
    ax.set_title("Intra-Austronesian Lexical Divergence: Taiwan Formosan vs. Indonesian/Malay (ABVD)", fontsize=16.5, fontweight="bold", color=NAVY, pad=12)
    ax.legend(fontsize=13.8, loc="upper right")
    ax.grid(True, axis="y", linestyle=":", alpha=0.45)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig4c_abvd_formosan_vs_indonesian_cognates.png")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # FIG 6a: Truyện Kiều Organ Frequency Hierarchy (Standalone)
    # -------------------------------------------------------------------------
    tk_counts = deep["fig6_rq3_tcm_vs_literary"]["truyen_kieu_organ_counts"]
    tk_items = sorted(tk_counts.items(), key=lambda x: x[1])
    fig, ax = plt.subplots(figsize=(9.5, 5.6))
    tk_colors = [TERRA if "lòng" in k else (AMBER if "tâm" in k else (SLATE if v == 0 else NAVY)) for k, v in tk_items]
    ax.barh([k for k, _ in tk_items], [v for _, v in tk_items], color=tk_colors, alpha=0.92)
    for i, (_, v) in enumerate(tk_items):
        ax.text(v + 2.0, i, str(v), va="center", fontsize=13.8, fontweight="bold")
    ax.set_xlim(0, max(tk_counts.values()) * 1.14)
    ax.set_xlabel("Verse Lines Containing Term (Total = 2,605 lines)", fontsize=14.5)
    ax.set_title("Truyện Kiều (Nguyễn Du): Vernacular lòng (122) vs. Sino-VI tâm (16) vs. Anatomical tim (0)", fontsize=15.9, fontweight="bold", color=NAVY, pad=12)
    ax.grid(True, axis="x", linestyle=":", alpha=0.45)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig6a_truyen_kieu_organ_frequency.png")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # FIG 6b: RQ3 TCM vs Literary Usage Alignment (Standalone)
    # -------------------------------------------------------------------------
    rq3 = deep["fig6_rq3_tcm_vs_literary"]
    bins = rq3["bins"]
    v_tcm = np.array([rq3["tcm_counts"][b] for b in bins], dtype=float)
    v_zh = np.array([rq3["zh_literary_counts"][b] for b in bins], dtype=float)
    v_vi = np.array([rq3["vi_literary_counts"][b] for b in bins], dtype=float)
    p_tcm = 100.0 * v_tcm / max(v_tcm.sum(), 1)
    p_zh = 100.0 * v_zh / max(v_zh.sum(), 1)
    p_vi = 100.0 * v_vi / max(v_vi.sum(), 1)

    fig, ax = plt.subplots(figsize=(10.5, 5.4))
    x = np.arange(len(bins))
    w = 0.26
    ax.bar(x - w, p_tcm, width=w, color=PLUM, label=f"TCM Canon / Marked (n={int(v_tcm.sum())})")
    ax.bar(x, p_zh, width=w, color=NAVY, label=f"Mandarin Literary (n={int(v_zh.sum())})")
    ax.bar(x + w, p_vi, width=w, color=TEAL, label=f"Vietnamese Literary (n={int(v_vi.sum())})")
    short_bins = ["HEART/\nMIND", "LIVER/\nHATI", "SPLEEN", "LUNG", "KIDNEY", "GALL/\nBILE", "GUTS/\nINTEST."]
    ax.set_xticks(x)
    ax.set_xticklabels(short_bins, fontsize=13.8, fontweight="bold")
    ax.set_ylabel("Share of Corpus Attestations (%)", fontsize=14.5)
    ax.set_title(
        f"RQ3 Quantitative Test: TCM Theory vs. Everyday Literary Usage\n"
        f"TCM↔Mandarin: JSD = {rq3['jsd_tcm_vs_zh_lit']:.2f}, cos = {rq3['cosine_tcm_vs_zh_lit']:.2f}  |  "
        f"TCM↔Vietnamese: JSD = {rq3['jsd_tcm_vs_vi_lit']:.2f}, cos = {rq3['cosine_tcm_vs_vi_lit']:.2f}",
        fontsize=15.9, fontweight="bold", color=NAVY, pad=12
    )
    ax.legend(fontsize=13.8, loc="upper right")
    ax.grid(True, axis="y", linestyle=":", alpha=0.45)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig6b_rq3_tcm_vs_literary_alignment.png")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # FIG 7a: Upgraded Knowledge Graph Network (Standalone)
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(11.5, 7.2))
    pos = nx.spring_layout(G, k=0.48, iterations=70, seed=42)
    type_colors = {
        "core_organ": TERRA,
        "extended_organ": "#E07A5F",
        "semantic_domain": TEAL,
        "language": AMBER,
        "tcm": PLUM,
        "concept": NAVY,
    }
    node_cols = [type_colors.get(G.nodes[n].get("node_type", "concept"), SLATE) for n in G.nodes()]
    node_sizes = [85 + 1400 * btw.get(n, 0) for n in G.nodes()]
    nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.22, edge_color="#718096", width=0.8)
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=node_cols, node_size=node_sizes, alpha=0.9, edgecolors="white", linewidths=0.6)
    top_hubs = {nid for nid, _ in sorted(btw.items(), key=lambda x: -x[1])[:20]}
    labels = {nid: G.nodes[nid].get("label", str(nid)) for nid in top_hubs}
    nx.draw_networkx_labels(G, pos, labels=labels, ax=ax, font_size=8.5, font_weight="bold", font_color="#1A202C")

    import matplotlib.patches as mpatches
    legend_handles = [
        mpatches.Patch(color=TERRA, label="Core 5 Organs"),
        mpatches.Patch(color="#E07A5F", label="Extended Organs (incl. SPLEEN)"),
        mpatches.Patch(color=TEAL, label="Semantic Domains"),
        mpatches.Patch(color=AMBER, label="6 Deep-Dive Languages"),
        mpatches.Patch(color=PLUM, label="TCM Five Zàng + Six Fǔ (11)"),
        mpatches.Patch(color=NAVY, label="CLICS⁴ / Concepticon Concepts"),
    ]
    ax.legend(handles=legend_handles, loc="lower left", fontsize=12.4, frameon=True, facecolor="white", framealpha=0.92, ncol=2)
    ax.set_title(
        f"SOMINGUA Upgraded Multi-Layer Knowledge Graph (90 Curated + 11 TCM + CLICS⁴ + Concepticon)\n"
        f"{G.number_of_nodes()} Typed Nodes, {G.number_of_edges()} Typed Edges | Louvain Modularity Q = {q_val:.4f}",
        fontsize=16.5, fontweight="bold", color=NAVY, pad=12
    )
    ax.axis("off")
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig7a_knowledge_graph_network.png")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # FIG 7b: Upgraded KG Betweenness Centrality (Standalone)
    # -------------------------------------------------------------------------
    top12 = sorted(btw.items(), key=lambda x: -x[1])[:12][::-1]
    fig, ax = plt.subplots(figsize=(9.2, 5.6))
    b_labels = [G.nodes[nid].get("label", nid) for nid, _ in top12]
    b_vals = [val for _, val in top12]
    b_cols = [TERRA if G.nodes[nid].get("node_type") in ("core_organ", "extended_organ") else NAVY for nid, _ in top12]
    ax.barh(b_labels, b_vals, color=b_cols, alpha=0.9)
    for i, v in enumerate(b_vals):
        ax.text(v + 0.005, i, f"{v:.3f}", va="center", fontsize=13.1, fontweight="bold")
    ax.set_xlim(0, max(b_vals) * 1.18)
    ax.set_xlabel("Betweenness Centrality (Bridge Importance Across Layers)", fontsize=14.5)
    ax.set_title(
        f"Top-12 Structural Hubs in Upgraded SOMINGUA Knowledge Graph (Q = {q_val:.4f})",
        fontsize=16.5, fontweight="bold", color=NAVY, pad=12
    )
    ax.grid(True, axis="x", linestyle=":", alpha=0.45)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig7b_kg_betweenness_centrality.png")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # FIG 9a: Diachronic Attestation Timeline (Standalone)
    # -------------------------------------------------------------------------
    milestones = [
        ("Mandarin", -300, "Mencius (~300 BCE)\n心 xīn / 腹心 fùxīn", 0.34, -20, True),
        ("Mandarin", -100, "Huangdi Neijing (~100 BCE)\nFive Zàng TCM canon", -0.38, 40, True),
        ("Mandarin", 445, "Hou Hanshu (5th c.)\n頭腦 tóunǎo", 0.34, 0, True),
        ("Mandarin", 815, "Tang Poetry / Bai Juyi\n肺腑 fèifǔ", 0.34, 25, True),
        ("Mandarin", 1320, "Yuan Drama (14th c.)\n膽戰心驚", 0.34, 0, True),
        ("Mandarin", 1791, "Hongloumeng (18th c.)\n肝火 gānhuǒ", 0.34, 15, True),
        ("French", 750, "ATILF TLFi (8th c.)\nfoie (liver)", -0.36, -30, False),
        ("French", 1050, "TLFi (~1050)\ncœur, ventre, tête", 0.34, 0, False),
        ("French", 1539, "TLFi (1539)\nbile", 0.34, -25, False),
        ("French", 1673, "Molière & La Fontaine\n(17th c.)", -0.38, -50, False),
        ("French", 1831, "Hugo (1831)\nNotre-Dame", 0.34, 65, False),
        ("Vietnamese", 1285, "Hịch tướng sĩ (1285)\nTrần Hưng Đạo", 0.34, -45, False),
        ("Vietnamese", 1428, "Bình Ngô đại cáo (1428)\nNguyễn Trãi", -0.38, 10, False),
        ("Vietnamese", 1740, "Chinh phụ ngâm\n(18th c.)", 0.34, -55, False),
        ("Vietnamese", 1815, "Truyện Kiều (~1815)\nlòng 122×, tim 0×", -0.38, 35, False),
        ("Vietnamese", 1861, "Văn tế nghĩa sĩ\n(1861)", 0.34, 85, False),
        ("Turkish", 1300, "Yunus Emre (~1300)\ngönül (spiritual heart)", -0.38, -20, False),
        ("Turkish", 1550, "Fuzûlî (16th c.)\nciğer / gönül", 0.34, -10, False),
        ("English", 1604, "Shakespeare (1601–06)\nlily-liver, gall", -0.38, -20, False),
        ("English", 1906, "O. Henry (1904–08)\nheart, brain", 0.34, -15, False),
        ("Indonesian", 1847, "Raja Ali Haji (1847)\nGurindam Dua Belas (hati)", -0.38, -45, False),
    ]
    lanes = ["Mandarin", "French", "Vietnamese", "Turkish", "English", "Indonesian"]
    lane_colors = {"Mandarin": NAVY, "French": PLUM, "Vietnamese": TERRA, "Turkish": TEAL, "English": SLATE, "Indonesian": AMBER}
    spacing = 1.45
    lane_y = {l: (len(lanes) - 1 - i) * spacing for i, l in enumerate(lanes)}

    fig, ax = plt.subplots(figsize=(14.5, 7.6))
    for l in lanes:
        ax.axhline(lane_y[l], color="#E2E8F0", linewidth=2.2, zorder=1)
    for lang, yr, lbl, dy, dx, use_cjk in milestones:
        y = lane_y[lang]
        col = lane_colors[lang]
        ax.scatter(yr, y, s=90, color=col, edgecolors="white", linewidths=1.2, zorder=4)
        va = "bottom" if dy > 0 else "top"
        ax.plot([yr, yr + dx], [y, y + dy * 0.85], color=col, linewidth=1.0, alpha=0.75, zorder=2)
        ax.text(
            yr + dx, y + dy * 0.90, lbl, ha="center", va=va, color="#1A202C",
            fontproperties=CJK_FP_SMALL if use_cjk else LATIN_FP_SMALL,
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor=col, alpha=0.95, linewidth=0.8),
            zorder=5
        )
    ax.set_yticks([lane_y[l] for l in lanes])
    ax.set_yticklabels(lanes, fontsize=15.2, fontweight="bold", color=NAVY)
    ax.set_xlim(-550, 2120)
    ax.set_ylim(-1.05, (len(lanes) - 1) * spacing + 1.05)
    ax.set_xticks([-400, 0, 400, 800, 1200, 1600, 1900])
    ax.set_xticklabels(["400 BCE", "1 CE", "400 CE", "800 CE", "1200 CE", "1600 CE", "1900 CE"], fontsize=13.8)
    ax.grid(True, axis="x", linestyle=":", alpha=0.5)
    ax.set_title(
        "Diachronic Attestation Timeline of Embodied Organ Expressions Across 6 Languages\n"
        "(Verified Primary Texts, ATILF/TLFi Old French Etymologies, and Taiwan MoEDict Classical Citations)",
        fontsize=16.5, fontweight="bold", color=NAVY, pad=12
    )
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig9a_diachronic_attestation_timeline.png")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # FIG 9b: MoEDict 50-Term Mandarin Audit (Standalone)
    # -------------------------------------------------------------------------
    with open(EVAL_DIR / "diachronic_moedict_summary.json", encoding="utf-8") as f:
        msum = json.load(f)
    by_org = sorted(msum["moedict_by_organ"].items(), key=lambda x: -x[1]["terms"])
    o_labels = [k for k, _ in by_org]
    o_terms = [v["terms"] for _, v in by_org]
    o_quotes = [v["with_classical_quote"] for _, v in by_org]
    o_tcm = [v["tcm_marked"] for _, v in by_org]

    fig, ax = plt.subplots(figsize=(11.5, 5.4))
    x = np.arange(len(o_labels))
    w = 0.27
    b1 = ax.bar(x - w, o_terms, width=w, color=NAVY, label=f"Total Verified Terms (n={msum['moedict_total_terms']})")
    b2 = ax.bar(x, o_quotes, width=w, color=TEAL, label=f"With Classical Quote (n={msum['moedict_with_classical_quotes_terms']}, {msum['moedict_with_classical_quotes_pct']:.0f}%)")
    b3 = ax.bar(x + w, o_tcm, width=w, color=TERRA, label=f"Explicitly TCM-Marked (n={msum['moedict_tcm_marked_terms']}, {msum['moedict_tcm_marked_pct']:.0f}%)")
    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            if h > 0:
                ax.text(bar.get_x() + bar.get_width()/2, h + 0.25, str(int(h)), ha="center", va="bottom", fontsize=12.4, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(o_labels, rotation=16, ha="right", fontproperties=CJK_FP_TICK)
    ax.set_ylabel("Number of Dictionary Entries", fontsize=14.5)
    ax.set_ylim(0, max(o_terms) + 3.2)
    ax.grid(True, axis="y", linestyle=":", alpha=0.45)
    ax.legend(loc="upper right", fontsize=13.8)
    ax.set_title(
        "Taiwan MoEDict Mandarin Organ Idiom Audit (N=50 Verified Entries)\n"
        "86% (43/50) carry no explicit TCM tag — quantifying everyday vs. medical separation",
        fontsize=16.5, fontweight="bold", color=NAVY, pad=12
    )
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig9b_moedict_tcm_vs_classical_audit.png")
    plt.close(fig)

    print("SUCCESS! All 9 standalone split figures + upgraded KG generated.")


if __name__ == "__main__":
    main()
