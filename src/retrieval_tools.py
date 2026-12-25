"""Deterministic Python retrieval, comparison, and visualization helpers for SOMINGUA."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

LANGUAGE_COORDS: dict[str, tuple[float, float]] = {
    "Vietnamese": (21.0285, 105.8542),
    "Mandarin": (39.9042, 116.4074),
    "English": (51.5074, -0.1278),
    "French": (48.8566, 2.3522),
    "Turkish": (39.9334, 32.8597),
    "Indonesian": (-6.2088, 106.8456),
}


def load_curated_records(path: Path | None = None) -> list[dict[str, Any]]:
    target = path or (DATA_DIR / "curated_records.json")
    with target.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_tcm_reference(path: Path | None = None) -> list[dict[str, Any]]:
    target = path or (DATA_DIR / "tcm_reference.json")
    with target.open("r", encoding="utf-8") as f:
        return json.load(f)


def query_anatomical_concept(
    concept: str,
    language: str | None = None,
    analytical_level: str | None = None,
) -> dict[str, Any]:
    """Tool 1: Search lexical forms, extended meanings, and missing-data flags."""
    records = load_curated_records()
    concept_norm = concept.strip().upper() if concept else None

    matches = [r for r in records if (not concept_norm or r["body_concept"].upper() == concept_norm)]
    if language:
        lang_norm = language.strip().lower()
        matches = [r for r in matches if r["language"].lower() == lang_norm]
    if analytical_level:
        lvl_norm = analytical_level.strip().lower()
        matches = [r for r in matches if r["analytical_level"].lower() == lvl_norm]

    missing_history_ids = [r["record_id"] for r in matches if r.get("missing_data_flag")]
    return {
        "tool": "query_anatomical_concept",
        "query": {
            "concept": concept_norm,
            "language": language,
            "analytical_level": analytical_level,
        },
        "count": len(matches),
        "records": matches,
        "missing_data_summary": {
            "records_missing_historical_evidence": len(missing_history_ids),
            "record_ids": missing_history_ids,
        },
        "note": (
            "No matching records in the current curated dataset."
            if not matches
            else "Historical evidence is explicitly flagged where missing; do not infer undated attestations."
        ),
    }


def compare_cross_linguistic(
    concept: str,
    languages: list[str] | None = None,
) -> dict[str, Any]:
    """Tool 2: Contrast shared vs. language-specific semantic extensions for an organ/body part."""
    records = load_curated_records()
    concept_norm = concept.strip().upper() if concept else None
    matches = [r for r in records if (not concept_norm or r["body_concept"].upper() == concept_norm)]

    if languages:
        lang_set = {lang.strip().lower() for lang in languages}
        matches = [r for r in matches if r["language"].lower() in lang_set]

    by_language: dict[str, list[dict[str, Any]]] = {}
    domain_to_languages: dict[str, set[str]] = {}
    for rec in matches:
        lang = rec["language"]
        by_language.setdefault(lang, []).append(
            {
                "record_id": rec["record_id"],
                "lexical_form": rec["lexical_form"],
                "extended_meaning": rec["extended_meaning"],
                "semantic_domain": rec["semantic_domain"],
                "analytical_level": rec["analytical_level"],
                "relation_type": rec["relation_type"],
                "missing_data_flag": rec["missing_data_flag"],
            }
        )
        domain_to_languages.setdefault(rec["semantic_domain"], set()).add(lang)

    shared_domains = {
        dom: sorted(langs)
        for dom, langs in domain_to_languages.items()
        if len(langs) >= 2
    }
    language_specific_domains = {
        dom: sorted(langs)
        for dom, langs in domain_to_languages.items()
        if len(langs) == 1
    }

    return {
        "tool": "compare_cross_linguistic",
        "concept": concept_norm,
        "languages_covered": sorted(by_language.keys()),
        "shared_semantic_domains": shared_domains,
        "language_specific_semantic_domains": language_specific_domains,
        "by_language": by_language,
    }


def compare_conceptual_views(
    concept: str,
    language: str | None = None,
) -> dict[str, Any]:
    """Tool 3: Compare cross-cultural linguistic/cultural records against TCM reference entries."""
    concept_norm = concept.strip().upper() if concept else None
    tcm_entries = [
        t for t in load_tcm_reference() if t["body_concept"].upper() == concept_norm
    ]
    ling_result = query_anatomical_concept(concept=concept_norm, language=language)

    return {
        "tool": "compare_conceptual_views",
        "concept": concept_norm,
        "language_filter": language,
        "analytical_rule": (
            "Linguistic, cultural, and traditional medical (TCM) levels are strictly separated. "
            "Shared lexical forms or colexifications do not imply TCM influence."
        ),
        "tcm_reference": tcm_entries if tcm_entries else "No TCM reference entry for this concept.",
        "linguistic_and_cultural_records": ling_result["records"],
    }


def build_semantic_graph_data(
    concept: str | None = None,
    languages: list[str] | None = None,
) -> dict[str, Any]:
    """Tool 4 helper: Prepare nodes and edges for NetworkX/PyVis and Folium views."""
    records = load_curated_records()
    if concept and concept.upper() != "ALL":
        records = [r for r in records if r["body_concept"].upper() == concept.upper()]
    if languages:
        lang_set = {lang.lower() for lang in languages}
        records = [r for r in records if r["language"].lower() in lang_set]

    nodes: dict[str, dict[str, Any]] = {}
    edges: list[dict[str, Any]] = []
    geo_points: list[dict[str, Any]] = []

    for r in records:
        organ_id = f"ORGAN:{r['body_concept']}"
        dom_id = f"DOMAIN:{r['semantic_domain']}"
        lang_id = f"LANG:{r['language']}"

        nodes.setdefault(organ_id, {"id": organ_id, "label": r["body_concept"], "group": "organ"})
        nodes.setdefault(dom_id, {"id": dom_id, "label": r["semantic_domain"], "group": "domain"})
        nodes.setdefault(lang_id, {"id": lang_id, "label": r["language"], "group": "language"})

        edges.append(
            {
                "source": organ_id,
                "target": dom_id,
                "label": f"{r['language']}: {r['lexical_form']}",
                "relation_type": r["relation_type"],
                "analytical_level": r["analytical_level"],
                "record_id": r["record_id"],
            }
        )
        edges.append(
            {
                "source": lang_id,
                "target": organ_id,
                "label": r["lexical_form"],
                "relation_type": "attests",
                "analytical_level": r["analytical_level"],
                "record_id": r["record_id"],
            }
        )

        if r["language"] in LANGUAGE_COORDS:
            lat, lon = LANGUAGE_COORDS[r["language"]]
            geo_points.append(
                {
                    "language": r["language"],
                    "family": r["family"],
                    "lat": lat,
                    "lon": lon,
                    "body_concept": r["body_concept"],
                    "lexical_form": r["lexical_form"],
                    "extended_meaning": r["extended_meaning"],
                    "semantic_domain": r["semantic_domain"],
                }
            )

    return {
        "tool": "build_semantic_graph_data",
        "node_count": len(nodes),
        "edge_count": len(edges),
        "nodes": list(nodes.values()),
        "edges": edges,
        "geo_points": geo_points,
    }


# ---------------------------------------------------------------------------
# CLICS4 v1.0 Large-Scale Retrieval Tools (Zenodo DOI: 10.5281/zenodo.19608447)
# ---------------------------------------------------------------------------
CLICS4_COLEX_PATH = DATA_DIR / "clics4_anatomical_colexifications.csv"
CLICS4_ANAT_FORMS_PATH = DATA_DIR / "clics4_anatomical_forms.csv"
CLICS4_TARGET_FORMS_PATH = DATA_DIR / "clics4_target_languages_forms.csv"


def _load_csv_rows(path: Path) -> List[Dict[str, str]]:
    import csv
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def query_clics4_colexifications(
    concept: str,
    min_families: int = 1,
    top_n: int = 20,
) -> Dict[str, Any]:
    """Retrieve verified CLICS4 v1.0 cross-linguistic colexification edges for an anatomical concept."""
    c_norm = concept.strip().upper()
    rows = _load_csv_rows(CLICS4_COLEX_PATH)
    matched = []
    for r in rows:
        if r.get("Anchor_Concept", "").upper() == c_norm or r.get("Colexified_Concept", "").upper() == c_norm:
            fam_cnt = int(r.get("Family_Count") or 0)
            if fam_cnt >= min_families:
                matched.append({
                    "pair": r["Pair"],
                    "partner_concept": r["Colexified_Concept"] if r["Anchor_Concept"].upper() == c_norm else r["Anchor_Concept"],
                    "form_count": int(r["Form_Count"] or 0),
                    "variety_count": int(r["Variety_Count"] or 0),
                    "language_count": int(r["Language_Count"] or 0),
                    "family_count": fam_cnt,
                    "family_weight": round(float(r["Family_Weight"]), 4) if r.get("Family_Weight") else None,
                })
    matched.sort(key=lambda x: (-x["family_count"], -x["language_count"]))
    return {
        "tool": "query_clics4_colexifications",
        "source": "CLICS4 v1.0 (Tjuka et al., 2026; Zenodo 10.5281/zenodo.19608447)",
        "query_concept": c_norm,
        "total_matching_edges": len(matched),
        "top_edges": matched[:top_n],
        "analytical_note": "CLICS4 colexification indicates shared lexical form only; treat as a typological hypothesis rather than automatic proof of metaphor or medical doctrine.",
    }


def query_clics4_forms(
    concept: Optional[str] = None,
    language: Optional[str] = None,
    family: Optional[str] = None,
    limit: int = 40,
) -> Dict[str, Any]:
    """Query attested CLICS4 v1.0 word forms across 22,821 global anatomical rows or 15,940 target-language rows."""
    from collections import Counter

    c_norm = concept.strip().lower() if concept else None
    l_norm = language.strip().lower() if language else None
    f_norm = family.strip().lower() if family else None

    # Use target-language table when querying a specific target language without restricting to anatomical concepts
    use_target = bool(l_norm and not c_norm)
    rows = _load_csv_rows(CLICS4_TARGET_FORMS_PATH if use_target else CLICS4_ANAT_FORMS_PATH)

    matched = []
    fam_counts: Counter = Counter()
    macro_counts: Counter = Counter()
    for r in rows:
        if c_norm and r.get("Parameter_ID", "").lower() != c_norm and r.get("Concepticon_Gloss", "").lower() != c_norm:
            continue
        if l_norm:
            lang_fields = (r.get("Language_Name", "") + " " + r.get("Target_Group", "") + " " + r.get("Glottocode", "")).lower()
            if l_norm not in lang_fields:
                continue
        if f_norm and f_norm not in r.get("Family", "").lower():
            continue
        matched.append({
            "language": r["Language_Name"],
            "glottocode": r["Glottocode"],
            "family": r["Family"],
            "macroarea": r["Macroarea"],
            "concept": r["Concepticon_Gloss"],
            "concepticon_id": r["Concepticon_ID"],
            "form": r["Form"],
            "segments": r["Segments"],
            "source": r["Source"],
        })
        if r.get("Family"):
            fam_counts[r["Family"]] += 1
        if r.get("Macroarea"):
            macro_counts[r["Macroarea"]] += 1

    return {
        "tool": "query_clics4_forms",
        "source": "CLICS4 v1.0 (Tjuka et al., 2026; Zenodo 10.5281/zenodo.19608447)",
        "filters": {"concept": concept, "language": language, "family": family},
        "total_matching_rows": len(matched),
        "unique_families": len(fam_counts),
        "top_families": fam_counts.most_common(10),
        "macroarea_distribution": dict(macro_counts),
        "sample_forms": matched[:limit],
    }


def query_abvd_austronesian(
    concept: str | None = None,
    formosan_only: bool = False,
    indonesian_only: bool = False,
    limit: int = 20,
) -> Dict[str, Any]:
    """Query ABVD Austronesian anatomical forms (14,308 rows incl. 763 Formosan rows)."""
    path = DATA_DIR / "abvd_anatomical_forms.csv"
    rows = _load_csv_rows(path)
    out = []
    c_up = concept.strip().upper() if concept else None
    for r in rows:
        if c_up and c_up not in r.get("Concepticon_Gloss", "").upper():
            continue
        if formosan_only and r.get("Is_Formosan", "").lower() != "yes":
            continue
        if indonesian_only and r.get("Is_Indonesian_Malay", "").lower() != "yes":
            continue
        out.append(r)
    return {
        "source": "ABVD (lexibank/abvd)",
        "concept_filter": concept,
        "formosan_only": formosan_only,
        "indonesian_only": indonesian_only,
        "total_matches": len(out),
        "sample_rows": out[:limit],
        "missing_data_flag": len(out) == 0,
    }


def query_concepticon(
    query_term: str,
    semantic_field: str | None = None,
    limit: int = 15,
) -> Dict[str, Any]:
    """Query SOMINGUA's 836-concept Concepticon subset, 264 relations, and verified CLICS4 gaps."""
    concepts = _load_csv_rows(DATA_DIR / "concepticon_project_concepts.csv")
    relations = _load_csv_rows(DATA_DIR / "concepticon_project_relations.csv")
    summary_path = DATA_DIR / "concepticon_summary.json"
    gaps = []
    if summary_path.exists():
        gaps = json.loads(summary_path.read_text(encoding="utf-8")).get("verified_missing_in_clics4_v1", [])

    q = query_term.strip().upper()
    matched_concepts = []
    matched_ids = set()
    for c in concepts:
        if semantic_field and semantic_field.lower() not in c.get("Semantic_Field", "").lower():
            continue
        if q in c.get("Gloss", "").upper() or q == c.get("Concepticon_ID", "") or q in c.get("Definition", "").upper():
            matched_concepts.append(c)
            matched_ids.add(c["Concepticon_ID"])

    matched_rels = [
        r for r in relations
        if r.get("Source_ID") in matched_ids or r.get("Target_ID") in matched_ids
        or q in r.get("Source_Gloss", "").upper() or q in r.get("Target_Gloss", "").upper()
    ]
    gap_notes = [g for g in gaps if q in g.get("Gloss", "").upper() or q == g.get("Concepticon_ID", "")]

    return {
        "source": "CLDF Concepticon (836 SOMINGUA-scope concepts)",
        "query": query_term,
        "matched_concepts_count": len(matched_concepts),
        "concepts": matched_concepts[:limit],
        "relations": matched_rels[:limit],
        "clics4_coverage_gap_notes": gap_notes,
        "missing_data_flag": len(matched_concepts) == 0,
    }


