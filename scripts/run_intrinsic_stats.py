"""
SOMINGUA Intrinsic Evaluation & Typed Multi-Layer Knowledge Graph Builder
Computes publication-grade cross-linguistic typology statistics (CLICS4 v1.0 + ABVD + Concepticon)
and Knowledge Graph topology / layer-alignment metrics (RQ1, RQ2, RQ3).
"""
import csv
import json
import math
import os
import zipfile
import io
from collections import Counter, defaultdict
from pathlib import Path

import networkx as nx
from scipy import stats

csv.field_size_limit(10**7)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUT_DIR = BASE_DIR / "eval_outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

CLICS4_ZIP = Path("/working_dir/c_9b90c1decff1b968/artifacts/file_generation/ttl=63d/intermediate/clics4_raw/clics4-v1.0.zip")
CLICS4_PREFIX = "clics-clics4-4b8ae9b/cldf/"

CORE_5 = {"HEAD", "HEART", "LIVER", "STOMACH", "BELLY"}
EXTENDED_ORGANS = CORE_5 | {"BRAIN", "LUNG", "KIDNEY", "BILE", "GUTS", "INTESTINES", "CHEST", "MIND", "SOUL"}


def shannon_entropy(counts):
    total = sum(counts.values())
    if total == 0:
        return 0.0
    h = 0.0
    for c in counts.values():
        if c > 0:
            p = c / total
            h -= p * math.log2(p)
    return round(h, 4)


