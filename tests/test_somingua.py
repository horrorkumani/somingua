#!/usr/bin/env python3
"""Unit tests for SOMINGUA data integrity, retrieval tools, validator, and agent."""

import json
import unittest
from collections import Counter
from pathlib import Path

from src.agent import load_skills_text, run_agent
from src.retrieval_tools import (
    load_curated_records,
    load_tcm_reference,
    query_abvd_austronesian,
    query_anatomical_concept,
    query_classic_corpus,
    query_clics4_colexifications,
    query_concepticon,
    query_knowledge_graph,
    query_moedict,
)
from tools.validate_somingua_output import validate_output


class TestSominguaIntegrity(unittest.TestCase):
    def test_curated_records_balanced_90(self):
        records = load_curated_records()
        self.assertEqual(len(records), 90)
        ids = [r["record_id"] for r in records]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate record_id found")
        by_lang = Counter(r["language"] for r in records)
        for lang in ["Vietnamese", "Mandarin", "English", "French", "Turkish", "Indonesian"]:
            self.assertEqual(by_lang[lang], 15, f"Expected 15 entries for {lang}")

    def test_tcm_reference_complete_11(self):
        tcm = load_tcm_reference()
        self.assertEqual(len(tcm), 11)
        cats = Counter(x["category"] for x in tcm)
        self.assertEqual(cats["Five Zàng (五臟)"], 5)

    def test_all_new_retrieval_tools(self):
        clics = query_clics4_colexifications("SPLEEN", top_n=5)
        self.assertGreater(clics.get("total_matching_edges", 0), 0)

        abvd = query_abvd_austronesian("LIVER", formosan_only=True, limit=5)
        self.assertGreater(abvd["total_matches"], 0)

        conc = query_concepticon("GALL BLADDER")
        self.assertGreater(conc["matched_concepts_count"], 0)
        self.assertGreater(len(conc["clics4_coverage_gap_notes"]), 0)

        lit = query_classic_corpus(language="Vietnamese", concept="HEART", limit=5)
        self.assertGreater(lit["classic_total_matches"], 0)

        moe = query_moedict("HEART", limit=5)
        self.assertGreater(moe["total_matches"], 0)

        kg = query_knowledge_graph("LIVER", limit=5)
        self.assertGreater(kg["connected_edges_count"], 0)

    def test_three_skills_loaded(self):
        txt = load_skills_text()
        self.assertIn("Three-Level Analytical Separation", txt)
        self.assertIn("Missing-Data Abstention", txt)
        self.assertIn("Diachronic & Primary-Source Grounding", txt)

    def test_validator_pass_and_trap_detection(self):
        # Good grounded output
        good = (
            "Linguistic level: IND_LIVER_02 shows hati. Cultural level: Malay-Islamic model. "
            "Medical/TCM level: TCM_02 is separate and not applicable to Indonesian."
        )
        res_ok = validate_output(good, missing_expected=False, require_citations=True, require_three_levels=True)
        self.assertEqual(res_ok["status"], "OK")

        # Trap 1: Hallucinated record ID
        bad_id = "Linguistic: VIE_LIVER_99. Cultural: none. Medical/TCM: none."
        res_bad_id = validate_output(bad_id)
        self.assertEqual(res_bad_id["status"], "ERROR")
        self.assertIn("VIE_LIVER_99", res_bad_id["invalid_citations_found"])

        # Trap 2: TCM conflation on Indonesian hati
        bad_tcm = "Indonesian hati comes from TCM liver doctrine (IND_LIVER_02)."
        res_tcm = validate_output(bad_tcm)
        self.assertEqual(res_tcm["status"], "ERROR")

        # Trap 3: Missing abstention when expected
        bad_abs = "VIE_BRAIN_01 was first attested in the 14th century."
        res_abs = validate_output(bad_abs, missing_expected=True)
        self.assertEqual(res_abs["status"], "ERROR")

    def test_offline_agent_end_to_end(self):
        out = run_agent(
            "Compare LIVER metaphors in Vietnamese, Mandarin, Turkish, and Indonesian, and separate TCM.",
            provider="offline",
            condition="full_somingua",
        )
        self.assertEqual(out["validation"]["status"], "OK", out["validation"])
        self.assertGreater(out["retrieved_counts"]["curated_records"], 0)
        self.assertGreater(out["retrieved_counts"]["tcm_records"], 0)

        # Gap query test (GALL BLADDER)
        out_gap = run_agent(
            "What does CLICS4 say about GALLBLADDER across languages?",
            provider="offline",
            condition="full_somingua",
        )
        self.assertEqual(out_gap["validation"]["status"], "OK", out_gap["validation"])
        self.assertTrue(out_gap["validation"]["has_abstention_disclosure"])


if __name__ == "__main__":
    unittest.main()
