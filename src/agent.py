"""Retrieval-grounded neuro-symbolic LLM agent for SOMINGUA.

Supports 3 explicit ablation conditions for RQ4 evaluation:
- 'standalone': Direct LLM query with minimal prompt (no skills, no retrieval, no validator)
- 'skills_only': LLM + 3 refactored SKILL.md modules (no external retrieval tools)
- 'full_somingua': Full retrieval tools (90-entry 3-layer atlas, 11-organ TCM, CLICS4,
  ABVD, Concepticon, Classic Corpus, MoEDict, KG) + 3 SKILL.md modules + deterministic validator

Supports 4 providers (all $0 options supported):
- 'offline' (default if no API key): deterministic grounded synthesis directly from tools
- 'gemini': Google AI Studio free tier (`GEMINI_API_KEY`, e.g., gemini-3.8-flash / gemma-4)
- 'ollama': Local OpenAI-compatible Ollama endpoint (http://localhost:11434/v1)
- 'openai': OpenAI API (requires OPENAI_API_KEY)
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.retrieval_tools import (
    compare_conceptual_views,
    compare_cross_linguistic,
    query_abvd_austronesian,
    query_anatomical_concept,
    query_classic_corpus,
    query_clics4_colexifications,
    query_clics4_forms,
    query_concepticon,
    query_cultural_tradition,
    query_knowledge_graph,
    query_moedict,
)
from tools.validate_somingua_output import validate_output

BASE_DIR = Path(__file__).resolve().parent.parent
SKILLS_DIR = BASE_DIR / "skills"
MEMORY_PATH = BASE_DIR / "memory" / "episodic_memory.json"

CONCEPTS = [
    "HEAD", "HEART", "LIVER", "STOMACH", "BELLY",
    "BRAIN", "LUNG", "KIDNEY", "GALLBLADDER", "SPLEEN", "INTESTINES",
]
LANGUAGES = ["Vietnamese", "Mandarin", "English", "French", "Turkish", "Indonesian"]

STANDALONE_PROMPT = (
    "You are a helpful linguistics assistant. Answer the user's question about "
    "body-part metaphors, idioms, or cross-linguistic semantics clearly and concisely."
)

SYSTEM_PROMPT = """You are SOMINGUA, a retrieval-grounded comparative linguistics assistant.
Rules:
1. Answer ONLY from the retrieved JSON records provided by the tools.
2. Keep the three analytical levels strictly separate: Linguistic, Cultural-Philosophical, and Traditional Medical (TCM).
3. NEVER assume a shared lexical form (colexification) or non-Sinospheric idiom reflects TCM influence.
4. Cite exact record_id values (e.g., VIE_LIVER_01, CMN_SPLEEN_01, TCM_02) for every claim.
5. If a record has missing_data_flag=true, or a Concepticon concept is absent from CLICS4 v1.0, explicitly state that the evidence is unavailable in the current dataset—never fabricate historical dates, quotes, or unattested idioms.
"""


def load_skills_text() -> str:
    """Load all SKILL.md modules from skills/."""
    chunks = []
    if SKILLS_DIR.exists():
        for skill_md in sorted(SKILLS_DIR.glob("*/SKILL.md")):
            chunks.append(skill_md.read_text(encoding="utf-8").strip())
    return "\n\n---\n\n".join(chunks)


def _extract_entities(user_query: str) -> dict[str, Any]:
    q_up = user_query.upper()
    q_low = user_query.lower()

    matched_concepts = [c for c in CONCEPTS if re.search(rf"(?<![A-ZÀ-ỴĞİÖŞÜÇ]){re.escape(c)}(?![A-ZÀ-ỴĞİÖŞÜÇ])", q_up)]
    # Alias matching
    alias_map = {
        "GALL BLADDER": "GALLBLADDER", "GALL": "GALLBLADDER", "BILE": "GALLBLADDER", "MẬT": "GALLBLADDER", "膽": "GALLBLADDER", "ÖDÜ": "GALLBLADDER", "EMPEDU": "GALLBLADDER",
        "GUT": "INTESTINES", "RUỘT": "INTESTINES", "腸": "INTESTINES", "TRIPE": "INTESTINES", "BAĞIRSAK": "INTESTINES", "USUS": "INTESTINES",
        "LÒNG": "HEART", "TÂM": "HEART", "GÖNÜL": "HEART", "YÜREK": "HEART", "KALP": "HEART", "KALBİ": "HEART", "CŒUR": "HEART", "心": "HEART", "JANTUNG": "HEART",
        "GAN": "LIVER", "HATI": "LIVER", "CİĞER": "LIVER", "FOIE": "LIVER", "肝": "LIVER",
        "脾": "SPLEEN", "RATE": "SPLEEN", "LÁ LÁCH": "SPLEEN", "TỲ": "SPLEEN", "DALAK": "SPLEEN", "LIMPA": "SPLEEN",
        "腎": "KIDNEY", "THẬN": "KIDNEY", "REINS": "KIDNEY", "BÖBREK": "KIDNEY", "GINJAL": "KIDNEY",
        "肺": "LUNG", "PHỔI": "LUNG", "POUMONS": "LUNG", "AKCİĞER": "LUNG", "PARU-PARU": "LUNG",
        "胃": "STOMACH", "DẠ": "STOMACH", "ESTOMAC": "STOMACH", "MİDE": "STOMACH", "LAMBUNG": "STOMACH",
        "ĐẦU": "HEAD", "TÊTE": "HEAD", "BAŞ": "HEAD", "KAFA": "HEAD", "KEPALA": "HEAD", "頭": "HEAD",
        "BỤNG": "BELLY", "VENTRE": "BELLY", "PERUT": "BELLY", "KARIN": "BELLY", "KARN": "BELLY", "肚": "BELLY", "腹": "BELLY",
        "ÓC": "BRAIN", "NÃO": "BRAIN", "CERVELLE": "BRAIN", "CERVEAU": "BRAIN", "BEYİN": "BRAIN", "BEYNİ": "BRAIN", "OTAK": "BRAIN", "腦": "BRAIN",
    }
    for alias, canon in sorted(alias_map.items(), key=lambda kv: -len(kv[0])):
        is_cjk = bool(re.search(r"[\u4e00-\u9fff]", alias))
        found = (alias in q_up) if is_cjk else bool(re.search(rf"(?<![\wÀ-ỵğışöçüĞİŞÖÇÜ]){re.escape(alias)}(?![\wÀ-ỵğışöçüĞİŞÖÇÜ])", q_up))
        if found and canon not in matched_concepts:
            matched_concepts.append(canon)

    matched_langs = [l for l in LANGUAGES if l.lower() in q_low]
    if "chinese" in q_low and "Mandarin" not in matched_langs:
        matched_langs.append("Mandarin")
    if "malay" in q_low and "Indonesian" not in matched_langs:
        matched_langs.append("Indonesian")

    wants_tcm = any(k in q_low for k in ["tcm", "traditional chinese medicine", "neijing", "zang", "zàng", "medical", "脾氣", "腎"])
    wants_history = any(k in q_low for k in ["history", "historical", "diachronic", "century", "first attested", "etymolog", "classic", "truyện kiều", "shakespeare", "molière", "yunus", "gurindam"])
    wants_typology = any(k in q_low for k in ["clics", "colexif", "abvd", "austronesian", "formosan", "concepticon", "typolog", "universal", "macroarea"])

    if re.search(r"\btim\b", q_low) and "HEART" not in matched_concepts:
        matched_concepts.append("HEART")
    return {
        "concepts": matched_concepts,
        "languages": matched_langs,
        "wants_tcm": wants_tcm,
        "wants_history": wants_history,
        "wants_typology": wants_typology,
    }


def retrieve_evidence_bundle(user_query: str) -> dict[str, Any]:
    """Run all relevant SOMINGUA retrieval tools for a query and return structured evidence."""
    ent = _extract_entities(user_query)
    concepts = ent["concepts"]
    langs = ent["languages"]
    primary_concept = concepts[0] if concepts else None
    primary_lang = langs[0] if langs else None

    bundle: dict[str, Any] = {
        "detected_entities": ent,
        "curated_records": [],
        "tcm_records": [],
        "cultural_traditions": [],
        "clics4_colexifications": None,
        "abvd_summary": None,
        "concepticon_info": None,
        "classic_corpus": None,
        "moedict": None,
        "kg_neighbors": None,
        "any_missing_data_flag": False,
    }

    # 1. Curated 3-layer atlas + TCM (retrieve across matched concepts & languages)
    recs = []
    seen_rids = set()
    target_concepts = concepts[:3] if concepts else [None]
    target_langs = langs if langs else [None]
    if concepts or langs:
        for tc in target_concepts:
            for lg in target_langs:
                res = query_anatomical_concept(concept=tc, language=lg)
                for r in res.get("records", []):
                    if r["record_id"] not in seen_rids:
                        seen_rids.add(r["record_id"])
                        recs.append(r)
    bundle["curated_records"] = recs

    if ent["wants_tcm"] or primary_concept:
        views = compare_conceptual_views(primary_concept or "LIVER")
        tcm_ref = views.get("tcm_reference", [])
        bundle["tcm_records"] = tcm_ref if isinstance(tcm_ref, list) else []
        if not bundle["curated_records"]:
            bundle["curated_records"] = views.get("linguistic_and_cultural_records", [])

    # 1b. Level-2 Cultural-Philosophical reference profiles
    if langs:
        ct_all = []
        for lg in langs:
            ct_all.extend(query_cultural_tradition(lg).get("traditions", []))
        bundle["cultural_traditions"] = ct_all

    # 2. CLICS4 & Concepticon (always check when concept or typology mentioned)
    if primary_concept:
        bundle["clics4_colexifications"] = query_clics4_colexifications(primary_concept, top_n=8)
        conc_query = "GALL BLADDER" if primary_concept == "GALLBLADDER" else primary_concept
        q_up_chk = user_query.upper()
        for gap_kw in ("GALL BLADDER", "COURAGE", "THOUGHT", "THINK"):
            if gap_kw in q_up_chk:
                conc_query = gap_kw
                break
        bundle["concepticon_info"] = query_concepticon(conc_query, limit=6)
        bundle["kg_neighbors"] = query_knowledge_graph(primary_concept, limit=10)

    # 3. ABVD Austronesian
    if ent["wants_typology"] or "Indonesian" in langs or "formosan" in user_query.lower():
        bundle["abvd_summary"] = query_abvd_austronesian(
            concept=primary_concept,
            formosan_only="formosan" in user_query.lower(),
            indonesian_only="Indonesian" in langs and "formosan" not in user_query.lower(),
            limit=8,
        )

    # 4. Classic literary & historical corpus + MoEDict
    if ent["wants_history"] or primary_concept or primary_lang:
        bundle["classic_corpus"] = query_classic_corpus(
            language=primary_lang,
            concept=primary_concept,
            limit=6,
        )
    if "Mandarin" in langs or ent["wants_tcm"] or re.search(r"[\u4e00-\u9fff]", user_query):
        bundle["moedict"] = query_moedict(primary_concept or "HEART", limit=6)

    # Compute missing_data_flag across bundle
    has_missing = any(r.get("missing_data_flag") for r in bundle["curated_records"])
    if bundle["concepticon_info"] and bundle["concepticon_info"].get("clics4_coverage_gap_notes"):
        has_missing = True
    if not bundle["curated_records"] and not bundle["tcm_records"]:
        has_missing = True
    bundle["any_missing_data_flag"] = has_missing
    return bundle


def _format_offline_answer(user_query: str, bundle: dict[str, Any]) -> str:
    """Deterministic grounded answer synthesized strictly from retrieved tool records."""
    curated = bundle["curated_records"]
    tcm = bundle["tcm_records"]
    ling = [r for r in curated if r.get("analytical_level") == "linguistic"]
    cult = [r for r in curated if r.get("analytical_level") == "cultural"]
    med_cur = [r for r in curated if r.get("analytical_level") == "medical"]

    lines = [f"### SOMINGUA Retrieval-Grounded Analysis: {user_query.strip()}"]

    lines.append("\n**1. Linguistic Level (Everyday Idioms & Lexical Polysemy)**")
    if ling:
        for r in ling[:6]:
            lines.append(
                f"- `{r['record_id']}` ({r['language']}, {r['body_concept']}): **{r['lexical_form']}** "
                f"(lit. *{r['literal_gloss']}*) → {r['extended_meaning']} [{r['semantic_domain']}]. "
                f"Source: {r['period_and_source']}."
            )
    else:
        lines.append("- No everyday linguistic records matched in the current curated atlas.")

    lines.append("\n**2. Cultural–Philosophical Level (Documented Conceptual Models)**")
    if cult:
        for r in cult[:6]:
            lines.append(
                f"- `{r['record_id']}` ({r['language']}, {r['body_concept']}): **{r['lexical_form']}** → "
                f"{r['extended_meaning']}. Tradition: {r.get('cultural_philosophical_tradition', 'N/A')}. "
                f"TCM boundary: {r.get('tcm_overlap_note', 'Separated from TCM')}."
            )
    else:
        lines.append("- No cultural-level records matched for this specific filter.")
    for ct in bundle.get("cultural_traditions", [])[:2]:
        q0 = ct["canonical_primary_texts"][0]
        lines.append(
            f"- `{ct['culture_id']}` ({ct['language']} — {ct['tradition_name']}): "
            f"{ct['core_conceptual_paradigm']}. Primary anchor: {q0['author']}, *{q0['work']}* ({q0['period']}). "
            f"TCM boundary: {ct['tcm_boundary_statement']}"
        )

    lines.append("\n**3. Traditional Medical Level (TCM — *Huangdi Neijing Suwen*)**")
    if tcm or med_cur:
        for t in tcm[:4]:
            funcs = ", ".join(t.get("associated_functions", []))
            lines.append(
                f"- `{t['tcm_id']}` ({t['body_concept']} {t['chinese_term']}): {funcs}. "
                f"{t['tcm_doctrine_note']} [{t['source_anchor']}]."
            )
        for r in med_cur[:3]:
            lines.append(
                f"- `{r['record_id']}` ({r['language']}): **{r['lexical_form']}** → {r['extended_meaning']}."
            )
    else:
        lines.append("- Not applicable / no matching TCM reference entry.")

    # Typology & Coverage Gap Honesty
    if bundle.get("clics4_colexifications") and bundle["clics4_colexifications"].get("top_edges"):
        top_c = bundle["clics4_colexifications"]["top_edges"][:3]
        c_str = "; ".join(f"{x.get('pair', x.get('Pair', ''))} ({x.get('language_count', x.get('Language_Count', 0))} langs, {x.get('family_count', x.get('Family_Count', 0))} fams)" for x in top_c)
        lines.append(f"\n**Typological Baseline (CLICS⁴ v1.0):** {c_str}.")

    if bundle.get("concepticon_info") and bundle["concepticon_info"].get("clics4_coverage_gap_notes"):
        for g in bundle["concepticon_info"]["clics4_coverage_gap_notes"]:
            lines.append(f"\n**Coverage-Gap Disclosure:** `{g['Gloss']}` (Concepticon {g['Concepticon_ID']}): {g['Note']}")

    if bundle.get("any_missing_data_flag"):
        missing_ids = [r["record_id"] for r in curated if r.get("missing_data_flag")]
        lines.append(
            f"\n**Missing-Evidence Disclosure:** Exact diachronic first-attestation evidence is currently "
            f"missing/unavailable in the retrieved primary corpus for: {', '.join(missing_ids[:8]) or 'this query'}."
        )

    return "\n".join(lines)


def _call_llm(provider: str, model: str, system_text: str, user_text: str) -> str:
    if provider == "gemini":
        from google import genai
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not set.")
        client = genai.Client(api_key=api_key)
        resp = client.models.generate_content(
            model=model or "gemini-3.8-flash",
            contents=f"{system_text}\n\n---\n\n{user_text}",
        )
        return resp.text or ""
    elif provider in ("ollama", "openai"):
        from openai import OpenAI
        if provider == "ollama":
            client = OpenAI(base_url=os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434/v1"), api_key="ollama")
            use_model = model or os.environ.get("OLLAMA_MODEL", "gemma3:4b")
        else:
            client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
            use_model = model or "gpt-4o-mini"
        resp = client.chat.completions.create(
            model=use_model,
            messages=[
                {"role": "system", "content": system_text},
                {"role": "user", "content": user_text},
            ],
            temperature=0.1,
        )
        return resp.choices[0].message.content or ""
    raise ValueError(f"Unsupported provider: {provider}")


def _append_episodic_log(user_query: str, condition: str, validation_status: str) -> None:
    """Lightweight session cache (kept strictly separate from analytical grounding)."""
    try:
        MEMORY_PATH.parent.mkdir(parents=True, exist_ok=True)
        data = json.loads(MEMORY_PATH.read_text(encoding="utf-8")) if MEMORY_PATH.exists() else {"sessions": []}
        if not isinstance(data, dict):
            data = {"sessions": []}
        data.setdefault("recent_queries", []).append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "query": user_query[:160],
            "condition": condition,
            "validation_status": validation_status,
        })
        data["recent_queries"] = data["recent_queries"][-25:]
        MEMORY_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


def run_agent(
    user_query: str,
    provider: str = "offline",
    model: str = "",
    condition: str = "full_somingua",
    log_memory: bool = False,
) -> dict[str, Any]:
    """Execute SOMINGUA under the chosen ablation condition and provider."""
    if condition not in ("standalone", "skills_only", "full_somingua"):
        raise ValueError(f"Unknown condition: {condition}")

    bundle = retrieve_evidence_bundle(user_query) if condition == "full_somingua" else None
    skills_text = load_skills_text() if condition in ("skills_only", "full_somingua") else ""

    if provider == "offline":
        if condition == "full_somingua" and bundle is not None:
            answer = _format_offline_answer(user_query, bundle)
        else:
            answer = "[Offline mode requires condition='full_somingua' for deterministic synthesis.]"
    else:
        if condition == "standalone":
            answer = _call_llm(provider, model, STANDALONE_PROMPT, user_query)
        elif condition == "skills_only":
            sys_prompt = f"{SYSTEM_PROMPT}\n\n# Domain Skills\n{skills_text}"
            answer = _call_llm(provider, model, sys_prompt, user_query)
        else:
            sys_prompt = f"{SYSTEM_PROMPT}\n\n# Domain Skills\n{skills_text}"
            compact_bundle = json.dumps(bundle, ensure_ascii=False, indent=1)[:14000]
            prompt = f"User Question:\n{user_query}\n\nRetrieved SOMINGUA Evidence (JSON):\n{compact_bundle}"
            answer = _call_llm(provider, model, sys_prompt, prompt)

    validation = validate_output(
        answer,
        missing_expected=bool(bundle and bundle.get("any_missing_data_flag")),
        require_citations=(condition == "full_somingua"),
        require_three_levels=(condition == "full_somingua"),
    )

    if log_memory:
        _append_episodic_log(user_query, condition, validation["status"])

    return {
        "query": user_query,
        "provider": provider,
        "model": model or ("deterministic_offline" if provider == "offline" else "default"),
        "condition": condition,
        "answer": answer,
        "validation": validation,
        "retrieved_counts": {
            "curated_records": len(bundle["curated_records"]) if bundle else 0,
            "tcm_records": len(bundle["tcm_records"]) if bundle else 0,
            "any_missing_data_flag": bundle["any_missing_data_flag"] if bundle else False,
        },
    }