def run_clics4_typology_stats():
    """Analyze CLICS4 v1.0 colexifications with Macroarea entropy and Fisher/Chi2 tests."""
    # Load language -> macroarea/family mapping from CLICS4 zip
    lang_meta = {}
    with zipfile.ZipFile(CLICS4_ZIP) as z:
        with io.TextIOWrapper(z.open(CLICS4_PREFIX + "languages.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                lang_meta[r["ID"]] = {
                    "name": r["Name"],
                    "glottocode": r["Glottocode"],
                    "family": r["Family_Name"] or r["Family"] or "Unknown",
                    "macroarea": r["Macroarea"] or "Unknown",
                }

        # Extract per-edge variety lists from colexifications.csv.zip for key embodied pairs
        raw_colex = z.read(CLICS4_PREFIX + "colexifications.csv.zip")
        iz = zipfile.ZipFile(io.BytesIO(raw_colex))
        colex_name = iz.namelist()[0]

        edge_stats = []
        key_pairs = {
            "STOMACH/BELLY", "HEART/SOUL", "HEART/LIVER", "BRAIN/MIND",
            "HEAD/CHIEFTAIN", "HEAD/TOP", "HEAD/SKULL", "SOUL/MIND",
            "INTESTINES/BELLY", "HEART/CHEST", "LIVER/SPLEEN", "HEART/MIND",
            "BELLY/HEART", "BELLY/PREGNANT", "HEAD/MIND", "LIVER/BILE",
            "HEART/COURAGE", "LIVER/COURAGE", "HEART/BREAST", "STOMACH/HEART"
        }
        pair_macroarea_counts = {}
        pair_austronesian_counts = {}

        with io.TextIOWrapper(iz.open(colex_name), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                s = r["Source_Concept"].upper()
                t = r["Target_Concept"].upper()
                if s not in EXTENDED_ORGANS and t not in EXTENDED_ORGANS:
                    continue
                pair = r["Name"].upper()
                vids = [v.strip() for v in (r.get("Varieties") or "").split() if v.strip()]
                m_counts = Counter()
                f_counts = Counter()
                austro_n = 0
                non_austro_n = 0
                for vid in vids:
                    # Variety IDs in CLICS4 may be prefixed or numeric
                    meta = lang_meta.get(vid) or lang_meta.get(vid.split("-")[-1])
                    if meta:
                        m_counts[meta["macroarea"]] += 1
                        f_counts[meta["family"]] += 1
                        if "austronesian" in meta["family"].lower() or meta["family"] == "aust1307":
                            austro_n += 1
                        else:
                            non_austro_n += 1

                h_macro = shannon_entropy(m_counts)
                fam_cnt = int(r["Family_Count"] or 0)
                lang_cnt = int(r["Language_Count"] or 0)
                edge_rec = {
                    "pair": pair,
                    "source_concept": s,
                    "target_concept": t,
                    "form_count": int(r["Form_Count"] or 0),
                    "language_count": lang_cnt,
                    "family_count": fam_cnt,
                    "family_weight": round(float(r["Family_Weight"]), 4) if r.get("Family_Weight") else 0.0,
                    "macroarea_entropy_H": h_macro,
                    "macroarea_counts": dict(m_counts),
                    "austronesian_varieties": austro_n,
                    "non_austronesian_varieties": non_austro_n,
                }
                edge_stats.append(edge_rec)
                if pair in key_pairs or fam_cnt >= 5:
                    pair_macroarea_counts[pair] = dict(m_counts)
                    pair_austronesian_counts[pair] = (austro_n, non_austro_n)

    edge_stats.sort(key=lambda x: (-x["family_count"], -x["language_count"]))

    # Statistical Test 1: Austronesian vs Non-Austronesian enrichment for HEART/LIVER vs STOMACH/BELLY
    # Total Austronesian varieties in CLICS4 vs Non-Austronesian varieties
    total_austro = sum(1 for m in lang_meta.values() if "austronesian" in m["family"].lower() or m["family"] == "aust1307")
    total_non_austro = len(lang_meta) - total_austro

    fisher_tests = {}
    for target_pair in ["HEART/LIVER", "STOMACH/BELLY", "HEART/SOUL", "BRAIN/MIND", "HEAD/CHIEFTAIN", "INTESTINES/BELLY"]:
        if target_pair in pair_austronesian_counts:
            a_yes, na_yes = pair_austronesian_counts[target_pair]
            a_no = max(0, total_austro - a_yes)
            na_no = max(0, total_non_austro - na_yes)
            odds, p_val = stats.fisher_exact([[a_yes, a_no], [na_yes, na_no]], alternative="two-sided")
            fisher_tests[target_pair] = {
                "austronesian_attested": a_yes,
                "austronesian_total": total_austro,
                "non_austronesian_attested": na_yes,
                "non_austronesian_total": total_non_austro,
                "odds_ratio": round(float(odds), 4) if math.isfinite(odds) else "inf",
                "fisher_exact_p": float(f"{p_val:.4e}"),
                "significant_p05": bool(p_val < 0.05),
            }

    # Statistical Test 2: Chi-square test of independence across Macroareas for top embodied pairs
    # Comparing HEART/SOUL, HEART/LIVER, STOMACH/BELLY, BRAIN/MIND across macroareas
    macro_list = ["Eurasia", "Papunesia", "Africa", "North America", "South America", "Australia"]
    chi2_pairs = [p for p in ["STOMACH/BELLY", "HEART/SOUL", "HEART/LIVER", "BRAIN/MIND", "HEAD/CHIEFTAIN"] if p in pair_macroarea_counts]
    contingency = []
    for p in chi2_pairs:
        mc = pair_macroarea_counts[p]
        contingency.append([mc.get(m, 0) for m in macro_list])
    # Filter out columns that are all zeros
    active_cols = [j for j in range(len(macro_list)) if sum(row[j] for row in contingency) > 0]
    active_macros = [macro_list[j] for j in active_cols]
    clean_table = [[row[j] for j in active_cols] for row in contingency]
    chi2_stat, chi2_p, chi2_dof, _ = stats.chi2_contingency(clean_table)

    return {
        "total_clics4_varieties": len(lang_meta),
        "total_austronesian_varieties_in_clics4": total_austro,
        "total_anatomical_colexification_edges": len(edge_stats),
        "top_20_colexifications": edge_stats[:20],
        "austronesian_enrichment_fisher_tests": fisher_tests,
        "macroarea_independence_chi2": {
            "pairs_tested": chi2_pairs,
            "macroareas": active_macros,
            "contingency_table": clean_table,
            "chi2_statistic": round(float(chi2_stat), 4),
            "dof": int(chi2_dof),
            "p_value": float(f"{chi2_p:.4e}"),
            "significant_p05": bool(chi2_p < 0.05),
        },
    }


def build_knowledge_graph_and_metrics():
    """Build typed multi-layer SOMINGUA Knowledge Graph and compute topology + TCM alignment."""
    G = nx.MultiDiGraph()

    # Load curated records & TCM reference
    with open(DATA_DIR / "curated_records.json", encoding="utf-8") as f:
        curated = json.load(f)
    with open(DATA_DIR / "tcm_reference.json", encoding="utf-8") as f:
        tcm_raw = json.load(f)
    tcm_entries = tcm_raw.get("entries", tcm_raw) if isinstance(tcm_raw, dict) else tcm_raw

    # Load CLICS4 colexifications (top family_count >= 3 for clean KG backbone)
    colex_rows = []
    with open(DATA_DIR / "clics4_anatomical_colexifications.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if int(r["Family_Count"]) >= 3:
                colex_rows.append(r)

    # Load Concepticon relations
    conc_rels = []
    if (DATA_DIR / "concepticon_anatomical_relations.csv").exists():
        with open(DATA_DIR / "concepticon_anatomical_relations.csv", encoding="utf-8") as f:
            conc_rels = list(csv.DictReader(f))

    # 1. Add CLICS4 colexification backbone
    for r in colex_rows:
        u = f"CONCEPT:{r['Anchor_Concept'].upper()}"
        v = f"CONCEPT:{r['Colexified_Concept'].upper()}"
        G.add_node(u, node_type="AnatomicalConcept", label=r["Anchor_Concept"].upper())
        G.add_node(v, node_type="Concept", label=r["Colexified_Concept"].upper())
        G.add_edge(u, v, relation="COLEXIFIES_CLICS4", family_count=int(r["Family_Count"]), language_count=int(r["Language_Count"]))

    # 2. Add Concepticon ontology edges
    for r in conc_rels:
        u = f"CONCEPT:{r['Source_Gloss'].upper()}"
        v = f"CONCEPT:{r['Target_Gloss'].upper()}"
        G.add_node(u, node_type="AnatomicalConcept", label=r["Source_Gloss"].upper())
        G.add_node(v, node_type="Concept", label=r["Target_Gloss"].upper())
        G.add_edge(u, v, relation=f"CONCEPTICON_{r['Relation'].upper()}")

    # 3. Add Curated 6-Language Linguistic & Cultural Layer
    lang_organ_domains = defaultdict(lambda: defaultdict(set))
    for rec in curated:
        lang = rec["language"]
        fam = rec["family"]
        organ = rec["body_concept"].upper()
        dom = rec["semantic_domain"].lower()
        expr = rec["lexical_form"]
        lvl = rec["analytical_level"]

        l_node = f"LANG:{lang}"
        f_node = f"FAMILY:{fam}"
        o_node = f"CONCEPT:{organ}"
        d_node = f"DOMAIN:{dom}"
        e_node = f"EXPR:{rec['record_id']}"

        G.add_node(l_node, node_type="Language", label=lang)
        G.add_node(f_node, node_type="Family", label=fam)
        G.add_node(o_node, node_type="AnatomicalConcept", label=organ)
        G.add_node(d_node, node_type="AbstractDomain", label=dom)
        G.add_node(e_node, node_type="FigurativeExpression", label=expr, analytical_level=lvl, historical_evidence=rec.get("historical_evidence", "missing"))

        G.add_edge(l_node, f_node, relation="BELONGS_TO_FAMILY")
        G.add_edge(l_node, e_node, relation="ATTESTS_EXPRESSION")
        G.add_edge(e_node, o_node, relation="ANCHORED_TO_ORGAN")
        G.add_edge(e_node, d_node, relation="EXTENDS_TO_DOMAIN", relation_type=rec.get("relation_type", ""))

        lang_organ_domains[lang][organ].add(dom)

    # 4. Add Separate TCM Doctrinal Layer
    tcm_organ_domains = defaultdict(set)
    for t in tcm_entries:
        organ = t.get("organ_concept", t.get("body_concept", "")).upper()
        t_node = f"TCM:{organ}"
        o_node = f"CONCEPT:{organ}"
        G.add_node(t_node, node_type="TCMDoctrine", label=f"TCM {organ}", source=t.get("classical_source", "Huangdi Neijing Suwen"))
        G.add_node(o_node, node_type="AnatomicalConcept", label=organ)
        G.add_edge(t_node, o_node, relation="TCM_DOCTRINE_FOR")
        # Map TCM psychological associations to standardized abstract domains
        assoc_text = json.dumps(t, ensure_ascii=False).lower()
        if any(k in assoc_text for k in ["anger", "grief", "fear", "joy", "emotion"]):
            tcm_organ_domains[organ].add("emotion")
            G.add_edge(t_node, "DOMAIN:emotion", relation="TCM_CORRESPONDS_TO")
        if any(k in assoc_text for k in ["thought", "mind", "shen", "cognition", "thinking", "intellect"]):
            tcm_organ_domains[organ].add("cognition")
            G.add_edge(t_node, "DOMAIN:cognition", relation="TCM_CORRESPONDS_TO")
        if any(k in assoc_text for k in ["will", "intention", "decision", "courage", "zhi"]):
            tcm_organ_domains[organ].add("intention")
            G.add_edge(t_node, "DOMAIN:intention", relation="TCM_CORRESPONDS_TO")

    # Compute Undirected Graph Metrics
    U = nx.Graph(G)
    deg_cent = nx.degree_centrality(U)
    bet_cent = nx.betweenness_centrality(U)

    organ_centrality = {}
    for c in sorted(EXTENDED_ORGANS):
        nid = f"CONCEPT:{c}"
        if nid in U:
            organ_centrality[c] = {
                "degree": U.degree(nid),
                "degree_centrality": round(deg_cent[nid], 4),
                "betweenness_centrality": round(bet_cent[nid], 4),
            }

    # Louvain communities & modularity
    communities = nx.community.louvain_communities(U, seed=42)
    modularity_q = round(nx.community.modularity(U, communities), 4)

    # Layer-Alignment Jaccard Similarity (Everyday Language vs TCM Doctrine across shared organs)
    tcm_pairs = {(org, dom) for org, doms in tcm_organ_domains.items() for dom in doms}
    lang_tcm_alignment = {}
    for lang, org_map in sorted(lang_organ_domains.items()):
        lang_pairs = {(org, dom) for org, doms in org_map.items() for dom in doms if org in tcm_organ_domains}
        inter = lang_pairs & tcm_pairs
        union = lang_pairs | tcm_pairs
        jaccard = round(len(inter) / len(union), 4) if union else 0.0
        lang_tcm_alignment[lang] = {
            "language_organ_domain_pairs": sorted([f"{o}:{d}" for o, d in lang_pairs]),
            "overlap_with_tcm": sorted([f"{o}:{d}" for o, d in inter]),
            "jaccard_similarity_to_tcm": jaccard,
        }

    # Save KG artifacts (GraphML + JSON)
    nx.write_graphml(G, OUT_DIR / "somingua_kg.graphml")
    kg_json = {
        "nodes": [{"id": n, **d} for n, d in G.nodes(data=True)],
        "edges": [{"source": u, "target": v, **d} for u, v, d in G.edges(data=True)],
    }
    with open(OUT_DIR / "somingua_kg.json", "w", encoding="utf-8") as f:
        json.dump(kg_json, f, indent=2, ensure_ascii=False)

    return {
        "kg_node_count": G.number_of_nodes(),
        "kg_edge_count": G.number_of_edges(),
        "node_type_counts": dict(Counter(d.get("node_type", "Unknown") for _, d in G.nodes(data=True))),
        "louvain_community_count": len(communities),
        "louvain_modularity_Q": modularity_q,
        "organ_centrality_top": dict(sorted(organ_centrality.items(), key=lambda x: -x[1]["betweenness_centrality"])[:10]),
        "everyday_vs_tcm_jaccard_alignment": lang_tcm_alignment,
    }


if __name__ == "__main__":
    typology = run_clics4_typology_stats()
    kg_metrics = build_knowledge_graph_and_metrics()
    full_report = {
        "clics4_typology_statistics": typology,
        "knowledge_graph_intrinsic_metrics": kg_metrics,
    }
    out_file = OUT_DIR / "intrinsic_stats_summary.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(full_report, f, indent=2, ensure_ascii=False)
    print(json.dumps({
        "macroarea_chi2": typology["macroarea_independence_chi2"],
        "austronesian_fisher": typology["austronesian_enrichment_fisher_tests"],
        "kg_nodes": kg_metrics["kg_node_count"],
        "kg_edges": kg_metrics["kg_edge_count"],
        "modularity_Q": kg_metrics["louvain_modularity_Q"],
        "top_organs_betweenness": list(kg_metrics["organ_centrality_top"].items())[:5],
        "tcm_jaccard": {k: v["jaccard_similarity_to_tcm"] for k, v in kg_metrics["everyday_vs_tcm_jaccard_alignment"].items()},
    }, indent=2, ensure_ascii=False))