def query_classic_corpus(
    language: str | None = None,
    concept: str | None = None,
    keyword: str | None = None,
    limit: int = 12,
) -> Dict[str, Any]:
    """Query verbatim literary attestations (662 rows) and dated historical attestations (41 rows)."""
    classic = _load_csv_rows(DATA_DIR / "classic_corpus_attestations.csv")
    hist = _load_csv_rows(DATA_DIR / "historical_attestations.csv")

    def match_row(r: Dict[str, str], concept_col: str, text_col: str) -> bool:
        if language and language.lower() not in r.get("language", "").lower():
            return False
        if concept and concept.upper() not in r.get(concept_col, "").upper():
            return False
        if keyword:
            kw = keyword.lower()
            blob = " ".join(str(v) for v in r.values()).lower()
            if kw not in blob:
                return False
        return True

    c_hits = [r for r in classic if match_row(r, "body_concept", "verbatim_line")]
    h_hits = [r for r in hist if match_row(r, "body_concept", "verbatim_quote")]
    return {
        "source": "SOMINGUA Classic Literary & Historical Corpus (703 verbatim rows)",
        "language_filter": language,
        "concept_filter": concept,
        "keyword_filter": keyword,
        "classic_total_matches": len(c_hits),
        "historical_total_matches": len(h_hits),
        "classic_attestations": c_hits[:limit],
        "historical_attestations": h_hits[:limit],
        "missing_data_flag": (len(c_hits) + len(h_hits)) == 0,
    }


