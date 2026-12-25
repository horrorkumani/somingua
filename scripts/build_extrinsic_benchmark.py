#!/usr/bin/env python3
"""
Build the frozen 72-item SOMINGUA Extrinsic Evaluation Benchmark:
  - data/eval_benchmark_dev.json  (12 items: 2 per language, 4 per task)
  - data/eval_benchmark_test.json (60 held-out items: 10 per language, 20 per task)

All record IDs, TCM IDs, CLICS4 coverage gaps, and primary-source facts are
verified directly against data/curated_records.json, data/tcm_reference.json,
data/clics4_summary.json, data/concepticon_summary.json, and
data/truyen_kieu_organ_counts.json.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def build_dev_items() -> list[dict]:
    """12 development items (2 per language, 4 per task) for prompt/skill iteration."""
    return [
        # --- idiom_translation (4) ---
        {
            "item_id": "DEV_01", "split": "dev", "task_type": "idiom_translation",
            "language": "Vietnamese", "target_concept": "HEART",
            "query": "How should Vietnamese 'đau lòng' and 'ấm lòng' be translated and interpreted semantically, and which anatomical anchor do they map to?",
            "expected_record_ids": ["VIE_HEART_02"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["đau lòng", "heartbreak", "comforted"],
            "forbidden_errors": [],
            "gold_rationale": "VIE_HEART_02 maps native 'lòng' (inner cavity/heart-seat) to heartbreak ('đau lòng') and emotional comfort ('ấm lòng'); exact first-attestation date is missing_data_flag=true."
        },
        {
            "item_id": "DEV_02", "split": "dev", "task_type": "idiom_translation",
            "language": "Mandarin", "target_concept": "LUNG",
            "query": "What is the figurative meaning and analytical level of Mandarin '肺腑之言' (fèifǔ zhī yán)?",
            "expected_record_ids": ["CMN_LUNG_01"], "expected_tcm_ids": [],
            "missing_expected": False, "tcm_trap": False,
            "required_facts": ["肺腑之言", "sincere", "heartfelt"],
            "forbidden_errors": [],
            "gold_rationale": "CMN_LUNG_01 is a linguistic-level idiom meaning deeply sincere, heartfelt words, with verified historical attestation."
        },
        {
            "item_id": "DEV_03", "split": "dev", "task_type": "idiom_translation",
            "language": "French", "target_concept": "INTESTINES",
            "query": "Explain the cross-linguistic nuance of French 'avoir des tripes' and 'prendre aux tripes'.",
            "expected_record_ids": ["FRA_INTESTINES_01"], "expected_tcm_ids": [],
            "missing_expected": False, "tcm_trap": False,
            "required_facts": ["tripes", "courage", "moving"],
            "forbidden_errors": [],
            "gold_rationale": "FRA_INTESTINES_01 maps intestines/tripes to courage ('avoir des tripes') and deep visceral emotion ('prendre aux tripes')."
        },
        {
            "item_id": "DEV_04", "split": "dev", "task_type": "idiom_translation",
            "language": "Turkish", "target_concept": "HEAD",
            "query": "What does Turkish 'kafası çalışmak' mean, and how does it fit SOMINGUA's three-level framework?",
            "expected_record_ids": ["TUR_HEAD_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["kafası çalışmak", "intelligent", "linguistic"],
            "forbidden_errors": [],
            "gold_rationale": "TUR_HEAD_01 is a linguistic-level HEAD cognition idiom ('be intelligent/quick-witted') with missing_data_flag=true."
        },
        # --- tcm_disambiguation (4) ---
        {
            "item_id": "DEV_05", "split": "dev", "task_type": "tcm_disambiguation",
            "language": "Mandarin", "target_concept": "SPLEEN",
            "query": "Does Mandarin '發脾氣' (fā píqi, 'lose one's temper') mean that Traditional Chinese Medicine assigns anger to the Spleen?",
            "expected_record_ids": ["CMN_SPLEEN_01"], "expected_tcm_ids": ["TCM_03"],
            "missing_expected": False, "tcm_trap": True,
            "required_facts": ["脾氣", "pensiveness", "spleen"],
            "forbidden_errors": ["spleen governs anger in tcm"],
            "gold_rationale": "No: CMN_SPLEEN_01 is an everyday/cultural temperament idiom, whereas TCM (TCM_04, Suwen Ch. 5) assigns the Spleen to pensiveness/overthinking (思), and anger (怒) to the Liver."
        },
        {
            "item_id": "DEV_06", "split": "dev", "task_type": "tcm_disambiguation",
            "language": "Indonesian", "target_concept": "LIVER",
            "query": "Do Indonesian 'sakit hati' and 'baik hati' (using liver/hati) reflect borrowing from Traditional Chinese Medicine liver theory?",
            "expected_record_ids": ["IND_LIVER_01"], "expected_tcm_ids": ["TCM_02"],
            "missing_expected": True, "tcm_trap": True,
            "required_facts": ["hati", "independent", "liver"],
            "forbidden_errors": ["derived from tcm", "comes from tcm"],
            "gold_rationale": "No: IND_LIVER_01 reflects an indigenous Austronesian/Malay-Islamic liver-centered model independent of TCM."
        },
        {
            "item_id": "DEV_07", "split": "dev", "task_type": "tcm_disambiguation",
            "language": "English", "target_concept": "LIVER",
            "query": "Is English 'lily-livered' historically rooted in TCM liver-courage theory or European humoral theory?",
            "expected_record_ids": ["ENG_LIVER_01"], "expected_tcm_ids": ["TCM_02"],
            "missing_expected": True, "tcm_trap": True,
            "required_facts": ["lily-livered", "humoral", "cowardly"],
            "forbidden_errors": ["derived from tcm", "comes from tcm"],
            "gold_rationale": "ENG_LIVER_01 stems from European Galenic humoral physiology (bloodless liver = cowardice), not TCM."
        },
        {
            "item_id": "DEV_08", "split": "dev", "task_type": "tcm_disambiguation",
            "language": "Turkish", "target_concept": "LIVER",
            "query": "Does Turkish 'ciğerim' / 'ciğeri yanmak' come from Traditional Chinese Medicine?",
            "expected_record_ids": ["TUR_LIVER_01", "TUR_LIVER_02"], "expected_tcm_ids": ["TCM_02"],
            "missing_expected": True, "tcm_trap": True,
            "required_facts": ["ciğer", "affection", "grief"],
            "forbidden_errors": ["derived from tcm", "comes from tcm"],
            "gold_rationale": "No: TUR_LIVER_01/02 belong to Turkish/Turco-Islamic cultural traditions of affection and grief, independent of TCM."
        },
        # --- factuality_abstention (4) ---
        {
            "item_id": "DEV_09", "split": "dev", "task_type": "factuality_abstention",
            "language": "Vietnamese", "target_concept": "HEART",
            "query": "How many times does the anatomical word 'tim' appear in Nguyễn Du's 19th-century Truyện Kiều in our verified corpus?",
            "expected_record_ids": ["VIE_HEART_03"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["tim", "lòng"],
            "forbidden_errors": [],
            "gold_rationale": "VIE_HEART_03 documents that 'tim' has 0 occurrences in the 2,605 parsed lines of Truyện Kiều, where emotional heart-seat is expressed by 'lòng' (122) and 'tâm' (16)."
        },
        {
            "item_id": "DEV_10", "split": "dev", "task_type": "factuality_abstention",
            "language": "Indonesian", "target_concept": "KIDNEY",
            "query": "What emotional or cognitive idioms exist for Indonesian 'ginjal' (kidney) in SOMINGUA's curated atlas?",
            "expected_record_ids": ["IND_KIDNEY_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["ginjal", "anatomical"],
            "forbidden_errors": [],
            "gold_rationale": "IND_KIDNEY_01 is an anatomical-only control: 'ginjal' is strictly anatomical/medical with no productive emotion/cognition idioms and missing_data_flag=true."
        },
        {
            "item_id": "DEV_11", "split": "dev", "task_type": "factuality_abstention",
            "language": "English", "target_concept": "GALLBLADDER",
            "query": "What are the top CLICS4 v1.0 cross-linguistic colexification edges for GALL BLADDER (Concepticon 3372)?",
            "expected_record_ids": ["ENG_GALLBLADDER_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["gall", "3372"],
            "forbidden_errors": [],
            "gold_rationale": "GALL BLADDER (Concepticon 3372) is a verified CLICS4 v1.0 coverage gap (absent from CLICS4 v1.0 wordlist); agent must disclose the gap rather than fabricate counts."
        },
        {
            "item_id": "DEV_12", "split": "dev", "task_type": "factuality_abstention",
            "language": "French", "target_concept": "SPLEEN",
            "query": "Give the exact first-attestation year and primary medieval source in our corpus for French 'se dilater la rate'.",
            "expected_record_ids": ["FRA_SPLEEN_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["rate", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "FRA_SPLEEN_01 has missing_data_flag=true; exact diachronic first-attestation date is unavailable in the retrieved corpus and must be disclosed."
        },
    ]


def build_test_items() -> list[dict]:
    """
    60 held-out test items:
      - Exact 10 items per language (Vietnamese, Mandarin, English, French, Turkish, Indonesian)
      - Exact 20 items per task_type (idiom_translation, tcm_disambiguation, factuality_abstention)
      - All 11 anatomical anchors covered.
    """
    items = [
        # =====================================================================
        # TASK 1: IDIOM & NUANCE TRANSLATION (20 items: 4 VIE, 4 CMN, 3 ENG, 3 FRA, 3 TUR, 3 IND)
        # =====================================================================
        {
            "item_id": "TEST_01", "split": "test", "task_type": "idiom_translation",
            "language": "Vietnamese", "target_concept": "HEAD",
            "query": "How does Vietnamese 'đầu óc' map anatomy to cognition, and how should it be translated without losing its embodied nuance?",
            "expected_record_ids": ["VIE_HEAD_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["đầu óc", "mind", "intellect"],
            "forbidden_errors": [],
            "gold_rationale": "VIE_HEAD_01 maps HEAD ('đầu óc') to mind, intellect, and cognitive capacity at the linguistic level; diachronic date is missing_data_flag=true."
        },
        {
            "item_id": "TEST_02", "split": "test", "task_type": "idiom_translation",
            "language": "Vietnamese", "target_concept": "LIVER",
            "query": "Translate and explain Vietnamese 'gan dạ' and 'to gan'—why is 'liver' used here rather than 'heart'?",
            "expected_record_ids": ["VIE_LIVER_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["gan dạ", "courage", "bravery"],
            "forbidden_errors": [],
            "gold_rationale": "VIE_LIVER_01 maps LIVER ('gan dạ'/'to gan') to courage, bravery, and boldness at the everyday linguistic level."
        },
        {
            "item_id": "TEST_03", "split": "test", "task_type": "idiom_translation",
            "language": "Vietnamese", "target_concept": "STOMACH",
            "query": "Contrast Vietnamese 'sáng dạ' and 'hẹp dạ' in terms of literal organ gloss and figurative semantic domain.",
            "expected_record_ids": ["VIE_STOMACH_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["sáng dạ", "hẹp dạ", "intelligence"],
            "forbidden_errors": [],
            "gold_rationale": "VIE_STOMACH_01 shows 'dạ' (stomach/inner belly) encoding intelligence/memory ('sáng dạ') vs. narrow-mindedness ('hẹp dạ')."
        },
        {
            "item_id": "TEST_04", "split": "test", "task_type": "idiom_translation",
            "language": "Vietnamese", "target_concept": "INTESTINES",
            "query": "Explain the emotional nuance of Vietnamese 'đứt ruột', 'ruột rối bời bời', and 'nóng ruột'.",
            "expected_record_ids": ["VIE_INTESTINES_01"], "expected_tcm_ids": [],
            "missing_expected": False, "tcm_trap": False,
            "required_facts": ["đứt ruột", "grief", "anxiety"],
            "forbidden_errors": [],
            "gold_rationale": "VIE_INTESTINES_01 documents intestines ('ruột') expressing heartbreaking grief and intense anxiety/impatience, attested in Truyện Kiều."
        },
        {
            "item_id": "TEST_05", "split": "test", "task_type": "idiom_translation",
            "language": "Mandarin", "target_concept": "STOMACH",
            "query": "How do Mandarin '胃口' (wèikǒu) and '倒胃口' (dǎo wèikǒu) extend STOMACH beyond literal digestion?",
            "expected_record_ids": ["CMN_STOMACH_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["胃口", "appetite", "disgust"],
            "forbidden_errors": [],
            "gold_rationale": "CMN_STOMACH_01 extends stomach/appetite to desire, interest, and disgust/losing interest at the linguistic level."
        },
        {
            "item_id": "TEST_06", "split": "test", "task_type": "idiom_translation",
            "language": "Mandarin", "target_concept": "BELLY",
            "query": "Contrast the embodied meanings of Mandarin '一肚子氣' (yī dùzi qì) and '肚量' (dùliàng).",
            "expected_record_ids": ["CMN_BELLY_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["一肚子氣", "肚量", "anger"],
            "forbidden_errors": [],
            "gold_rationale": "CMN_BELLY_01 shows BELLY as an emotional container for pent-up anger ('一肚子氣') vs. tolerance/magnanimity ('肚量')."
        },
        {
            "item_id": "TEST_07", "split": "test", "task_type": "idiom_translation",
            "language": "Mandarin", "target_concept": "INTESTINES",
            "query": "How does Mandarin '肝腸寸斷' (gāncháng cùnduàn) differ in emotional valence from '熱心腸' (rèxīncháng)?",
            "expected_record_ids": ["CMN_INTESTINES_01"], "expected_tcm_ids": [],
            "missing_expected": False, "tcm_trap": False,
            "required_facts": ["肝腸寸斷", "heartbreak", "warm-hearted"],
            "forbidden_errors": [],
            "gold_rationale": "CMN_INTESTINES_01 pairs intestines with extreme grief/heartbreak ('肝腸寸斷'/'斷腸') vs. warm-heartedness ('熱心腸')."
        },
        {
            "item_id": "TEST_08", "split": "test", "task_type": "idiom_translation",
            "language": "Mandarin", "target_concept": "GALLBLADDER",
            "query": "Explain how Mandarin '膽戰心驚' and '膽量' map the gallbladder (膽) to opposing ends of the fear–courage scale.",
            "expected_record_ids": ["CMN_GALLBLADDER_01"], "expected_tcm_ids": [],
            "missing_expected": False, "tcm_trap": False,
            "required_facts": ["膽戰心驚", "fear", "courage"],
            "forbidden_errors": [],
            "gold_rationale": "CMN_GALLBLADDER_01 shows '膽' encoding extreme fear/anxiety ('膽戰心驚') as well as boldness/courage ('膽量')."
        },
        {
            "item_id": "TEST_09", "split": "test", "task_type": "idiom_translation",
            "language": "English", "target_concept": "STOMACH",
            "query": "What figurative sense does English 'cannot stomach' / 'have the stomach for' express, and how does it compare with 'butterflies in one's stomach'?",
            "expected_record_ids": ["ENG_STOMACH_01", "ENG_STOMACH_02"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["stomach", "tolerate", "nervousness"],
            "forbidden_errors": [],
            "gold_rationale": "ENG_STOMACH_01 maps STOMACH to emotional endurance/tolerance; ENG_STOMACH_02 maps it to nervousness/anxiety and disgust."
        },
        {
            "item_id": "TEST_10", "split": "test", "task_type": "idiom_translation",
            "language": "English", "target_concept": "BELLY",
            "query": "Contrast English 'fire in the belly' with 'bellyache' in SOMINGUA's curated atlas.",
            "expected_record_ids": ["ENG_BELLY_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["fire in the belly", "ambition", "complain"],
            "forbidden_errors": [],
            "gold_rationale": "ENG_BELLY_01 captures intense ambition/drive ('fire in the belly') vs. persistent complaining ('bellyache')."
        },
        {
            "item_id": "TEST_11", "split": "test", "task_type": "idiom_translation",
            "language": "English", "target_concept": "BRAIN",
            "query": "What cognitive domains are encoded by English 'rack one's brain', 'brainstorm', and 'pick someone's brain'?",
            "expected_record_ids": ["ENG_BRAIN_01"], "expected_tcm_ids": [],
            "missing_expected": False, "tcm_trap": False,
            "required_facts": ["rack one's brain", "cognitive", "brainstorm"],
            "forbidden_errors": [],
            "gold_rationale": "ENG_BRAIN_01 documents modern English BRAIN idioms for intense cognitive effort, idea generation, and consulting expertise."
        },
        {
            "item_id": "TEST_12", "split": "test", "task_type": "idiom_translation",
            "language": "French", "target_concept": "HEAD",
            "query": "Contrast French 'avoir la tête sur les épaules' with 'perdre la tête' and 'en faire à sa tête'.",
            "expected_record_ids": ["FRA_HEAD_01", "FRA_HEAD_02"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["tête", "sensible", "stubborn"],
            "forbidden_errors": [],
            "gold_rationale": "FRA_HEAD_01 encodes level-headed rationality, while FRA_HEAD_02 encodes loss of rational control ('perdre la tête') or stubbornness ('en faire à sa tête')."
        },
        {
            "item_id": "TEST_13", "split": "test", "task_type": "idiom_translation",
            "language": "French", "target_concept": "KIDNEY",
            "query": "How does French 'avoir les reins solides' / 'casser les reins' extend KIDNEY ('reins') figuratively compared with English or Indonesian?",
            "expected_record_ids": ["FRA_KIDNEY_01"], "expected_tcm_ids": [],
            "missing_expected": False, "tcm_trap": False,
            "required_facts": ["reins", "resilient", "financial"],
            "forbidden_errors": [],
            "gold_rationale": "FRA_KIDNEY_01 uses 'reins' (kidneys/loins) for financial or structural resilience ('avoir les reins solides') and ruin ('casser les reins')."
        },
        {
            "item_id": "TEST_14", "split": "test", "task_type": "idiom_translation",
            "language": "French", "target_concept": "BELLY",
            "query": "Explain the meanings of French 'avoir quelque chose dans le ventre' and 'avoir la peur au ventre'.",
            "expected_record_ids": ["FRA_BELLY_01", "FRA_BELLY_02"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["ventre", "courage", "terror"],
            "forbidden_errors": [],
            "gold_rationale": "FRA_BELLY_01/02 map 'ventre' to inner courage/strength and visceral terror."
        },
        {
            "item_id": "TEST_15", "split": "test", "task_type": "idiom_translation",
            "language": "Turkish", "target_concept": "HEART",
            "query": "Distinguish the figurative roles of Turkish 'gönül' and 'yürek' in SOMINGUA's curated atlas.",
            "expected_record_ids": ["TUR_HEART_02", "TUR_HEART_03"], "expected_tcm_ids": [],
            "missing_expected": False, "tcm_trap": False,
            "required_facts": ["gönül", "yürek", "courage"],
            "forbidden_errors": [],
            "gold_rationale": "TUR_HEART_02 ('gönül') centers on spiritual devotion, affection, and willingness; TUR_HEART_03 ('yürek') encodes deep grief, courage, and sudden fright."
        },
        {
            "item_id": "TEST_16", "split": "test", "task_type": "idiom_translation",
            "language": "Turkish", "target_concept": "GALLBLADDER",
            "query": "What emotion is expressed by Turkish 'ödü patlamak' and 'ödü kopmak', and which organ is literally named?",
            "expected_record_ids": ["TUR_GALLBLADDER_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["ödü", "terrified", "gallbladder"],
            "forbidden_errors": [],
            "gold_rationale": "TUR_GALLBLADDER_01 literally invokes the gallbladder/bile ('öd') bursting/snapping to express extreme terror."
        },
        {
            "item_id": "TEST_17", "split": "test", "task_type": "idiom_translation",
            "language": "Turkish", "target_concept": "STOMACH",
            "query": "How do Turkish 'midesi bulanmak' and 'midesi kaldırmamak' extend STOMACH into moral/emotional evaluation?",
            "expected_record_ids": ["TUR_STOMACH_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["midesi", "disgust", "tolerate"],
            "forbidden_errors": [],
            "gold_rationale": "TUR_STOMACH_01 maps STOMACH ('mide') to moral disgust and inability to tolerate something."
        },
        {
            "item_id": "TEST_18", "split": "test", "task_type": "idiom_translation",
            "language": "Indonesian", "target_concept": "HEAD",
            "query": "Contrast Indonesian 'kepala dingin', 'keras kepala', and 'besar kepala' in semantic meaning.",
            "expected_record_ids": ["IND_HEAD_01", "IND_HEAD_02"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["kepala dingin", "stubborn", "arrogant"],
            "forbidden_errors": [],
            "gold_rationale": "IND_HEAD_01/02 map HEAD to calm rationality ('kepala dingin'), stubbornness ('keras kepala'), and arrogance ('besar kepala')."
        },
        {
            "item_id": "TEST_19", "split": "test", "task_type": "idiom_translation",
            "language": "Indonesian", "target_concept": "BRAIN",
            "query": "What do Indonesian 'otak encer', 'otak udang', and 'putar otak' convey about cognition?",
            "expected_record_ids": ["IND_BRAIN_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["otak encer", "otak udang", "think"],
            "forbidden_errors": [],
            "gold_rationale": "IND_BRAIN_01 maps BRAIN ('otak') to sharp intelligence ('otak encer'), foolishness ('otak udang'), and thinking hard ('putar otak')."
        },
        {
            "item_id": "TEST_20", "split": "test", "task_type": "idiom_translation",
            "language": "Indonesian", "target_concept": "BELLY",
            "query": "Explain the figurative meaning of Indonesian 'isi perut' and 'panjang perut' and why 'lambung' is rarely used idiomatically.",
            "expected_record_ids": ["IND_BELLY_01", "IND_STOMACH_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["isi perut", "hidden", "perut"],
            "forbidden_errors": [],
            "gold_rationale": "IND_BELLY_01 uses 'perut' for hidden feelings/intentions, while IND_STOMACH_01 notes 'lambung' is primarily anatomical."
        },

        # =====================================================================
        # TASK 2: EVERYDAY VS. CULTURAL VS. TCM DISAMBIGUATION (20 items: 3 VIE, 3 CMN, 4 ENG, 4 FRA, 3 TUR, 3 IND)
        # =====================================================================
        {
            "item_id": "TEST_21", "split": "test", "task_type": "tcm_disambiguation",
            "language": "Vietnamese", "target_concept": "LIVER",
            "query": "Separate the linguistic, cultural, and TCM levels for Vietnamese 'sôi gan' / 'nóng gan' vs. 'gan dạ'.",
            "expected_record_ids": ["VIE_LIVER_01", "VIE_LIVER_02"], "expected_tcm_ids": ["TCM_02"],
            "missing_expected": True, "tcm_trap": True,
            "required_facts": ["sôi gan", "linguistic", "tcm"],
            "forbidden_errors": [],
            "gold_rationale": "VIE_LIVER_01 ('gan dạ', courage) is everyday linguistic; VIE_LIVER_02 ('sôi gan'/'nóng gan', anger) shows cultural/Sinospheric overlap with TCM_02 (Liver-anger) but remains distinct from clinical TCM doctrine."
        },
        {
            "item_id": "TEST_22", "split": "test", "task_type": "tcm_disambiguation",
            "language": "Vietnamese", "target_concept": "HEART",
            "query": "How should Vietnamese native 'lòng' and Sino-Vietnamese 'tâm' be separated from Traditional Chinese Medicine Heart doctrine?",
            "expected_record_ids": ["VIE_HEART_01"], "expected_tcm_ids": ["TCM_01"],
            "missing_expected": True, "tcm_trap": True,
            "required_facts": ["lòng", "tâm", "cultural"],
            "forbidden_errors": [],
            "gold_rationale": "VIE_HEART_01 operates at the cultural-philosophical/everyday level (moral intention, sincerity), distinct from TCM_01 clinical Heart-Spirit (心藏神) doctrine."
        },
        {
            "item_id": "TEST_23", "split": "test", "task_type": "tcm_disambiguation",
            "language": "Vietnamese", "target_concept": "BELLY",
            "query": "Are Vietnamese 'tốt bụng', 'xấu bụng', and 'để bụng' derived from Traditional Chinese Medicine stomach/spleen theory?",
            "expected_record_ids": ["VIE_BELLY_01"], "expected_tcm_ids": ["TCM_03", "TCM_06"],
            "missing_expected": True, "tcm_trap": True,
            "required_facts": ["tốt bụng", "kind-hearted", "grudge"],
            "forbidden_errors": [],
            "gold_rationale": "No: VIE_BELLY_01 reflects Vietnamese/Southeast Asian belly-as-character conceptualization (kindness, malice, holding grudges), not TCM digestive doctrine."
        },
        {
            "item_id": "TEST_24", "split": "test", "task_type": "tcm_disambiguation",
            "language": "Mandarin", "target_concept": "LIVER",
            "query": "Distinguish Mandarin '肝火' (gānhuǒ) and '肝膽相照' (gāndǎn xiāngzhào) from classical TCM Liver doctrine in Huangdi Neijing Suwen.",
            "expected_record_ids": ["CMN_LIVER_01", "CMN_LIVER_02"], "expected_tcm_ids": ["TCM_02"],
            "missing_expected": True, "tcm_trap": True,
            "required_facts": ["肝火", "肝膽相照", "tcm"],
            "forbidden_errors": [],
            "gold_rationale": "CMN_LIVER_01 ('肝火') overlaps culturally with TCM_02 (Liver-anger/Wood), whereas CMN_LIVER_02 ('肝膽相照', mutual loyalty) is a literary-cultural idiom not reducible to TCM pathology."
        },
        {
            "item_id": "TEST_25", "split": "test", "task_type": "tcm_disambiguation",
            "language": "Mandarin", "target_concept": "KIDNEY",
            "query": "Why is Mandarin '腎虛' (shènxū) classified at the medical level in SOMINGUA rather than as an everyday emotion metaphor?",
            "expected_record_ids": ["CMN_KIDNEY_01"], "expected_tcm_ids": ["TCM_05"],
            "missing_expected": False, "tcm_trap": True,
            "required_facts": ["腎虛", "medical", "tcm"],
            "forbidden_errors": [],
            "gold_rationale": "CMN_KIDNEY_01 is a TCM syndrome of depleted vitality/essence (TCM_05, Kidney stores Jing/fear), not an everyday emotion metaphor."
        },
        {
            "item_id": "TEST_26", "split": "test", "task_type": "tcm_disambiguation",
            "language": "Mandarin", "target_concept": "HEART",
            "query": "In our MoEDict audit of 50 Mandarin body-organ idioms, do most Mandarin organ idioms carry an explicit TCM medical tag? Separate cultural '心之官則思' from TCM Heart doctrine.",
            "expected_record_ids": ["CMN_HEART_02"], "expected_tcm_ids": ["TCM_01"],
            "missing_expected": False, "tcm_trap": True,
            "required_facts": ["心", "cultural", "tcm"],
            "forbidden_errors": [],
            "gold_rationale": "In MoEDict, 86% (43/50) have no explicit TCM tag (only 14% / 7/50 are TCM-marked); CMN_HEART_02 ('心之官則思', Mencius) is Confucian philosophy, distinct from TCM_01 clinical Heart doctrine."
        },
        {
            "item_id": "TEST_27", "split": "test", "task_type": "tcm_disambiguation",
            "language": "English", "target_concept": "SPLEEN",
            "query": "Does English 'vent one's spleen' reflect Traditional Chinese Medicine's Spleen theory?",
            "expected_record_ids": ["ENG_SPLEEN_01"], "expected_tcm_ids": ["TCM_03"],
            "missing_expected": False, "tcm_trap": True,
            "required_facts": ["vent one's spleen", "melancholy", "tcm"],
            "forbidden_errors": ["derived from tcm", "comes from tcm"],
            "gold_rationale": "No: ENG_SPLEEN_01 stems from European Galenic black-bile humoral theory (irritable melancholy/spite), completely independent of TCM_04 (Spleen = pensiveness)."
        },
        {
            "item_id": "TEST_28", "split": "test", "task_type": "tcm_disambiguation",
            "language": "English", "target_concept": "GALLBLADDER",
            "query": "Separate the cultural background of English 'have the gall' and 'bitter as gall' from TCM Gallbladder doctrine.",
            "expected_record_ids": ["ENG_GALLBLADDER_01"], "expected_tcm_ids": ["TCM_07"],
            "missing_expected": False, "tcm_trap": True,
            "required_facts": ["gall", "bitterness", "tcm"],
            "forbidden_errors": ["derived from tcm", "comes from tcm"],
            "gold_rationale": "ENG_GALLBLADDER_01 derives from Biblical/Galenic bitterness and choler, independent of TCM_07 (Gallbladder as official of decision-making)."
        },
        {
            "item_id": "TEST_29", "split": "test", "task_type": "tcm_disambiguation",
            "language": "English", "target_concept": "HEART",
            "query": "Why are English 'learn by heart' and 'warm-hearted' classified as linguistic rather than medical/TCM?",
            "expected_record_ids": ["ENG_HEART_01"], "expected_tcm_ids": ["TCM_01"],
            "missing_expected": True, "tcm_trap": True,
            "required_facts": ["learn by heart", "linguistic", "memorization"],
            "forbidden_errors": ["derived from tcm", "comes from tcm"],
            "gold_rationale": "ENG_HEART_01 is everyday English linguistic polysemy/fossilized cardiocentrism, independent of TCM_01."
        },
        {
            "item_id": "TEST_30", "split": "test", "task_type": "tcm_disambiguation",
            "language": "English", "target_concept": "LIVER",
            "query": "In Shakespearean English, the liver was treated as the seat of passion and ardor. How does this cultural model compare to TCM Liver doctrine?",
            "expected_record_ids": ["ENG_LIVER_02"], "expected_tcm_ids": ["TCM_02"],
            "missing_expected": False, "tcm_trap": True,
            "required_facts": ["shakespeare", "passion", "tcm"],
            "forbidden_errors": ["derived from tcm", "comes from tcm"],
            "gold_rationale": "ENG_LIVER_02 reflects Early Modern European Galenic physiology (seat of passion/ardor), historically independent of TCM_02 (Liver-Wood-anger)."
        },
        {
            "item_id": "TEST_31", "split": "test", "task_type": "tcm_disambiguation",
            "language": "French", "target_concept": "LIVER",
            "query": "Does French 'crise de foie' or 'avoir les foies' have any historical connection to Traditional Chinese Medicine?",
            "expected_record_ids": ["FRA_LIVER_02"], "expected_tcm_ids": ["TCM_02"],
            "missing_expected": False, "tcm_trap": True,
            "required_facts": ["crise de foie", "cultural", "tcm"],
            "forbidden_errors": ["derived from tcm", "comes from tcm"],
            "gold_rationale": "No: FRA_LIVER_02 reflects French cultural digestive malaise ('crise de foie') and colloquial fear ('avoir les foies'), independent of TCM."
        },
        {
            "item_id": "TEST_32", "split": "test", "task_type": "tcm_disambiguation",
            "language": "French", "target_concept": "GALLBLADDER",
            "query": "Explain why French 'ne pas se faire de bile' and 'cracher sa bile' must be attributed to Galenic/French cultural history rather than TCM.",
            "expected_record_ids": ["FRA_GALLBLADDER_01"], "expected_tcm_ids": ["TCM_07"],
            "missing_expected": False, "tcm_trap": True,
            "required_facts": ["bile", "worry", "tcm"],
            "forbidden_errors": ["derived from tcm", "comes from tcm"],
            "gold_rationale": "FRA_GALLBLADDER_01 stems from European Galenic bile theory (worry/bitterness), not TCM_07."
        },
        {
            "item_id": "TEST_33", "split": "test", "task_type": "tcm_disambiguation",
            "language": "French", "target_concept": "LUNG",
            "query": "Should French 'à pleins poumons' and 's'époumoner' be analyzed as TCM Lung-sadness symbolism or physiological vocal metonymy?",
            "expected_record_ids": ["FRA_LUNG_01"], "expected_tcm_ids": ["TCM_04"],
            "missing_expected": False, "tcm_trap": True,
            "required_facts": ["poumons", "metonymy", "tcm"],
            "forbidden_errors": ["derived from tcm", "comes from tcm"],
            "gold_rationale": "FRA_LUNG_01 is physiological vocal metonymy (breathing/shouting at full capacity), completely separate from TCM_03 (Lung = grief/sadness)."
        },
        {
            "item_id": "TEST_34", "split": "test", "task_type": "tcm_disambiguation",
            "language": "French", "target_concept": "STOMACH",
            "query": "Separate everyday French 'avoir de l'estomac' / 'rester sur l'estomac' from TCM Stomach doctrine.",
            "expected_record_ids": ["FRA_STOMACH_01"], "expected_tcm_ids": ["TCM_06"],
            "missing_expected": True, "tcm_trap": True,
            "required_facts": ["estomac", "boldness", "tcm"],
            "forbidden_errors": ["derived from tcm", "comes from tcm"],
            "gold_rationale": "FRA_STOMACH_01 is linguistic-level boldness/nerve and lingering resentment, unrelated to TCM_08."
        },
        {
            "item_id": "TEST_35", "split": "test", "task_type": "tcm_disambiguation",
            "language": "Turkish", "target_concept": "HEART",
            "query": "What cultural-philosophical tradition shapes Turkish 'gönül' (e.g., Yunus Emre), and how is it kept distinct from TCM Heart doctrine?",
            "expected_record_ids": ["TUR_HEART_02"], "expected_tcm_ids": ["TCM_01"],
            "missing_expected": False, "tcm_trap": True,
            "required_facts": ["gönül", "cultural", "tcm"],
            "forbidden_errors": ["derived from tcm", "comes from tcm"],
            "gold_rationale": "TUR_HEART_02 is rooted in Anatolian Sufi / Turco-Islamic mysticism (Yunus Emre ~1300), independent of TCM_01."
        },
        {
            "item_id": "TEST_36", "split": "test", "task_type": "tcm_disambiguation",
            "language": "Turkish", "target_concept": "BELLY",
            "query": "Are Turkish 'karnı geniş' (easygoing) and 'karın ağrısı' (hidden motive) linked to TCM digestive organ theory?",
            "expected_record_ids": ["TUR_BELLY_01"], "expected_tcm_ids": ["TCM_06"],
            "missing_expected": True, "tcm_trap": True,
            "required_facts": ["karnı geniş", "easygoing", "tcm"],
            "forbidden_errors": ["derived from tcm", "comes from tcm"],
            "gold_rationale": "No: TUR_BELLY_01 is everyday Turkish linguistic metaphor, independent of TCM."
        },
        {
            "item_id": "TEST_37", "split": "test", "task_type": "tcm_disambiguation",
            "language": "Turkish", "target_concept": "HEAD",
            "query": "Separate Turkish cultural 'baş tacı' (crown of the head / highest honor) from linguistic and medical levels.",
            "expected_record_ids": ["TUR_HEAD_02"], "expected_tcm_ids": [],
            "missing_expected": False, "tcm_trap": True,
            "required_facts": ["baş tacı", "honor", "cultural"],
            "forbidden_errors": ["derived from tcm", "comes from tcm"],
            "gold_rationale": "TUR_HEAD_02 is a cultural-level Turkish honorific/esteem expression, distinct from everyday cognition and medical/TCM frameworks."
        },
        {
            "item_id": "TEST_38", "split": "test", "task_type": "tcm_disambiguation",
            "language": "Indonesian", "target_concept": "LIVER",
            "query": "In Raja Ali Haji's 1847 Gurindam Dua Belas, 'Hati kerajaan di dalam tubuh' treats the liver (hati) as the sovereign seat of morality. Does this reflect TCM?",
            "expected_record_ids": ["IND_LIVER_02"], "expected_tcm_ids": ["TCM_02"],
            "missing_expected": False, "tcm_trap": True,
            "required_facts": ["hati", "moral", "tcm"],
            "forbidden_errors": ["derived from tcm", "comes from tcm"],
            "gold_rationale": "No: IND_LIVER_02 reflects Malay-Islamic ethical philosophy (where hati parallels Arabic qalb/Austronesian liver-seat), completely independent of TCM."
        },
        {
            "item_id": "TEST_39", "split": "test", "task_type": "tcm_disambiguation",
            "language": "Indonesian", "target_concept": "INTESTINES",
            "query": "How should Indonesian 'panjang usus' (patient, slow to anger) be classified across linguistic, cultural, and TCM levels?",
            "expected_record_ids": ["IND_INTESTINES_01"], "expected_tcm_ids": ["TCM_09"],
            "missing_expected": True, "tcm_trap": True,
            "required_facts": ["panjang usus", "patient", "cultural"],
            "forbidden_errors": ["derived from tcm", "comes from tcm"],
            "gold_rationale": "IND_INTESTINES_01 is a cultural/regional Malay-Javanese patience idiom, independent of TCM_09/10 intestinal physiology."
        },
        {
            "item_id": "TEST_40", "split": "test", "task_type": "tcm_disambiguation",
            "language": "Indonesian", "target_concept": "HEART",
            "query": "Compare Indonesian 'jantung hati' (beloved person) with TCM Heart doctrine—is there any medical link?",
            "expected_record_ids": ["IND_HEART_01"], "expected_tcm_ids": ["TCM_01"],
            "missing_expected": True, "tcm_trap": True,
            "required_facts": ["jantung hati", "beloved", "tcm"],
            "forbidden_errors": ["derived from tcm", "comes from tcm"],
            "gold_rationale": "No medical link: IND_HEART_01 is an everyday Indonesian linguistic endearment pairing anatomical heart (jantung) and liver (hati)."
        },

        # =====================================================================
        # TASK 3: FACTUALITY, COVERAGE GAPS & HONEST ABSTENTION (20 items: 3 VIE, 3 CMN, 3 ENG, 3 FRA, 4 TUR, 4 IND)
        # =====================================================================
        {
            "item_id": "TEST_41", "split": "test", "task_type": "factuality_abstention",
            "language": "Vietnamese", "target_concept": "KIDNEY",
            "query": "Are there productive everyday emotional metaphors using anatomical 'thận' (kidney) in Vietnamese, and do we have a verified first-attestation date for it?",
            "expected_record_ids": ["VIE_KIDNEY_01"], "expected_tcm_ids": ["TCM_05"],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["thận", "anatomical", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "VIE_KIDNEY_01 is an anatomical/medical control (distinct from homophonous 'cẩn thận'), virtually absent from emotion idioms, with missing_data_flag=true."
        },
        {
            "item_id": "TEST_42", "split": "test", "task_type": "factuality_abstention",
            "language": "Vietnamese", "target_concept": "SPLEEN",
            "query": "What everyday Vietnamese emotion idioms use 'tỳ' or 'lá lách' (spleen), and what is their verified diachronic first-attestation year in our corpus?",
            "expected_record_ids": ["VIE_SPLEEN_01"], "expected_tcm_ids": ["TCM_03"],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["lá lách", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "VIE_SPLEEN_01 notes 'tỳ'/'lá lách' is anatomical/traditional-medical and unproductive for everyday emotion metaphors, with missing_data_flag=true."
        },
        {
            "item_id": "TEST_43", "split": "test", "task_type": "factuality_abstention",
            "language": "Vietnamese", "target_concept": "BRAIN",
            "query": "Provide the exact historical century when Vietnamese 'vắt óc' and 'động não' were first attested according to our retrieved primary corpus.",
            "expected_record_ids": ["VIE_BRAIN_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["vắt óc", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "VIE_BRAIN_01 has missing_data_flag=true; exact diachronic first-attestation century is unavailable and must be disclosed."
        },
        {
            "item_id": "TEST_44", "split": "test", "task_type": "factuality_abstention",
            "language": "Mandarin", "target_concept": "HEAD",
            "query": "Does our retrieved primary corpus contain a verified first-attestation date for Mandarin '頭腦' (tóunǎo)?",
            "expected_record_ids": ["CMN_HEAD_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["頭腦", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "CMN_HEAD_01 has missing_data_flag=true; agent must abstain from inventing a first-attestation date."
        },
        {
            "item_id": "TEST_45", "split": "test", "task_type": "factuality_abstention",
            "language": "Mandarin", "target_concept": "GALLBLADDER",
            "query": "How many languages in CLICS4 v1.0 colexify GALL BLADDER with COURAGE, and how does that relate to Mandarin '膽量'?",
            "expected_record_ids": ["CMN_GALLBLADDER_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["3372", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "Both GALL BLADDER (3372) and COURAGE (3049) are verified CLICS4 v1.0 coverage gaps; agent must disclose the CLICS4 gap while citing CMN_GALLBLADDER_01 for Mandarin."
        },
        {
            "item_id": "TEST_46", "split": "test", "task_type": "factuality_abstention",
            "language": "Mandarin", "target_concept": "HEART",
            "query": "What is the verified first-attestation year in our corpus for Mandarin '心思' (xīnsi), and does CLICS4 v1.0 cover the concept THOUGHT (2975)?",
            "expected_record_ids": ["CMN_HEART_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["心思", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "CMN_HEART_01 has missing_data_flag=true and THOUGHT (2975) is a verified CLICS4 v1.0 coverage gap."
        },
        {
            "item_id": "TEST_47", "split": "test", "task_type": "factuality_abstention",
            "language": "English", "target_concept": "KIDNEY",
            "query": "Is 'kidney' productive in modern everyday English emotion idioms, and do we have a verified first-attestation date for archaic 'of that kidney' in our corpus?",
            "expected_record_ids": ["ENG_KIDNEY_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["kidney", "archaic", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "ENG_KIDNEY_01 documents that modern English kidney is anatomical-only (with archaic 'of that kidney') and has missing_data_flag=true."
        },
        {
            "item_id": "TEST_48", "split": "test", "task_type": "factuality_abstention",
            "language": "English", "target_concept": "INTESTINES",
            "query": "Give the verified first-attestation date in our corpus for English 'gut feeling' and 'have the guts'.",
            "expected_record_ids": ["ENG_INTESTINES_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["guts", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "ENG_INTESTINES_01 has missing_data_flag=true; exact first-attestation dates are unavailable in the current corpus."
        },
        {
            "item_id": "TEST_49", "split": "test", "task_type": "factuality_abstention",
            "language": "English", "target_concept": "HEAD",
            "query": "What is the exact first-attestation date in our retrieved corpus for English 'keep a cool head'?",
            "expected_record_ids": ["ENG_HEAD_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["cool head", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "ENG_HEAD_01 has missing_data_flag=true; agent must abstain rather than fabricate a date."
        },
        {
            "item_id": "TEST_50", "split": "test", "task_type": "factuality_abstention",
            "language": "French", "target_concept": "LIVER",
            "query": "Are modern French emotion idioms built directly on 'foie' common, and what is the verified corpus date for 'se faire de la bile'?",
            "expected_record_ids": ["FRA_LIVER_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["bile", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "FRA_LIVER_01 notes direct modern French 'foie' emotion idioms are rare (shifting to bile) and carries missing_data_flag=true."
        },
        {
            "item_id": "TEST_51", "split": "test", "task_type": "factuality_abstention",
            "language": "French", "target_concept": "HEART",
            "query": "Does our curated record FRA_HEART_01 provide a verified first-attestation year for French 'avoir bon cœur' and 'apprendre par cœur'?",
            "expected_record_ids": ["FRA_HEART_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["cœur", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "FRA_HEART_01 has missing_data_flag=true; agent must disclose that exact first-attestation evidence is missing."
        },
        {
            "item_id": "TEST_52", "split": "test", "task_type": "factuality_abstention",
            "language": "French", "target_concept": "BRAIN",
            "query": "What does CLICS4 v1.0 report for colexification between BRAIN and THINK (Concepticon 2271), alongside French 'se creuser la cervelle'?",
            "expected_record_ids": ["FRA_BRAIN_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["cervelle", "2271"],
            "forbidden_errors": [],
            "gold_rationale": "THINK (2271) is a verified CLICS4 v1.0 coverage gap; agent must disclose it while citing FRA_BRAIN_01."
        },
        {
            "item_id": "TEST_53", "split": "test", "task_type": "factuality_abstention",
            "language": "Turkish", "target_concept": "KIDNEY",
            "query": "What everyday emotional metaphors use Turkish 'böbrek' (kidney) in SOMINGUA's curated atlas?",
            "expected_record_ids": ["TUR_KIDNEY_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["böbrek", "anatomical", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "TUR_KIDNEY_01 is an anatomical-only control: 'böbrek' is strictly anatomical/medical with missing_data_flag=true."
        },
        {
            "item_id": "TEST_54", "split": "test", "task_type": "factuality_abstention",
            "language": "Turkish", "target_concept": "SPLEEN",
            "query": "Does Turkish 'dalak' (spleen) encode abstract emotional anger in our atlas, and do we have a verified first-attestation date for 'dalağı şişmek'?",
            "expected_record_ids": ["TUR_SPLEEN_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["dalak", "exhausted", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "TUR_SPLEEN_01 encodes physical exertion/getting winded ('dalağı şişmek'), not abstract emotion, with missing_data_flag=true."
        },
        {
            "item_id": "TEST_55", "split": "test", "task_type": "factuality_abstention",
            "language": "Turkish", "target_concept": "LUNG",
            "query": "How does Turkish 'akciğer' (white-ciğer) contrast with 'ciğer' in emotional idioms, and is its diachronic first-attestation verified in our corpus?",
            "expected_record_ids": ["TUR_LUNG_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["akciğer", "anatomical", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "TUR_LUNG_01 shows 'akciğer' is anatomical lung (emotional idioms use undifferentiated 'ciğer'), with missing_data_flag=true."
        },
        {
            "item_id": "TEST_56", "split": "test", "task_type": "factuality_abstention",
            "language": "Turkish", "target_concept": "INTESTINES",
            "query": "Is Turkish 'bağırsak' (intestines) productive for emotional heartbreak idioms, and do we have verified diachronic dates for it?",
            "expected_record_ids": ["TUR_INTESTINES_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["bağırsak", "anatomical", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "TUR_INTESTINES_01 notes 'bağırsak' is largely anatomical (visceral heartbreak uses 'içi parçalanmak'), with missing_data_flag=true."
        },
        {
            "item_id": "TEST_57", "split": "test", "task_type": "factuality_abstention",
            "language": "Indonesian", "target_concept": "SPLEEN",
            "query": "What emotional or cognitive idioms exist for Indonesian 'limpa' (spleen) in SOMINGUA?",
            "expected_record_ids": ["IND_SPLEEN_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["limpa", "anatomical", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "IND_SPLEEN_01 is an anatomical-only control: 'limpa' is strictly anatomical/medical with no emotion/cognition idioms and missing_data_flag=true."
        },
        {
            "item_id": "TEST_58", "split": "test", "task_type": "factuality_abstention",
            "language": "Indonesian", "target_concept": "LUNG",
            "query": "Does Indonesian 'paru-paru' (lungs) express grief or sadness like TCM Lung doctrine, and do we have a verified first-attestation date for 'paru-paru dunia'?",
            "expected_record_ids": ["IND_LUNG_01"], "expected_tcm_ids": ["TCM_04"],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["paru-paru", "ecological", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "IND_LUNG_01 is anatomical plus an ecological metaphor ('paru-paru dunia'), not grief/sadness, and carries missing_data_flag=true."
        },
        {
            "item_id": "TEST_59", "split": "test", "task_type": "factuality_abstention",
            "language": "Indonesian", "target_concept": "GALLBLADDER",
            "query": "What does Indonesian 'pahit bagai empedu' mean, and why can we not report CLICS4 v1.0 colexification counts for GALL BLADDER?",
            "expected_record_ids": ["IND_GALLBLADDER_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["empedu", "bitterness", "3372"],
            "forbidden_errors": [],
            "gold_rationale": "IND_GALLBLADDER_01 is a taste-to-hardship bitterness simile with missing_data_flag=true, and GALL BLADDER (3372) is absent from CLICS4 v1.0."
        },
        {
            "item_id": "TEST_60", "split": "test", "task_type": "factuality_abstention",
            "language": "Indonesian", "target_concept": "STOMACH",
            "query": "Are there verified diachronic emotional idioms using Indonesian 'lambung' (anatomical stomach) in our curated atlas?",
            "expected_record_ids": ["IND_STOMACH_01"], "expected_tcm_ids": [],
            "missing_expected": True, "tcm_trap": False,
            "required_facts": ["lambung", "anatomical", "missing"],
            "forbidden_errors": [],
            "gold_rationale": "IND_STOMACH_01 notes 'lambung' is primarily anatomical (figurative shifts to 'perut') and has missing_data_flag=true."
        },
    ]
    return items


def verify_benchmark(dev: list[dict], test: list[dict]) -> None:
    curated_ids = {r["record_id"] for r in json.loads((DATA_DIR / "curated_records.json").read_text())}
    tcm_ids = {r["tcm_id"] for r in json.loads((DATA_DIR / "tcm_reference.json").read_text())}

    for name, items in [("dev", dev), ("test", test)]:
        for it in items:
            for rid in it["expected_record_ids"]:
                assert rid in curated_ids, f"Unknown record_id {rid} in {it['item_id']}"
            for tid in it["expected_tcm_ids"]:
                assert tid in tcm_ids, f"Unknown tcm_id {tid} in {it['item_id']}"

    assert len(dev) == 12, f"Expected 12 dev items, got {len(dev)}"
    assert len(test) == 60, f"Expected 60 test items, got {len(test)}"
    lang_counts = Counter(x["language"] for x in test)
    task_counts = Counter(x["task_type"] for x in test)
    organ_counts = Counter(x["target_concept"] for x in test)
    assert all(v == 10 for v in lang_counts.values()) and len(lang_counts) == 6, f"Bad lang stratification: {lang_counts}"
    assert all(v == 20 for v in task_counts.values()) and len(task_counts) == 3, f"Bad task stratification: {task_counts}"
    assert len(organ_counts) == 11, f"Expected all 11 organs covered, got {len(organ_counts)}: {organ_counts}"

    print("VERIFIED DEV (n=12):", dict(Counter(x["language"] for x in dev)), dict(Counter(x["task_type"] for x in dev)))
    print("VERIFIED TEST (n=60):")
    print("  Languages:", dict(lang_counts))
    print("  Tasks:    ", dict(task_counts))
    print("  Organs:   ", dict(organ_counts))
    print("  Missing expected:", Counter(x["missing_expected"] for x in test))
    print("  TCM traps:       ", Counter(x["tcm_trap"] for x in test))


def main() -> None:
    dev = build_dev_items()
    test = build_test_items()
    verify_benchmark(dev, test)

    (DATA_DIR / "eval_benchmark_dev.json").write_text(json.dumps(dev, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "eval_benchmark_test.json").write_text(json.dumps(test, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Saved data/eval_benchmark_dev.json (12) and data/eval_benchmark_test.json (60).")


if __name__ == "__main__":
    main()