def query_moedict(term_or_concept: str, limit: int = 10) -> Dict[str, Any]:
    """Query 50 verified Taiwan MoEDict Mandarin anatomical entries."""
    path = DATA_DIR / "moedict_mandarin_idioms.json"
    entries = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    q = term_or_concept.strip().lower()
    hits = [
        e for e in entries
        if q in e.get("term", "").lower()
        or q in e.get("body_concept", "").lower()
        or q in e.get("primary_definition", "").lower()
    ]
    return {
        "source": "Taiwan MOE Revised Mandarin Dictionary (MoEDict API, 50 verified entries)",
        "query": term_or_concept,
        "total_matches": len(hits),
        "entries": hits[:limit],
        "missing_data_flag": len(hits) == 0,
    }


def query_knowledge_graph(node_query: str, limit: int = 15) -> Dict[str, Any]:
    """Query SOMINGUA typed multi-layer Knowledge Graph neighbors."""
    kg_path = DATA_DIR.parent / "eval_outputs" / "somingua_kg.json"
    if not kg_path.exists():
        return {"source": "SOMINGUA KG", "error": "KG file not found", "missing_data_flag": True}
    kg = json.loads(kg_path.read_text(encoding="utf-8"))
    q = node_query.strip().lower()
    nodes = {n["id"]: n for n in kg.get("nodes", [])}
    matched_ids = [
        nid for nid, n in nodes.items()
        if q in nid.lower() or q in str(n.get("label", "")).lower()
    ]
    edges = kg.get("edges", kg.get("links", []))
    neighbors = []
    for e in edges:
        if e["source"] in matched_ids or e["target"] in matched_ids:
            neighbors.append(e)
    return {
        "source": "SOMINGUA Typed Multi-Layer Knowledge Graph",
        "query": node_query,
        "matched_nodes": [nodes[nid] for nid in matched_ids[:limit]],
        "connected_edges_count": len(neighbors),
        "connected_edges": neighbors[:limit],
        "missing_data_flag": len(matched_ids) == 0,
    }


def query_cultural_tradition(language: str | None = None) -> dict[str, Any]:
    """Query Level-2 Cultural-Philosophical reference profiles across the 6 SOMINGUA traditions."""
    path = DATA_DIR / "cultural_traditions_reference.json"
    if not path.exists():
        return {"matched_count": 0, "traditions": []}
    profiles = json.loads(path.read_text(encoding="utf-8"))
    if language:
        lang_low = language.strip().lower()
        profiles = [p for p in profiles if lang_low in p["language"].lower()]
    return {"matched_count": len(profiles), "traditions": profiles}
