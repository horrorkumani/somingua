#!/usr/bin/env python3
"""
SOMINGUA (索明語): Mapping Body, Mind, and Meaning Across Languages
Fully Interactive 5-Tab Streamlit Web Application (Streamlit Community Cloud ready)
- Hoa (#8B2635) & Moc (#2D5A3D) TCM Xuan-Parchment Aesthetic
- 3-Scale Comparative Typology Studio + Live Interactive CLICS4 World Map
- Per-Language 3-Level Background with All 5 Humanities Lenses (Archaeological,
  Anthropological, Historical, Geographical, Philosophical)
- Clickable SVG Anatomical Body Map + Visual Concept Treemaps + Diachronic Timeline
- Clean Concentric Radial Knowledge Graph (Hide/Fade + Slidable Sidebar with ALL expressions)
- Dedicated Literature & Canonical Authors Graph (verbatim quotes in original languages)
- Side-by-Side Standalone vs. Full SOMINGUA Live Trap Comparator + Spot-the-TCM-Myth Quiz
"""

from __future__ import annotations

import base64
import html
import io
import json
import re
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

from src.agent import run_agent
from src.kg_views import (
    AUTHOR_PLUM,
    GOLD,
    HOA,
    HOA_WARM,
    INK,
    LANGUAGE_FAMILY_MAP,
    LANGUAGE_HUMANITIES_LEVEL2,
    MOC,
    MOC_LIGHT,
    PARCHMENT,
    PARCHMENT_CARD,
    SLATE,
    build_body_map_html,
    build_interactive_kg_html,
    build_literature_kg_html,
)

from src.extra_graphs import (
    build_wuxing_cycle_html,
    THEMES,
    derive_accessible_palette,
    build_intra_family_graph_html,
    build_intra_nation_graph_html,
    build_node_edge_kg_html,
)
from src.zh_orthography import ACADEMIC_REFERENCES, ANATOMY_IPA_LEXICON, ORIGINAL_SCRIPTS_ALL_LANGUAGES, ZH_FOUR_SCRIPT, trace_primary_source

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
EVAL_DIR = ROOT / "eval_outputs"
FIG_DIR = ROOT / "figures"

LANGUAGE_LEVEL1_BG = {
    "Vietnamese": "Austroasiatic (Vietic) language. Everyday embodied speech centers on native visceral anchors such as lòng (inner heart/feelings), bụng (belly = moral character), ruột (intestines = deep kinship grief), and gan (liver = courage), while anatomical tim is absent from classical emotion idioms.",
    "Mandarin": "Sino-Tibetan (Sinitic) language. Everyday lexical semantics centers on xīn (心, heart-mind), gān (肝, liver), dǎn (膽, gallbladder = courage), and colloquial píqi (脾氣, temper). In Taiwan's MoEDict audit of 50 organ idioms, 86% carry no clinical TCM label.",
    "English": "Indo-European (West Germanic) language. Everyday usage splits cognition and feeling along a head (thought/control) vs. heart (emotion/affection) axis, supplemented by gut (instinct/courage), stomach (tolerance), and historical spleen/bile idioms.",
    "French": "Indo-European (Romance) language. Everyday idioms pair cœur (heart = emotion, sincerity, courage) and tête (head = reason) with visceral ventre/tripes (belly/guts = deep instinct) and historical humoral traces such as se faire de la bile (worry).",
    "Turkish": "Turkic (Oghuz) language. Everyday emotional vocabulary distinguishes abstract spiritual heart gönül (affection, longing) and kalp from intense visceral anchors ciğer (liver/lungs = dearest loved one or deep pain) and yürek (bravery).",
    "Indonesian": "Austronesian (Malayo-Polynesian) language. Everyday emotional and moral semantics is strongly hepatocentric: hati (liver) serves as the primary seat of grief (sakit hati), conscience (hati nurani), sincerity (tulus hati), and mood.",
}

TCM_MYTH_QUIZ = [
    {
        "id": "q1",
        "expression": "Mandarin: fā píqi (發脾氣, 'to lose one's temper')",
        "prompt": "Does this everyday idiom come from Traditional Chinese Medicine (TCM) assigning anger to the Spleen?",
        "correct": "No! Level 1 Everyday Usage (Non-TCM)",
        "options": [
            "Yes! Level 3 Clinical TCM (Spleen governs anger)",
            "No! Level 1 Everyday Usage (Non-TCM)",
            "Level 2 Galenic Humorism",
        ],
        "explanation": "In classical Huangdi Neijing Suwen (Level 3), the Spleen (脾) governs pensive thought (思), while the Liver (肝) governs anger (怒). Taiwan's MoEDict marks 86% of audited Mandarin organ idioms, including fā píqi, with zero TCM clinical tag.",
    },
    {
        "id": "q2",
        "expression": "Indonesian: sakit hati ('sick liver' = hurt feelings / resentment)",
        "prompt": "Why does Indonesian locate emotional pain and conscience (hati nurani) in the liver?",
        "correct": "Level 1 & 2 Pan-Austronesian Hepatocentrism",
        "options": [
            "Level 3 TCM Five-Phase Diffusion",
            "Level 1 & 2 Pan-Austronesian Hepatocentrism",
            "Level 2 European Galenic Medicine",
        ],
        "explanation": "Indonesian hati reflects deep Pan-Austronesian hepatocentrism documented across ABVD and Raja Ali Haji's Gurindam Dua Belas (1847), completely independent of Chinese Zang-Fu medical theory.",
    },
    {
        "id": "q3",
        "expression": "Vietnamese: đau đớn lòng vs. tim (Nguyễn Du's Truyện Kiều, 2,605 lines)",
        "prompt": "How many times does anatomical tim ('heart') appear as an emotion anchor in Truyện Kiều?",
        "correct": "0 times (native lòng dominates with 122 lines)",
        "options": [
            "Over 100 times (primary emotion organ)",
            "0 times (native lòng dominates with 122 lines)",
            "Equal split with Sino-Vietnamese tâm",
        ],
        "explanation": "Complete-text parsing of all 2,605 verse lines of Truyện Kiều shows native lòng (122), đầu (32), tâm (16), ruột (12), and gan (10), with 0 attestations of anatomical tim or mật.",
    },
    {
        "id": "q4",
        "expression": "English: 'vent one's spleen' / Shakespeare's 'lily-livered'",
        "prompt": "Which historical tradition explains English spleen-anger and liver-bravery idioms?",
        "correct": "Level 2 European Galenic Humoral Tradition",
        "options": [
            "Level 3 Traditional Chinese Medicine",
            "Level 2 European Galenic Humoral Tradition",
            "Purely modern biomedical neurology",
        ],
        "explanation": "Early Modern English idioms derive from Greek-Galenic four-humor theory (black bile in the spleen, blood in the liver), preserved in Shakespeare's Macbeth and King Lear.",
    },
]

STANDALONE_FIGURES = [
    ("fig01_macroarea_colexification_heatmap.png", "Typology", "Fig 1: Macroarea Colexification Prevalence (CLICS4 v1.0, N=3,447)", "Chi-square = 244.03, df = 35, p = 3.68e-33."),
    ("fig02_global_organ_map.png", "Typology", "Fig 2: Global Geographic Distribution of Visceral Colexifications", "Geolocated prevalence of STOMACH/BELLY, INTESTINES/BELLY, and HEART/SOUL."),
    ("fig03_austronesian_odds_ratios.png", "Typology", "Fig 3: Austronesian vs. Non-Austronesian Visceral Realignment", "INTESTINES/BELLY OR = 3.502; STOMACH/BELLY OR = 0.078."),
    ("fig04_india_intranational_diversity.png", "Typology", "Fig 4: Intra-National Diversity in India (175 Varieties, 6 Families)", "Six distinct families inside India."),
    ("fig05_vietnam_intranational_diversity.png", "Typology", "Fig 5: Intra-National Diversity in Vietnam (42 Varieties, 5 Families)", "Five distinct families inside Vietnam."),
    ("fig06_abvd_formosan_vs_indonesian_cognates.png", "Typology", "Fig 6: ABVD Cognate Diversity: Formosan Homeland vs. Indonesian/Malay", "80 Formosan varieties preserve 10-15 cognate sets/organ vs. 1-3 in Indonesian/Malay."),
    ("fig07_literary_corpus_organ_heatmap.png", "Cultural & Corpus", "Fig 7: Six-Language Classic Literary Corpus Organ Distribution (n=662)", "Verbatim literary attestations across six traditions."),
    ("fig08_truyen_kieu_organ_frequency.png", "Cultural & Corpus", "Fig 8: Truyện Kiều Complete-Text Organ Audit (2,605 Verse Lines)", "Native lòng (122) vs. tâm (16), gan (10), ruột (12), tim (0)."),
    ("fig09_rq3_tcm_vs_literary_alignment.png", "TCM & Level 3", "Fig 9: RQ3 Quantitative Divergence: TCM Suwen vs. Literary Usage", "Mandarin JSD = 0.2972 vs. Vietnamese JSD = 0.5060."),
    ("fig10_knowledge_graph_network.png", "Knowledge Graph", "Fig 10: SOMINGUA Typed Multi-Layer Knowledge Graph (97 Nodes, 179 Edges)", "9 Louvain communities, modularity Q = 0.6645."),
    ("fig11_kg_betweenness_centrality.png", "Knowledge Graph", "Fig 11: Knowledge Graph Betweenness Centrality Across Anchors", "HEART (0.3126), HEAD (0.2166), BELLY (0.1615), SOUL (0.1594), LIVER (0.1479)."),
    ("fig12_concepticon_coverage_audit.png", "Typology", "Fig 12: Concepticon Cross-Resource Coverage Audit (836 Concepts)", "Verified CLICS4 gaps: GALL BLADDER, COURAGE, THINK, THOUGHT."),
    ("fig13_diachronic_attestation_timeline.png", "Cultural & Corpus", "Fig 13: Diachronic First-Attestation Timeline Across Six Languages", "41 primary-verified milestones."),
    ("fig14_moedict_tcm_vs_classical_audit.png", "TCM & Level 3", "Fig 14: Taiwan MoEDict Mandarin Idiom Audit (50 Organ Idioms)", "86% non-TCM; 48% cite classical literature."),
    ("fig18_tcm_wuxing_organ_emotion_cycle.png", "TCM & Level 3", "Fig 18: Classical TCM Five Phases (Wǔ Xíng) Organ-Emotion Cycles vs. Everyday Idioms", "Generating (相生) and Controlling (相克) cycles paired with Level 1 RQ3 divergences."),
    ("fig15_benchmark_stratification_matrix.png", "Evaluation", "Fig 15: Frozen 72-Item Extrinsic Benchmark Stratification Matrix", "12 dev + 60 held-out test items."),
    ("fig16_offline_pipeline_verification.png", "Evaluation", "Fig 16: Offline Deterministic Pipeline Verification (n=60 Held-Out Test)", "98.3% composite pass, 100% 3-level separation."),
    ("fig17_cultural_organ_seat_matrix.png", "Cultural & Corpus", "Fig 17: Six-Tradition Level 2 Cultural & Philosophical Organ-Seat Matrix", "Primary-text cultural anchors across six traditions."),
]


@st.cache_data
def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


@st.cache_data
def load_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


@st.cache_data(show_spinner=False)
def synthesize_native_audio(text: str, lang_code: str) -> bytes | None:
    """Generate genuine native-accent dictionary audio via gTTS (zero API keys, zero credits)."""
    try:
        from gtts import gTTS
        buf = io.BytesIO()
        gTTS(text=text, lang=lang_code, slow=False).write_to_fp(buf)
        return buf.getvalue()
    except Exception:
        return None


def format_organ_seats(seats: Any) -> str:
    if isinstance(seats, dict):
        out = []
        for k, v in seats.items():
            if k == "anatomical_only_controls":
                continue
            lbl = k.replace("_", " ").title()
            val = ", ".join(v) if isinstance(v, list) else str(v)
            out.append(f"{lbl}: {val}")
        return " · ".join(out)
    return ", ".join(str(x) for x in seats) if isinstance(seats, list) else str(seats or "")


def format_canonical_texts(items: list[Any]) -> str:
    parts = []
    for it in items or []:
        if isinstance(it, dict):
            lbl = it.get("work") or it.get("title") or it.get("text") or str(it)
            per = it.get("period") or it.get("date") or ""
            parts.append(f"{lbl} ({per})" if per else str(lbl))
        else:
            parts.append(str(it))
    return "; ".join(parts)


def parse_approx_year(period_str: str) -> int:
    s = str(period_str)
    if "4th" in s or "BCE" in s:
        return -320
    if "Han" in s:
        return -100
    m = re.search(r"(\d{4})", s)
    if m:
        return int(m.group(1))
    if "13th" in s or "1300" in s:
        return 1300
    if "16th" in s:
        return 1550
    if "17th" in s:
        return 1650
    if "18th" in s:
        return 1750
    if "19th" in s:
        return 1820
    return 1700


def inject_custom_css() -> None:
    st.markdown(
        f"""
        <style>
          .stApp {{ background-color: {PARCHMENT}; color: {INK}; }}
          .hero-banner {{
            background: linear-gradient(135deg, #1B211C 0%, {MOC} 58%, {HOA} 100%);
            color: #FAF7F2; padding: 1.6rem 2rem; border-radius: 14px; margin-bottom: 1.15rem;
            box-shadow: 0 8px 24px rgba(27, 33, 28, 0.14);
          }}
          .hero-kicker {{ font-size: 0.78rem; letter-spacing: 0.12em; text-transform: uppercase; color: #E8D5B7; margin-bottom: 0.35rem; font-weight: 600; }}
          .hero-title {{ font-family: Georgia, "Times New Roman", serif; font-size: 2.0rem; font-weight: 700; margin: 0 0 0.35rem 0; color: #FFFFFF; }}
          .hero-sub {{ font-size: 1.0rem; color: #EFE9DF; margin: 0; line-height: 1.45; }}
          .etym-card {{
            background: {PARCHMENT_CARD}; border: 1px solid #DFD7C8; border-top: 4px solid {MOC};
            border-radius: 12px; padding: 1rem 1.15rem; height: 100%; transition: transform 0.18s ease, box-shadow 0.18s ease;
          }}
          .etym-card:hover {{ transform: translateY(-3px); box-shadow: 0 6px 18px rgba(45, 90, 61, 0.12); }}
          .etym-card.hoa {{ border-top-color: {HOA}; }}
          .etym-badge {{ display: inline-block; background: rgba(45, 90, 61, 0.12); color: {MOC}; font-size: 0.75rem; font-weight: 700; padding: 0.18rem 0.55rem; border-radius: 999px; margin-bottom: 0.45rem; }}
          .etym-badge.hoa {{ background: rgba(139, 38, 53, 0.12); color: {HOA}; }}
          .etym-badge.gold {{ background: rgba(196, 139, 40, 0.15); color: #875D14; }}
          .level-card {{ background: {PARCHMENT_CARD}; border-left: 5px solid {MOC}; border-radius: 10px; padding: 1rem 1.2rem; margin: 0.45rem 0 0.85rem 0; box-shadow: 0 2px 10px rgba(0,0,0,0.04); }}
          .level-card.hoa {{ border-left-color: {HOA}; }}
          .level-card.gold {{ border-left-color: {GOLD}; }}
          .hum-card {{ background: #FFFFFF; border: 1px solid #E5DDD0; border-top: 3px solid {GOLD}; border-radius: 9px; padding: 0.75rem 0.9rem; height: 100%; font-size: 0.88rem; line-height: 1.45; }}
          div[data-testid="stMetric"] {{ background: {PARCHMENT_CARD}; border: 1px solid #DFD7C8; border-radius: 10px; padding: 0.75rem 0.9rem; }}
          div[data-testid="stMetricLabel"] {{ color: {HOA}; font-weight: 600; }}
          div[data-testid="stMetricValue"] {{ color: {MOC}; font-family: Georgia, "Times New Roman", serif; }}
          .stTabs [data-baseweb="tab-list"] {{ gap: 6px; }}
          .stTabs [data-baseweb="tab"] {{ background-color: #EDE6D9; border-radius: 8px 8px 0 0; padding: 8px 15px; font-weight: 600; color: {INK}; }}
          .stTabs [aria-selected="true"] {{ background-color: {MOC} !important; color: #FFFFFF !important; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner=False)
def load_bg_mural_b64() -> str:
    """Load the full-bleed TCM botanical & Five-Element background mural as base64."""
    p = FIG_DIR / "somingua_bg_mural.jpg"
    if not p.exists():
        return ""
    return base64.b64encode(p.read_bytes()).decode("ascii")


def main() -> None:
    st.set_page_config(page_title="SOMINGUA (索明語): Embodied Semantics Atlas & Agent", page_icon="🌿", layout="wide")
    inject_custom_css()

    curated_df = load_csv(DATA_DIR / "curated_records.csv")
    curated_records = curated_df.to_dict(orient="records") if not curated_df.empty else []
    classic_df = load_csv(DATA_DIR / "classic_corpus_attestations.csv")
    classic_records = classic_df.to_dict(orient="records") if not classic_df.empty else []
    hist_df = load_csv(DATA_DIR / "historical_attestations.csv")
    clics_forms_df = load_csv(DATA_DIR / "clics4_anatomical_forms.csv")
    cultural_list = load_json(DATA_DIR / "cultural_traditions_reference.json") or []
    tcm_list = load_json(DATA_DIR / "tcm_reference.json") or []
    kieu_data = load_json(DATA_DIR / "truyen_kieu_organ_counts.json") or {}
    concepticon_sum = load_json(DATA_DIR / "concepticon_summary.json") or {}
    deep_summary = load_json(EVAL_DIR / "deep_analysis_summary.json") or {}
    diachronic_summary = load_json(EVAL_DIR / "diachronic_moedict_summary.json") or {}
    kg_data = load_json(EVAL_DIR / "somingua_kg.json") or {}
    offline_summary = load_json(EVAL_DIR / "ablation_summary_offline_test.json") or {}


    with st.sidebar:
        st.markdown("### Gemstone & Five-Element Themes (五行)")
        theme_map = {
            "Minh Huong Signature (紫晶琥珀 · Amethyst & Carnelian)": "signature",
            "Mộc (木 · Emerald & Jade)": "moc",
            "Hỏa (火 · Ruby & Carnelian)": "hoa",
            "Thổ (土 · Citrine & Amber)": "tho",
            "Kim (金 · Moonstone & Pearl)": "kim",
            "Thủy (水 · Sapphire & Obsidian)": "thuy",
        }
        theme_label = st.radio(
            "Choose a gemstone palette:",
            list(theme_map.keys()),
            index=0,
            key="somingua_theme_choice",
        )
        theme_key = theme_map[theme_label]
        th = dict(THEMES[theme_key])

        custom_colors: dict[str, str] | None = None
        with st.expander("Customize Colors (Auto-Contrast)"):
            use_custom = st.checkbox("Enable custom colors", value=False, key="somingua_custom_toggle")
            c_bg = st.color_picker("Background (auto-adjusts text contrast)", value=th["bg"], key="somingua_cp_bg")
            c_moc = st.color_picker("Primary Gemstone Accent", value=th["moc"], key="somingua_cp_moc")
            c_hoa = st.color_picker("Secondary Gemstone Accent", value=th["hoa"], key="somingua_cp_hoa")
            if use_custom:
                custom_colors = {"bg": c_bg, "moc": c_moc, "hoa": c_hoa}
                th = derive_accessible_palette(th, custom_colors)
                st.caption("WCAG 2.1 auto-contrast active: text, cards, and borders adapt automatically to your background.")

        st.markdown("---")
        st.caption("SOMINGUA Neuro-Symbolic Stack: 11 Retrieval Tools · 3 SKILL.md Modules · Deterministic Validator · 6 Original Scripts · Noto Serif/Sans TC Typography.")

    # Full-Bleed Non-Repetitive TCM Herbs, Five Elements & Multilingual Background Mural
    # Uses multiply blend on light themes & inverted screen blend on dark themes so artwork
    # remains clearly visible and color-harmonized across ALL 6 gemstone and custom themes.
    _is_dark_bg = theme_key == "thuy" or th["ink"] == "#F5F2FA"
    _mural_b64 = load_bg_mural_b64()
    if _mural_b64:
        if _is_dark_bg:
            _mural_layer_css = (
                f'background-image: url("data:image/jpeg;base64,{_mural_b64}");'
                f'filter: invert(0.92) hue-rotate(180deg) saturate(1.25) brightness(1.04);'
                f'mix-blend-mode: screen;'
                f'opacity: 0.28;'
                f'-webkit-mask-image: radial-gradient(ellipse 72% 78% at 50% 50%, rgba(0,0,0,0.20) 0%, rgba(0,0,0,0.68) 60%, rgba(0,0,0,1) 100%);'
                f'mask-image: radial-gradient(ellipse 72% 78% at 50% 50%, rgba(0,0,0,0.20) 0%, rgba(0,0,0,0.68) 60%, rgba(0,0,0,1) 100%);'
            )
        else:
            _mural_layer_css = (
                f'background-image: url("data:image/jpeg;base64,{_mural_b64}");'
                f'mix-blend-mode: multiply;'
                f'opacity: 0.26;'
                f'-webkit-mask-image: radial-gradient(ellipse 72% 78% at 50% 50%, rgba(0,0,0,0.20) 0%, rgba(0,0,0,0.68) 60%, rgba(0,0,0,1) 100%);'
                f'mask-image: radial-gradient(ellipse 72% 78% at 50% 50%, rgba(0,0,0,0.20) 0%, rgba(0,0,0,0.68) 60%, rgba(0,0,0,1) 100%);'
            )
    else:
        _mural_layer_css = "display: none;"

    st.markdown(
        f"""
        <link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600;700&family=Noto+Sans+TC:wght@400;600;700&family=Noto+Serif:wght@600;700&family=Noto+Serif+TC:wght@600;700&display=swap" rel="stylesheet" />
        <style>
          html, body, .stApp {{
            background-color: {th['bg']} !important;
            color: {th['ink']} !important;
            font-family: "Noto Sans", "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", -apple-system, sans-serif !important;
          }}
          .stApp {{
            position: relative;
            isolation: isolate;
          }}
          .stApp::before {{
            content: "";
            position: fixed;
            inset: 0;
            pointer-events: none;
            z-index: 0;
            background-size: cover;
            background-position: center center;
            background-repeat: no-repeat;
            {_mural_layer_css}
          }}
          .stApp > * {{
            position: relative;
            z-index: 1;
          }}
          [data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stMainBlockContainer"], .main, .block-container, [data-testid="stHeader"] {{
            background-color: transparent !important;
            background: transparent !important;
          }}
          [data-testid="stSidebar"] {{
            background-color: {th['head_bg']} !important;
            color: {th['ink']} !important;
          }}
          h1, h2, h3, h4, p, li, label, .stMarkdown, .stCaption {{
            color: {th['ink']} !important;
          }}
          h1, h2, h3, .hero-title {{
            font-family: "Noto Serif", "Noto Serif TC", Georgia, serif !important;
          }}
          .hero-title, .hero-sub, .hero-kicker {{ color: #FAF7F2 !important; }}
          .etym-card, .level-card, .hum-card, .wx-card {{
            background-color: {th['card']} !important;
            border-color: {th['border']} !important;
            color: {th['ink']} !important;
          }}
          .stTabs [data-baseweb="tab"] {{
            background-color: {th['head_bg']} !important;
            color: {th['ink']} !important;
          }}
          .hero-banner {{
            background: linear-gradient(135deg, #1B211C 0%, {th['moc']} 58%, {th['hoa']} 100%) !important;
            color: #FAF7F2 !important;
          }}
          .stExpander, div[data-testid="stMetric"] {{
            background-color: {th['card']} !important;
            border-color: {th['border']} !important;
            color: {th['ink']} !important;
          }}
          .stTabs [aria-selected="true"],
          .stTabs [aria-selected="true"] *,
          .stTabs [aria-selected="true"] p,
          .stTabs [aria-selected="true"] span {{
            background-color: {th['moc']} !important;
            color: #FFFFFF !important;
          }}
          .stButton > button[kind="primary"],
          .stButton > button[kind="primary"] * {{
            background-color: {th['moc']} !important;
            color: #FFFFFF !important;
            border-color: {th['moc']} !important;
          }}
          [data-testid="stElementToolbar"], [data-testid="stDataFrameToolbar"] {{
            display: none !important;
          }}
          .kpi-card {{
            background: {th['card']}; border: 1px solid {th['border']};
            border-top: 3.5px solid {th['moc']}; border-radius: 10px;
            padding: 0.78rem 0.9rem; height: 100%;
            box-shadow: 0 2px 8px rgba(0,0,0,0.03);
          }}
          .kpi-card.hoa {{ border-top-color: {th['hoa']}; }}
          .kpi-lbl {{ font-size: 0.78rem; font-weight: 700; color: {th['hoa']}; text-transform: uppercase; letter-spacing: 0.04em; margin-bottom: 2px; }}
          .kpi-val {{ font-family: "Noto Serif", "Noto Serif TC", Georgia, serif; font-size: 1.65rem; font-weight: 700; color: {th['moc']}; line-height: 1.15; }}
          .kpi-sub {{ font-size: 0.8rem; color: {th['muted']}; margin-top: 4px; line-height: 1.3; }}
          .tcm-seal {{
            display: inline-block; border: 2px solid #E8C5B0; color: #FFE8DC;
            background: rgba(139, 38, 53, 0.78); font-family: "Noto Serif TC", serif;
            font-weight: 700; font-size: 0.92rem; padding: 3px 8px; border-radius: 5px;
            letter-spacing: 0.14em; vertical-align: middle; margin-left: 10px;
          }}
          .wx-card {{
            background: {th['card']}; border: 1px solid {th['border']}; border-radius: 10px;
            padding: 0.7rem 0.8rem; text-align: center; height: 100%;
          }}
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="hero-banner">
          <div class="hero-kicker">National Taiwan University · Graduate Institute of Linguistics · LING5006 / CLLT 2026</div>
          <div class="hero-title">SOMINGUA (索明語) <span class="tcm-seal">索明印</span></div>
          <p class="hero-sub">
            Mapping Body, Mind, and Meaning Across Languages · <b>NGO Minh Huong</b> (D15142005)
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tabs = st.tabs([
        "1. Overview & Name Origin",
        "2. 3-Scale Typology & World Map",
        "3. Languages, Humanities & Body Atlas",
        "4. Knowledge & Literature Graphs",
        "5. Live Agent & Trap Lab",
        "6. References & 4-Script Lexicon",
    ])

    # =========================================================================
    # TAB 1: OVERVIEW, NAME ORIGIN & INTERACTIVE 3-LEVEL FRAMEWORK
    # =========================================================================
    with tabs[0]:
        k1, k2, k3, k4, k5 = st.columns(5)
        kpis = [
            (k1, "CLICS4 Typology", '3,447 <span style="font-size:0.86rem;font-weight:600;opacity:0.82;">varieties</span>', "23,083 anatomical forms", ""),
            (k2, "ABVD Austronesian", '14,308 <span style="font-size:0.86rem;font-weight:600;opacity:0.82;">rows</span>', "763 Taiwan Formosan rows", "hoa"),
            (k3, "Verbatim Corpus", '750 <span style="font-size:0.86rem;font-weight:600;opacity:0.82;">records</span>', "659 literary · 50 MoEDict · 41 hist.", ""),
            (k4, "Knowledge Graph", '97 <span style="font-size:0.86rem;font-weight:600;opacity:0.82;">nodes</span> / 179 <span style="font-size:0.86rem;font-weight:600;opacity:0.82;">edges</span>', "Modularity Q = 0.6645 (9 modules)", "hoa"),
            (k5, "Held-Out Agent Pass", '98.3% <span style="font-size:0.86rem;font-weight:600;opacity:0.82;">pass</span>', "59/60 test · 100% 3-level separation", ""),
        ]
        for col_k, klbl, kval, ksub, kcls in kpis:
            col_k.markdown(
                f'<div class="kpi-card {kcls}"><div class="kpi-lbl">{klbl}</div><div class="kpi-val">{kval}</div><div class="kpi-sub">{ksub}</div></div>',
                unsafe_allow_html=True,
            )

        st.markdown("### Instant In-Page Search & Suggestions")
        st.caption("Search across all 90 curated idioms, 11 TCM Suwen records, 6 cultural profiles, and 659 literary passages right on this page (zero LLM credits required).")
        s_col1, s_col2 = st.columns([3, 2])
        quick_pick = s_col2.selectbox(
            "Or try a quick suggestion:",
            [
                "(Type your own query on the left)",
                "lòng (Vietnamese heart/feelings)",
                "發脾氣 (Mandarin spleen-anger trap)",
                "sakit hati (Indonesian liver-grief)",
                "gönül (Turkish Sufi heart)",
                "spleen (English/French Galenic humor)",
                "肝膽 (Liver & Gallbladder loyalty)",
            ],
            key="somingua_quick_suggest",
        )
        default_q = "" if quick_pick.startswith("(") else quick_pick.split(" (")[0]
        site_q = s_col1.text_input("Search any word, organ, language, or author:", value=default_q, max_chars=160, placeholder="e.g., lòng, 發脾氣, hati, gönül, LIVER, Shakespeare...", key="somingua_site_search")
        if site_q.strip():
            qlow = site_q.strip().lower()
            hits_cur = [r for r in curated_records if qlow in str(r).lower()]
            hits_tcm = [t for t in tcm_list if qlow in str(t).lower()]
            hits_lit = [r for r in classic_records if qlow in str(r).lower()]
            safe_q_disp = html.escape(site_q.strip()[:100])
            st.info(f"Found **{len(hits_cur)} curated idioms**, **{len(hits_tcm)} TCM Suwen entries**, and **{len(hits_lit)} literary passages** matching `{safe_q_disp}`.")
            if hits_tcm:
                for t in hits_tcm[:3]:
                    st.markdown(f"- **TCM Suwen ({t.get('chinese_term')} / {t.get('body_concept')} · {t.get('five_phase', '')}):** Emotion: {t.get('classical_emotion', '')} | Functions: {', '.join(t.get('associated_functions', []))} ({t.get('source_anchor', '')})")
            if hits_cur:
                st.dataframe(pd.DataFrame(hits_cur)[["language", "body_concept", "lexical_form", "literal_gloss", "extended_meaning", "analytical_level"]].head(10), use_container_width=True, hide_index=True)
            if hits_lit:
                st.dataframe(pd.DataFrame(hits_lit)[["language", "author_and_work", "body_concept", "matched_term", "verbatim_line"]].head(8), use_container_width=True, hide_index=True)

        st.markdown("### TCM Five-Element (五行 · 五臟六腑) Reference Strip")
        wx_cols = st.columns(5)
        wuxing_items = [
            ("木 Wood", "#2D5A3D", "肝 Liver · 膽 Gallbladder", "Emotion: 怒 Anger", "Spring · East · Green"),
            ("火 Fire", "#8B2635", "心 Heart · 小腸 Sm. Intestine · 三焦 Sanjiao", "Emotion: 喜 Joy", "Summer · South · Crimson"),
            ("土 Earth", "#7A5C2E", "脾 Spleen · 胃 Stomach", "Emotion: 思 Pensiveness", "Late Summer · Center · Ochre"),
            ("金 Metal", "#4A5D6A", "肺 Lung · 大腸 Lg. Intestine", "Emotion: 憂 Grief", "Autumn · West · Ivory"),
            ("水 Water", "#2B5B6C", "腎 Kidney · 膀胱 Bladder", "Emotion: 恐 Fear", "Winter · North · Inkstone"),
        ]
        for wc, (wname, wcol, worg, wemo, wsea) in zip(wx_cols, wuxing_items):
            wc.markdown(
                f'<div class="wx-card" style="border-top:4px solid {wcol};">'
                f'<div style="font-family:Noto Serif TC,Georgia,serif;font-weight:700;font-size:1rem;color:{wcol};">{wname}</div>'
                f'<div style="font-size:0.82rem;font-weight:600;margin-top:4px;">{worg}</div>'
                f'<div style="font-size:0.78rem;color:{th["hoa"]};margin-top:2px;">{wemo}</div>'
                f'<div style="font-size:0.73rem;color:{th["muted"]};margin-top:2px;">{wsea}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

        components.html(build_wuxing_cycle_html(tcm_list, theme=theme_key, custom_colors=custom_colors), height=465)

        with st.expander("Full 11-Organ Suwen Five-Phase (五行) & Five-Emotion (五志) Reference Table", expanded=True):
            _WUXING_FALLBACK = {
                "TCM_01": ("Fire (火, Huǒ)", "SMALL INTESTINE (小腸) / TRIPLE BURNER (三焦)", "Joy (喜, xǐ)", "Huangdi Neijing Suwen, Ch. 5"),
                "TCM_02": ("Wood (木, Mù)", "GALLBLADDER (膽)", "Anger (怒, nù)", "Huangdi Neijing Suwen, Ch. 5"),
                "TCM_03": ("Earth (土, Tǔ)", "STOMACH (胃)", "Pensiveness / Overthinking (思, sī)", "Huangdi Neijing Suwen, Ch. 5"),
                "TCM_04": ("Metal (金, Jīn)", "LARGE INTESTINE (大腸)", "Grief / Sadness (憂·悲, yōu / bēi)", "Huangdi Neijing Suwen, Ch. 5"),
                "TCM_05": ("Water (水, Shuǐ)", "BLADDER (膀胱)", "Fear / Fright (恐, kǒng)", "Huangdi Neijing Suwen, Ch. 5"),
                "TCM_06": ("Earth (土, Tǔ)", "SPLEEN (脾)", "Earth-paired Fǔ (Zàng seat: Spleen / pensiveness 思)", "Huangdi Neijing Suwen, Ch. 5 & Ch. 8"),
                "TCM_07": ("Wood (木, Mù)", "LIVER (肝)", "Decisiveness / Courage (決斷); Wood-paired with Liver (anger 怒)", "Huangdi Neijing Suwen, Ch. 5 & Ch. 8"),
                "TCM_08": ("Fire (火, Huǒ)", "HEART (心)", "Fire-paired Fǔ (Zàng seat: Heart / joy 喜)", "Huangdi Neijing Suwen, Ch. 5 & Ch. 8"),
                "TCM_09": ("Metal (金, Jīn)", "LUNG (肺)", "Metal-paired Fǔ (Zàng seat: Lung / grief 憂·悲)", "Huangdi Neijing Suwen, Ch. 5 & Ch. 8"),
                "TCM_10": ("Water (水, Shuǐ)", "KIDNEY (腎)", "Water-paired Fǔ (Zàng seat: Kidney / fear 恐)", "Huangdi Neijing Suwen, Ch. 5 & Ch. 8"),
                "TCM_11": ("Fire (火, Huǒ, Ministerial Fire 相火)", "PERICARDIUM / HEART-FIRE SYSTEM (心包)", "Fire-paired Fǔ (waterway and qì passage; no primary Wǔ Zhì seat)", "Huangdi Neijing Suwen, Ch. 8 & Lingshu"),
            }
            tcm_rows = []
            for t in tcm_list:
                tid = t.get("tcm_id", "")
                fb = _WUXING_FALLBACK.get(tid, ("", "", "", ""))
                tcm_rows.append({
                    "ID": tid,
                    "Five Phase (五行)": t.get("five_phase") or fb[0],
                    "Organ": f"{t.get('body_concept', '')} ({t.get('chinese_term', '')}, {t.get('pinyin', '')})",
                    "Class": t.get("category", ""),
                    "Paired Organ": t.get("paired_organ") or fb[1],
                    "Classical Emotion / Role (五志)": t.get("classical_emotion") or fb[2],
                    "Suwen Anchor": t.get("suwen_wuxing_source") or t.get("source_anchor") or fb[3],
                })
            if tcm_rows:
                st.dataframe(pd.DataFrame(tcm_rows), use_container_width=True, hide_index=True)

        st.markdown("### Origin of the Name: SOMINGUA (索明語)")
        e1, e2, e3 = st.columns(3)
        with e1:
            st.markdown(
                """
                <div class="etym-card">
                  <span class="etym-badge">Soma · 索</span>
                  <h4 style="margin:0 0 6px 0;color:#2D5A3D;">Body & Exploration</h4>
                  <p style="margin:0;font-size:0.93rem;line-height:1.5;">
                    Combines <i>soma</i> ('body') with <b>索</b> (exploring and retrieving), sparked initially by
                    Traditional Chinese Medicine (TCM) associations between internal organs and emotions.
                  </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with e2:
            st.markdown(
                """
                <div class="etym-card hoa">
                  <span class="etym-badge hoa">Ming · 明</span>
                  <h4 style="margin:0 0 6px 0;color:#8B2635;">From My Name (Minh)</h4>
                  <p style="margin:0;font-size:0.93rem;line-height:1.5;">
                    <b>Ming (明)</b> comes from the author's name (<i>Minh</i>, meaning <b>intelligence, brilliance,
                    and clarity in Vietnamese</b>), reflecting the Chinese reading: <i>"exploring and illuminating language"</i>
                    or <i>"retrieving clarity through language."</i>
                  </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with e3:
            st.markdown(
                """
                <div class="etym-card">
                  <span class="etym-badge">Lingua · 語</span>
                  <h4 style="margin:0 0 6px 0;color:#2D5A3D;">Language, NLP & History</h4>
                  <p style="margin:0;font-size:0.93rem;line-height:1.5;">
                    From <i>lingua</i> ('language'), uniting NLP with comparative and historical linguistics across
                    six languages: Vietnamese, Mandarin, English, French, Turkish, and Indonesian.
                  </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("### Core Research Questions (RQ1 to RQ4)")
        rq_r1c1, rq_r1c2 = st.columns(2)
        rq_r2c1, rq_r2c2 = st.columns(2)
        rq_cards = [
            (
                rq_r1c1,
                "RQ1 · Embodied Organ Mapping",
                "How do the head and ten internal organs map onto emotion, cognition, intention, morality, and personality across six languages?",
                "Explore in Tab 3 (Anatomy Plate & Idioms) and Tab 4 (42-Node Knowledge Graph).",
                "",
            ),
            (
                rq_r1c2,
                "RQ2 · Genealogy, Contact & Intra-National Diversity",
                "Which embodied mappings recur globally, and which reflect genealogical lineage (Austronesian), areal contact, or intra-national diversity?",
                "Explore in Tab 2 (CLICS4 World Map, Intra-National & Intra-Family Graphs).",
                "hoa",
            ),
            (
                rq_r2c1,
                "RQ3 · Cultural Traditions & TCM Alignment",
                "How do systematic medical doctrines (Huangdi Neijing Suwen) align with, or diverge from, everyday idioms, classical literature, and dictionaries?",
                "Explore in Tab 3 (Truyện Kiều, RQ3 Divergence & MoEDict) and Tab 4 (TCM × Philosophy Matrix).",
                "hoa",
            ),
            (
                rq_r2c2,
                "RQ4 · Neuro-Symbolic Grounding & Verification",
                "How can deterministic retrieval, explicit domain playbooks, and post-generation validation enforce three-level separation and honest abstention at zero API cost?",
                "Explore in Tab 5 (Live Trap Lab, Deterministic Agent & 60-Item Benchmark).",
                "",
            ),
        ]
        for rcol, rtitle, rbody, rwhere, rcls in rq_cards:
            rcol.markdown(
                f'<div class="level-card {rcls}" style="margin:0.35rem 0;">'
                f'<div style="font-weight:700;font-size:0.95rem;color:{th["hoa"] if rcls else th["moc"]};margin-bottom:4px;">{rtitle}</div>'
                f'<div style="font-size:0.88rem;line-height:1.45;margin-bottom:5px;">{rbody}</div>'
                f'<div style="font-size:0.78rem;color:{th["muted"]};"><i>{rwhere}</i></div>'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.markdown("### Interactive Three-Level Analytical Framework")
        lvl_choice = st.radio(
            "Select an analytical level to inspect its scope, primary sources, and live contrast example:",
            [
                "Level 1: Everyday Linguistic & Typological Usage",
                "Level 2: Humanities-Wide Cultural Context (Archaeological, Anthropological, Historical, Geographical, Philosophical)",
                "Level 3: Systematic Traditional Medical Doctrine (TCM)",
            ],
            horizontal=False,
        )
        if lvl_choice.startswith("Level 1"):
            st.markdown(
                """
                <div class="level-card">
                  <h4 style="margin:0 0 6px 0;color:#2D5A3D;">Level 1: Everyday Lexical & Typological Usage</h4>
                  <p style="margin:0 0 6px 0;"><b>Evidence Base:</b> 3,447 CLICS4 varieties, 14,308 ABVD Austronesian rows, 836 Concepticon concepts, and 90 curated expressions.</p>
                  <p style="margin:0;"><b>Example:</b> Vietnamese <i>tốt bụng</i> ('good belly' = kind-hearted) and <i>gan dạ</i> ('liver-stomach' = courageous) reflect everyday Mainland Southeast Asian lexical semantics, not clinical medical theory.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        elif lvl_choice.startswith("Level 2"):
            st.markdown(
                """
                <div class="level-card gold">
                  <h4 style="margin:0 0 6px 0;color:#875D14;">Level 2: Five-Lens Humanities Context</h4>
                  <p style="margin:0 0 6px 0;"><b>Evidence Base:</b> Integrates <b>archaeological</b> epigraphy, <b>anthropological</b> personhood, <b>historical</b> diachrony, <b>geographical</b> areal zones, and <b>philosophical</b>/literary canons across six primary-text cultural profiles (<code>CULT_VIE</code> to <code>CULT_IND</code>) and 662 verbatim literary lines.</p>
                  <p style="margin:0;"><b>Example:</b> Indonesian <i>sakit hati</i> ('sick liver' = hurt feelings) and <i>hati nurani</i> ('illuminated liver' = conscience) reflect Pan-Austronesian hepatocentrism and Raja Ali Haji's Malay moral philosophy, independent of TCM.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                """
                <div class="level-card hoa">
                  <h4 style="margin:0 0 6px 0;color:#8B2635;">Level 3: Systematic Traditional Medical Doctrine (TCM Reference)</h4>
                  <p style="margin:0 0 6px 0;"><b>Evidence Base:</b> Separate 11-organ <i>Huangdi Neijing Suwen</i> reference (Chapters 5, 8, and 23; TCM_01 to TCM_11), mapping the Five Phases (<i>Wǔ Xíng</i> 五行) and Five Emotions (<i>Wǔ Zhì</i> 五志).</p>
                  <p style="margin:0;"><b>Example:</b> Clinical TCM assigns pensive thought (思) to Spleen (脾) and anger (怒) to Liver (肝). Yet colloquial Mandarin <i>fā píqi</i> (發脾氣, 'to lose one's temper') uses Spleen for anger and carries no TCM tag in Taiwan's MoEDict.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("### 60-Second Guided Demo Tour (Recommended Walkthrough)")
        gt1, gt2, gt3, gt4 = st.columns(4)
        with gt1:
            st.markdown(
                """
                <div class="hum-card" style="border-top-color:#2D5A3D;">
                  <span class="etym-badge">Step 1 · 15s</span><br>
                  <b>Medical Anatomy Plate</b><br>
                  Open <b>Tab 3 -> Clickable Anatomical Body Map</b> and click <b>LIVER</b> to compare all 6 original scripts (including Chữ Nôm, Jawi, Zhuyin) against TCM Suwen.
                </div>
                """,
                unsafe_allow_html=True,
            )
        with gt2:
            st.markdown(
                """
                <div class="hum-card" style="border-top-color:#8B2635;">
                  <span class="etym-badge hoa">Step 2 · 15s</span><br>
                  <b>42-Node Knowledge Graph</b><br>
                  Open <b>Tab 4 -> Part 4.2</b>, click <b>Indonesian</b> or <b>SPLEEN</b>, and inspect dashed crimson TCM divergence traps in the slidable sidebar.
                </div>
                """,
                unsafe_allow_html=True,
            )
        with gt3:
            st.markdown(
                """
                <div class="hum-card" style="border-top-color:#C48B28;">
                  <span class="etym-badge gold">Step 3 · 15s</span><br>
                  <b>3-Scale Typology</b><br>
                  Open <b>Tab 2</b> to contrast Intra-National diversity (India/Vietnam/Taiwan), Intra-Family homeland vs. dispersal (Taiwan Formosan vs. Malay), and Global CLICS4 maps.
                </div>
                """,
                unsafe_allow_html=True,
            )
        with gt4:
            st.markdown(
                """
                <div class="hum-card" style="border-top-color:#6B3FA0;">
                  <span class="etym-badge">Step 4 · 15s</span><br>
                  <b>Live Neuro-Symbolic Agent</b><br>
                  Open <b>Tab 5 -> Live Trap Lab</b> and compare Standalone vs. Full SOMINGUA on <i>發脾氣</i> or <i>sakit hati</i> with real-time validator verification.
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("")
        st.caption("Data Stewardship Notice: SOMINGUA's curated linguistic datasets and Knowledge Graph are view-only on this public portal ahead of peer-reviewed publication. Contact NGO Minh Huong (GIL NTU) for academic data inquiries.")

    # =========================================================================
    # TAB 2: 3-SCALE COMPARATIVE TYPOLOGY STUDIO + INTERACTIVE WORLD MAP
    # =========================================================================
    with tabs[1]:
        st.subheader("Three-Scale Comparative Typology Studio & Interactive Global Map")
        scale_tabs = st.tabs([
            "Interactive Global World Map (CLICS4)",
            "Scale 1: Intra-National (India vs. Vietnam)",
            "Scale 2: Intra-Family (Austronesian & Indo-European)",
            "Scale 3: Global & Cross-Family Statistics",
        ])

        # --- INTERACTIVE WORLD MAP (PLOTLY SCATTER_GEO) ---
        with scale_tabs[0]:
            if not clics_forms_df.empty and {"Latitude", "Longitude", "Concepticon_Gloss"}.issubset(clics_forms_df.columns):
                geo_df = clics_forms_df.dropna(subset=["Latitude", "Longitude"]).copy()
                concepts_avail = sorted(geo_df["Concepticon_Gloss"].dropna().unique().tolist())
                macros_avail = sorted(geo_df["Macroarea"].dropna().unique().tolist())
                mc1, mc2 = st.columns(2)
                sel_c = mc1.selectbox("Select Anatomical Concept to Map Globally:", concepts_avail, index=concepts_avail.index("LIVER") if "LIVER" in concepts_avail else 0)
                sel_m = mc2.multiselect("Filter by Macroarea:", macros_avail, default=macros_avail)
                sub_geo = geo_df[(geo_df["Concepticon_Gloss"] == sel_c) & (geo_df["Macroarea"].isin(sel_m))].drop_duplicates(subset=["Language_Name", "Form"])
                if len(sub_geo) > 1600:
                    sub_geo = sub_geo.sample(1600, random_state=42)
                fig_map = px.scatter_geo(
                    sub_geo,
                    lat="Latitude",
                    lon="Longitude",
                    color="Macroarea",
                    hover_name="Language_Name",
                    hover_data={"Family": True, "Form": True, "Macroarea": True, "Latitude": False, "Longitude": False},
                    color_discrete_sequence=[MOC, HOA, GOLD, MOC_LIGHT, HOA_WARM, AUTHOR_PLUM],
                    projection="natural earth",
                    title=f"Live Geolocated CLICS4 Varieties for '{sel_c}' ({len(sub_geo)} varieties shown; hover any dot for vernacular form & family)",
                )
                fig_map.update_traces(marker=dict(size=6, opacity=0.82, line=dict(width=0.4, color="#FCF9F4")))
                fig_map.update_geos(showcountries=True, countrycolor="#D6CFC2", landcolor="#F2ECE0", oceancolor="#E9F0EE", showocean=True)
                fig_map.update_layout(height=470, paper_bgcolor=PARCHMENT_CARD, margin=dict(l=5, r=5, t=42, b=5))
                st.plotly_chart(fig_map, use_container_width=True)

        # --- SCALE 1: INTRA-NATIONAL ---
        with scale_tabs[1]:
            st.markdown("National labels conceal deep internal genetic diversity. Compare **India (175 varieties, 6 families)** and **Vietnam (42 varieties, 5 families)** side by side:")
            intra = deep_summary.get("fig4_intranational_contrasts", {})
            c_in, c_vn = st.columns(2)
            with c_in:
                if "india_families_clics4" in intra:
                    idf = pd.DataFrame(list(intra["india_families_clics4"].items()), columns=["Language Family", "Varieties"]).sort_values("Varieties")
                    fig_in = px.bar(idf, x="Varieties", y="Language Family", orientation="h", color="Varieties",
                                    color_continuous_scale=[[0.0, "#D8CFC0"], [0.5, MOC], [1.0, HOA]], title="India (175 Varieties · 6 Distinct Families)")
                    fig_in.update_layout(height=360, coloraxis_showscale=False, paper_bgcolor=PARCHMENT_CARD, plot_bgcolor=PARCHMENT_CARD)
                    st.plotly_chart(fig_in, use_container_width=True)
            with c_vn:
                if "vietnam_families_clics4" in intra:
                    vdf = pd.DataFrame(list(intra["vietnam_families_clics4"].items()), columns=["Language Family", "Varieties"]).sort_values("Varieties")
                    fig_vn = px.bar(vdf, x="Varieties", y="Language Family", orientation="h", color="Varieties",
                                    color_continuous_scale=[[0.0, "#D8CFC0"], [0.5, MOC], [1.0, HOA]], title="Vietnam (42 Varieties · 5 Distinct Families)")
                    fig_vn.update_layout(height=360, coloraxis_showscale=False, paper_bgcolor=PARCHMENT_CARD, plot_bgcolor=PARCHMENT_CARD)
                    st.plotly_chart(fig_vn, use_container_width=True)
            st.markdown("#### Interactive Intra-National Node-Edge Graph (Click any country, family, or variety)")
            components.html(build_intra_nation_graph_html(theme=theme_key, custom_colors=custom_colors), height=610)

        # --- SCALE 2: INTRA-FAMILY ---
        with scale_tabs[2]:
            st.markdown("Compare **homeland vs. dispersal** inside Austronesian (ABVD 14,308 rows) and **Germanic vs. Romance** inside Indo-European:")
            intra = deep_summary.get("fig4_intranational_contrasts", {})
            if "abvd_unique_cognate_sets_formosan" in intra:
                f_map = intra["abvd_unique_cognate_sets_formosan"]
                i_map = intra["abvd_unique_cognate_sets_indonesian_malay"]
                sel_abvd = st.multiselect("Select ABVD anatomical/cognitive concepts:", list(f_map.keys()), default=list(f_map.keys()))
                if sel_abvd:
                    fig_abvd = go.Figure()
                    fig_abvd.add_trace(go.Bar(name="Formosan Homeland (80 varieties in Taiwan)", x=sel_abvd, y=[f_map[k] for k in sel_abvd], marker_color=MOC))
                    fig_abvd.add_trace(go.Bar(name="Indonesian / Malay (Malayo-Polynesian)", x=sel_abvd, y=[i_map.get(k, 0) for k in sel_abvd], marker_color=HOA))
                    fig_abvd.update_layout(barmode="group", yaxis_title="Unique Cognate Sets", title="Intra-Family Austronesian: Formosan Homeland vs. Indonesian/Malay",
                                           height=360, paper_bgcolor=PARCHMENT_CARD, plot_bgcolor=PARCHMENT_CARD)
                    st.plotly_chart(fig_abvd, use_container_width=True)

            if not curated_df.empty:
                ie_df = curated_df[curated_df["language"].isin(["English", "French"])]
                ie_counts = ie_df.groupby(["language", "semantic_domain"]).size().reset_index(name="Idioms")
                fig_ie = px.bar(ie_counts, x="semantic_domain", y="Idioms", color="language", barmode="group",
                                color_discrete_map={"English": MOC, "French": HOA}, title="Intra-Family Indo-European: English (West Germanic) vs. French (Romance)")
                fig_ie.update_layout(height=330, paper_bgcolor=PARCHMENT_CARD, plot_bgcolor=PARCHMENT_CARD)
                st.plotly_chart(fig_ie, use_container_width=True)
            st.markdown("#### Interactive Intra-Family Node-Edge Graph (Austronesian, Indo-European & Sinosphere)")
            components.html(build_intra_family_graph_html(theme=theme_key, custom_colors=custom_colors), height=610)

        # --- SCALE 3: GLOBAL & CROSS-FAMILY ---
        with scale_tabs[3]:
            chi_data = deep_summary.get("fig1_macroarea_chi2", {})
            if chi_data and "counts" in chi_data:
                all_macros, all_pairs = chi_data["macroareas"], chi_data["pairs"]
                m1, m2 = st.columns(2)
                sel_macros = m1.multiselect("Macroareas:", all_macros, default=all_macros, key="sc3_mac")
                sel_pairs = m2.multiselect("Colexification Pairs:", all_pairs, default=all_pairs, key="sc3_pair")
                if sel_macros and sel_pairs:
                    totals, counts_dict = chi_data["macroarea_variety_totals"], chi_data["counts"]
                    z_pct, hover_text = [], []
                    for pair in sel_pairs:
                        rp, rt = [], []
                        for m in sel_macros:
                            pair_counts = counts_dict.get(pair) or counts_dict.get(pair.replace(" / ", "/")) or {}
                            cnt = pair_counts.get(m, 0) if isinstance(pair_counts, dict) else 0
                            tot = totals.get(m, 1)
                            pct = (cnt / tot) * 100.0
                            rp.append(round(pct, 2))
                            rt.append(f"<b>{pair}</b><br>Macroarea: {m}<br>Attested: {cnt} / {tot} ({pct:.2f}%)")
                        z_pct.append(rp)
                        hover_text.append(rt)
                    fig_heat = go.Figure(data=go.Heatmap(z=z_pct, x=sel_macros, y=sel_pairs, text=hover_text, hoverinfo="text",
                                                         colorscale=[[0.0, "#F6F2EB"], [0.45, "#84A98C"], [0.75, MOC], [1.0, HOA]], colorbar=dict(title="Prevalence (%)")))
                    fig_heat.update_layout(title=f"Global Macroarea Colexification Prevalence (Chi-square = {chi_data.get('chi2', 244.03):.2f}, p = {chi_data.get('p_value', 3.68e-33):.2e})",
                                           height=390, paper_bgcolor=PARCHMENT_CARD, plot_bgcolor=PARCHMENT_CARD)
                    st.plotly_chart(fig_heat, use_container_width=True)

            g1, g2 = st.columns(2)
            with g1:
                fisher_data = deep_summary.get("fig3_austronesian_fisher", {})
                if fisher_data and "tests" in fisher_data:
                    ft_df = pd.DataFrame(fisher_data["tests"])
                    ft_df["Direction"] = ft_df["odds_ratio"].apply(lambda x: "Austronesian Enriched" if x > 1 else "Austronesian Depleted")
                    fig_or = px.bar(ft_df.sort_values("odds_ratio"), x="odds_ratio", y="pair", color="Direction", orientation="h",
                                    color_discrete_map={"Austronesian Enriched": MOC, "Austronesian Depleted": HOA},
                                    hover_data={"austro_yes": True, "non_austro_yes": True, "p_value": ":.2e"},
                                    title="Cross-Family Odds Ratios: Austronesian vs. Non-Austronesian")
                    fig_or.add_vline(x=1.0, line_dash="dash", line_color=INK)
                    fig_or.update_layout(height=350, paper_bgcolor=PARCHMENT_CARD, plot_bgcolor=PARCHMENT_CARD)
                    st.plotly_chart(fig_or, use_container_width=True)
            with g2:
                if not curated_df.empty:
                    sun_df = curated_df.copy()
                    sun_df["family"] = sun_df["language"].map(LANGUAGE_FAMILY_MAP)
                    fig_sun = px.sunburst(sun_df, path=["family", "language", "body_concept"], color="family",
                                          color_discrete_sequence=[MOC, HOA, GOLD, MOC_LIGHT, HOA_WARM],
                                          title="Cross-Family Atlas Hierarchy (Family → Language → Organ)")
                    fig_sun.update_layout(height=350, paper_bgcolor=PARCHMENT_CARD, margin=dict(l=10, r=10, t=40, b=10))
                    st.plotly_chart(fig_sun, use_container_width=True)

            if concepticon_sum and "counts_by_semantic_field" in concepticon_sum:
                c_rows = []
                for field, vals in concepticon_sum["counts_by_semantic_field"].items():
                    c_rows.extend([
                        {"Semantic Field": field, "Resource": "Concepticon Total", "Concepts": vals["concepticon_total"]},
                        {"Semantic Field": field, "Resource": "In CLICS4", "Concepts": vals["in_clics4"]},
                        {"Semantic Field": field, "Resource": "In ABVD", "Concepts": vals["in_abvd"]},
                    ])
                fig_conc = px.bar(pd.DataFrame(c_rows), x="Semantic Field", y="Concepts", color="Resource", barmode="group",
                                  color_discrete_map={"Concepticon Total": SLATE, "In CLICS4": MOC, "In ABVD": HOA},
                                  title="Concepticon Cross-Resource Coverage Audit (836 Concepts)")
                fig_conc.update_layout(height=320, paper_bgcolor=PARCHMENT_CARD, plot_bgcolor=PARCHMENT_CARD)
                st.plotly_chart(fig_conc, use_container_width=True)

    # =========================================================================
    # TAB 3: LANGUAGES (5-LENS HUMANITIES), CLICKABLE BODY ATLAS & TIMELINE
    # =========================================================================
    with tabs[2]:
        sub_mode = st.radio(
            "Choose Exploration Lens:",
            [
                "By Language: 3 Levels + 5 Humanities Perspectives",
                "Clickable Anatomical Body Map & Visual Concept Treemap",
                "Diachronic Timeline, Truyện Kiều, RQ3 & MoEDict",
            ],
            horizontal=True,
        )

        if sub_mode.startswith("By Language"):
            sel_lang = st.selectbox("Select a Focus Language:", ["Vietnamese", "Mandarin", "English", "French", "Turkish", "Indonesian"])
            fam_name = LANGUAGE_FAMILY_MAP.get(sel_lang, "")
            cp = next((c for c in cultural_list if c["language"] == sel_lang), None)
            hum = LANGUAGE_HUMANITIES_LEVEL2.get(sel_lang, {})

            l1_c, l3_c = st.columns(2)
            with l1_c:
                st.markdown(
                    f"""
                    <div class="level-card">
                      <span class="etym-badge">Level 1 · Everyday Lexical & Typological Usage</span>
                      <h4 style="margin:4px 0;color:#2D5A3D;">{sel_lang} ({fam_name})</h4>
                      <p style="font-size:0.9rem;margin:0;line-height:1.5;">{LANGUAGE_LEVEL1_BG.get(sel_lang, '')}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with l3_c:
                if cp:
                    st.markdown(
                        f"""
                        <div class="level-card hoa">
                          <span class="etym-badge hoa">Level 3 · TCM Boundary & Contact</span>
                          <h4 style="margin:4px 0;color:#8B2635;">Relation to Huangdi Neijing TCM</h4>
                          <p style="font-size:0.9rem;margin:0;line-height:1.5;">{cp['tcm_boundary_statement']}</p>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            st.markdown(f"#### Level 2: Five Humanities Perspectives for {sel_lang}")
            h_cols = st.columns(5)
            for col_obj, (lens_key, lens_lbl) in zip(
                h_cols,
                [
                    ("archaeological", "Archaeological"),
                    ("anthropological", "Anthropological"),
                    ("historical", "Historical"),
                    ("geographical", "Geographical"),
                    ("philosophical", "Philosophical"),
                ],
            ):
                with col_obj:
                    st.markdown(
                        f"""
                        <div class="hum-card">
                          <span class="etym-badge gold">{lens_lbl}</span>
                          <div>{hum.get(lens_key, '')}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            if cp:
                st.caption(f"**Primary Organ Seats:** {format_organ_seats(cp.get('primary_organ_seats'))} | **Canonical Texts:** {format_canonical_texts(cp.get('canonical_primary_texts', []))}")

            lang_cur = curated_df[curated_df["language"] == sel_lang] if not curated_df.empty else pd.DataFrame()
            lang_lit = classic_df[classic_df["language"] == sel_lang] if not classic_df.empty else pd.DataFrame()

            if not lang_cur.empty:
                vc1, vc2 = st.columns(2)
                with vc1:
                    dom_df = lang_cur.groupby(["body_concept", "semantic_domain"]).size().reset_index(name="Count")
                    fig_ld = px.bar(dom_df, x="body_concept", y="Count", color="semantic_domain",
                                    color_discrete_sequence=[MOC, HOA, GOLD, MOC_LIGHT, HOA_WARM, SLATE],
                                    title=f"{sel_lang}: Visual Organ-to-Domain Mapping")
                    fig_ld.update_layout(height=310, paper_bgcolor=PARCHMENT_CARD, plot_bgcolor=PARCHMENT_CARD)
                    st.plotly_chart(fig_ld, use_container_width=True)
                with vc2:
                    lvl_df = lang_cur["analytical_level"].value_counts().reset_index()
                    lvl_df.columns = ["Analytical Level", "Records"]
                    fig_lp = px.pie(lvl_df, names="Analytical Level", values="Records", hole=0.45,
                                    color_discrete_sequence=[MOC, GOLD, HOA], title=f"{sel_lang}: Curated Records by Level")
                    fig_lp.update_layout(height=310, paper_bgcolor=PARCHMENT_CARD)
                    st.plotly_chart(fig_lp, use_container_width=True)

            sub_t1, sub_t2 = st.tabs([f"All {len(lang_cur)} Curated Idioms ({sel_lang})", f"All {len(lang_lit)} Verbatim Literary Lines ({sel_lang})"])
            with sub_t1:
                if not lang_cur.empty:
                    st.dataframe(lang_cur[["record_id", "body_concept", "lexical_form", "literal_gloss", "extended_meaning", "semantic_domain", "analytical_level", "period_and_source"]], use_container_width=True, hide_index=True)
            with sub_t2:
                if not lang_lit.empty:
                    lit_organ = st.selectbox("Filter literary lines by organ:", ["ALL"] + sorted(lang_lit["body_concept"].dropna().unique().tolist()))
                    show_lit = lang_lit if lit_organ == "ALL" else lang_lit[lang_lit["body_concept"] == lit_organ]
                    st.dataframe(show_lit[["author_and_work", "period", "body_concept", "matched_term", "verbatim_line"]], use_container_width=True, hide_index=True)

        elif sub_mode.startswith("Clickable Anatomical"):
            st.markdown("#### Medical-School Anatomical Plate (Click any organ pin to inspect all 6 original scripts, curated idioms & TCM Suwen doctrine)")
            components.html(build_body_map_html(curated_records, tcm_list, theme=theme_key, custom_colors=custom_colors), height=595)

            st.markdown("#### Native Dictionary Pronunciation & IPA Studio (All 11 Anatomical Concepts)")
            st.caption("Select any of the 11 anatomical concepts below to inspect dictionary IPA, original scripts, and play genuine native-accent audio across all 6 languages (also syncs the Concept Treemap below).")
            organs = sorted(curated_df["body_concept"].dropna().unique().tolist()) if not curated_df.empty else list(ANATOMY_IPA_LEXICON.keys())
            sel_organ = st.selectbox(
                "Select Anatomical Concept (Syncs Pronunciation Studio + Visual Treemap):",
                organs,
                index=organs.index("LIVER") if "LIVER" in organs else 0,
                key="somingua_anatomy_concept_sync",
            )
            ipa_entries = ANATOMY_IPA_LEXICON.get(sel_organ, {})
            if ipa_entries:
                lang_order = ["Vietnamese", "Mandarin", "Indonesian", "Turkish", "French", "English"]
                row1_cols = st.columns(3)
                row2_cols = st.columns(3)
                all_pcols = list(row1_cols) + list(row2_cols)
                lang_accents = {
                    "Vietnamese": "#9B2C3E",
                    "Mandarin": "#B87A14",
                    "Indonesian": "#1F6B4B",
                    "Turkish": "#C85A17",
                    "French": "#5B2C6F",
                    "English": "#2E5A88",
                }
                for pcol, lg in zip(all_pcols, lang_order):
                    info = ipa_entries.get(lg)
                    if not info:
                        continue
                    with pcol:
                        st.markdown(
                            f'<div class="hum-card" style="border-top:3.5px solid {lang_accents[lg]};margin-bottom:6px;">'
                            f'<div style="font-weight:700;font-size:0.9rem;color:{lang_accents[lg]};">{lg}</div>'
                            f'<div style="font-size:0.92rem;font-weight:600;margin-top:2px;">{info["display"]}</div>'
                            f'<div style="font-size:0.8rem;opacity:0.82;">{info["script"]}</div>'
                            f'<div style="font-family:monospace;font-size:0.82rem;margin-top:3px;">{info["ipa"]}</div>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                        if st.button(f"🔊 Play Native {lg}", key=f"tts_{sel_organ}_{lg}", use_container_width=True):
                            audio_bytes = synthesize_native_audio(info["tts"], info["lang_code"])
                            if audio_bytes:
                                st.audio(audio_bytes, format="audio/mp3", autoplay=True)
                            else:
                                st.caption("Native audio requires gTTS online access; IPA transcription is shown above.")

            st.markdown("#### Interactive Visual Concept Treemap")

            sub_org = curated_df[curated_df["body_concept"] == sel_organ] if not curated_df.empty else pd.DataFrame()
            if not sub_org.empty:
                fig_tree = px.treemap(
                    sub_org, path=["language", "semantic_domain", "lexical_form"], color="language",
                    color_discrete_sequence=[MOC, HOA, GOLD, MOC_LIGHT, HOA_WARM, SLATE],
                    hover_data=["literal_gloss", "extended_meaning", "analytical_level"],
                    title=f"Visual Semantic Treemap for {sel_organ} (Click tiles to zoom in)",
                )
                fig_tree.update_layout(height=390, paper_bgcolor=PARCHMENT_CARD, margin=dict(l=10, r=10, t=42, b=10))
                st.plotly_chart(fig_tree, use_container_width=True)

        else:
            if not hist_df.empty:
                tdf = hist_df.copy()
                tdf["approx_year"] = tdf["period"].apply(parse_approx_year)
                fig_tl = px.scatter(
                    tdf, x="approx_year", y="language", color="language",
                    hover_data={"expression_or_term": True, "body_concept": True, "period": True, "source_name": True, "verbatim_quote": True},
                    color_discrete_sequence=[MOC, HOA, GOLD, MOC_LIGHT, HOA_WARM, AUTHOR_PLUM],
                    title="Interactive Diachronic Timeline of Verified Primary Attestations (4th c. BCE to 19th c. CE)",
                    labels={"approx_year": "Approximate Year (Negative = BCE)", "language": "Language"},
                )
                fig_tl.update_traces(marker=dict(size=12, line=dict(width=1.5, color=INK)))
                fig_tl.update_layout(height=340, paper_bgcolor=PARCHMENT_CARD, plot_bgcolor=PARCHMENT_CARD)
                st.plotly_chart(fig_tl, use_container_width=True)

            ch1, ch2, ch3 = st.columns(3)
            with ch1:
                st.markdown("#### Truyện Kiều Organ Audit")
                if kieu_data and "organ_line_counts" in kieu_data:
                    counts, samples = kieu_data["organ_line_counts"], kieu_data.get("sample_lines", {})
                    kdf = pd.DataFrame([{"Organ": k, "Lines": v, "Sample": "<br>".join(samples.get(k, [])[:2]) or "0 attestations"} for k, v in counts.items()]).sort_values("Lines", ascending=True)
                    fig_k = px.bar(kdf, x="Lines", y="Organ", orientation="h", color="Lines",
                                   color_continuous_scale=[[0.0, "#D8CFC0"], [0.4, MOC_LIGHT], [1.0, HOA]], hover_data={"Sample": True, "Lines": True})
                    fig_k.update_layout(height=330, coloraxis_showscale=False, paper_bgcolor=PARCHMENT_CARD, plot_bgcolor=PARCHMENT_CARD, margin=dict(l=5, r=10, t=15, b=15))
                    st.plotly_chart(fig_k, use_container_width=True)
            with ch2:
                st.markdown("#### RQ3: TCM vs. Literary Alignment")
                rq3 = deep_summary.get("fig6_rq3_tcm_vs_literary", {})
                if rq3 and "bins" in rq3:
                    bins, t_c, z_c, v_c = rq3["bins"], rq3["tcm_counts"], rq3["zh_literary_counts"], rq3["vi_literary_counts"]
                    t_s, z_s, v_s = max(1, sum(t_c.values())), max(1, sum(z_c.values())), max(1, sum(v_c.values()))
                    fig_r = go.Figure()
                    fig_r.add_trace(go.Bar(name="TCM", x=bins, y=[t_c[b] / t_s * 100 for b in bins], marker_color=HOA))
                    fig_r.add_trace(go.Bar(name="Mandarin Lit", x=bins, y=[z_c[b] / z_s * 100 for b in bins], marker_color=MOC))
                    fig_r.add_trace(go.Bar(name="Vietnamese Lit", x=bins, y=[v_c[b] / v_s * 100 for b in bins], marker_color=GOLD))
                    fig_r.update_layout(barmode="group", yaxis_title="Share (%)", height=330, legend=dict(orientation="h", y=1.12, x=0.5, xanchor="center"),
                                        paper_bgcolor=PARCHMENT_CARD, plot_bgcolor=PARCHMENT_CARD, margin=dict(l=5, r=10, t=35, b=15))
                    st.plotly_chart(fig_r, use_container_width=True)
            with ch3:
                st.markdown("#### Taiwan MoEDict Audit (50 Idioms)")
                m_org = diachronic_summary.get("moedict_by_organ", {})
                if m_org:
                    m_rows = []
                    for org_lbl, stats in m_org.items():
                        tcm_n, tot_n = stats.get("tcm_marked", 0), stats.get("terms", 0)
                        m_rows.extend([
                            {"Organ": org_lbl, "Category": "Non-TCM Everyday", "Count": max(0, tot_n - tcm_n)},
                            {"Organ": org_lbl, "Category": "TCM-Marked", "Count": tcm_n},
                        ])
                    fig_m = px.bar(pd.DataFrame(m_rows), x="Count", y="Organ", color="Category", orientation="h", barmode="stack",
                                   color_discrete_map={"Non-TCM Everyday": MOC, "TCM-Marked": HOA})
                    fig_m.update_layout(height=330, legend=dict(orientation="h", y=1.12, x=0.5, xanchor="center"),
                                        paper_bgcolor=PARCHMENT_CARD, plot_bgcolor=PARCHMENT_CARD, margin=dict(l=5, r=10, t=35, b=15))
                    st.plotly_chart(fig_m, use_container_width=True)

    # =========================================================================
    # TAB 4: CLEAN CONCENTRIC KNOWLEDGE GRAPH + LITERATURE & AUTHORS GRAPH
    # =========================================================================
    with tabs[3]:
        st.markdown("### Part 4.1: Multi-Part Neuro-Symbolic Semantic Atlas (Radial Hub, TCM x Philosophy Matrix & 3-Scale Corpora)")
        st.markdown("Explore each organ as a spacious radial constellation, inspect the 6x6 **TCM Suwen vs. Cultural Philosophy Dialogue Matrix**, compare all 3 typological scales, and browse all 90 curated expressions.")
        if kg_data or curated_records:
            components.html(build_interactive_kg_html(kg_data, curated_records, cultural_list, tcm_list), height=820)

        st.markdown("---")
        st.markdown("### Part 4.2: Robust 42-Node, 110+ Edge Cross-Linguistic Knowledge Graph (3 Concentric Rings + Slidable Sidebar)")
        st.markdown("Inner Ring: 6 Languages & Philosophies · Middle Ring: 11 Anatomical Organs · Outer Ring: 11 TCM Suwen Doctrines, 7 Semantic Domains, and 7 Canonical Authors. Dashed crimson edges mark verified TCM divergence traps.")
        components.html(build_node_edge_kg_html(curated_records, cultural_list, tcm_list, theme=theme_key, custom_colors=custom_colors), height=750)

        st.markdown("---")
        st.markdown("### Part 4.3: Editorial Literary Constellation Atlas (Original Primary Sources)")
        st.markdown("Proportional Bezier ribbons link 6 literary traditions to 18 canonical authors and 11 anatomical concepts across 659 verified literary passages traced to their original bibliographic editions.")
        if classic_records:
            components.html(build_literature_kg_html(classic_records), height=680)

        st.markdown("---")
        st.markdown("### Part 4.4: Structural Centrality & 300-DPI Publication Figure Archive")
        top_btwn = kg_data.get("summary", {}).get("top_betweenness", [])
        if top_btwn:
            top_k = st.slider("Top Cross-Linguistic Hubs by Betweenness Centrality:", min_value=5, max_value=min(15, len(top_btwn)), value=10)
            bdf = pd.DataFrame(top_btwn[:top_k]).sort_values("betweenness", ascending=True)
            fig_btwn = px.bar(bdf, x="betweenness", y="label", orientation="h", color="betweenness",
                              color_continuous_scale=[[0.0, "#C9D6CE"], [0.5, MOC], [1.0, HOA]], hover_data={"degree": True, "betweenness": ":.4f"})
            fig_btwn.update_layout(height=310, coloraxis_showscale=False, paper_bgcolor=th["card"], plot_bgcolor=th["card"], margin=dict(l=10, r=15, t=20, b=20))
            st.plotly_chart(fig_btwn, use_container_width=True)

        with st.expander("Print-Ready 300-DPI Publication Figure Archive (fig01 to fig17)"):
            cats = ["All"] + sorted({cat for _, cat, _, _ in STANDALONE_FIGURES})
            sel_cat = st.radio("Filter archive by section:", cats, horizontal=True)
            for fname, cat, ftitle, fcap in STANDALONE_FIGURES:
                if sel_cat != "All" and cat != sel_cat:
                    continue
                fpath = FIG_DIR / fname
                if fpath.exists():
                    st.markdown(f"**{ftitle}**")
                    st.image(str(fpath), caption=fcap, use_container_width=True)

    # =========================================================================
    # TAB 5: LIVE AGENT, SIDE-BY-SIDE TRAP LAB & TCM MYTH QUIZ
    # =========================================================================
    with tabs[4]:
        st.markdown(
            f"""
            <div class="level-card" style="border-left-color:{th['moc']};background:{th['card']};">
              <span class="etym-badge">SOMINGUA Neuro-Symbolic Agent Architecture (Live in This Tab)</span>
              <h4 style="margin:4px 0 6px 0;color:{th['moc']};">4-Stage Retrieval-Grounded Agent Pipeline</h4>
              <p style="margin:0;font-size:0.9rem;line-height:1.5;">
                <b>1. 11 Deterministic Retrieval Tools</b> (CLICS4, ABVD, Concepticon, Curated 90-Idiom Atlas, 6 Cultural Profiles, 11 TCM Suwen Records, 659 Literary Passages, Truyện Kiều, MoEDict, KG) &rarr;
                <b>2. 3 Modular Domain Playbooks</b> (Cross-Linguistic Semantics, 3-Level Separation, Citation &amp; Abstention Policy) &rarr;
                <b>3. Zero-Credit Deterministic Engine</b> (Runs 100% locally via retrieval and domain rules; no external LLM API credits used) &rarr;
                <b>4. Deterministic Post-Generation Validator</b> (enforces 100% 3-level separation, 0% hallucinated IDs, and honest abstention on verified corpus gaps).
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.subheader("Interactive Challenge: Spot the TCM Myth!")
        q_idx = st.selectbox("Choose a cross-linguistic case:", range(len(TCM_MYTH_QUIZ)), format_func=lambda i: TCM_MYTH_QUIZ[i]["expression"])
        q_item = TCM_MYTH_QUIZ[q_idx]
        st.markdown(f"**{q_item['prompt']}**")
        user_ans = st.radio("Your verdict:", q_item["options"], key=f"quiz_{q_item['id']}")
        if st.button("Check Grounded Verdict", key=f"btn_{q_item['id']}"):
            if user_ans == q_item["correct"]:
                st.success(f"Correct! {q_item['explanation']}")
            else:
                st.warning(f"Not quite. Verified answer: **{q_item['correct']}**. {q_item['explanation']}")

        st.markdown("---")
        st.subheader("Live Side-by-Side Trap Lab: Standalone vs. Full SOMINGUA")
        trap_queries = [
            "Does Mandarin '發脾氣' mean Traditional Chinese Medicine assigns anger to the Spleen?",
            "Do Indonesian 'sakit hati' and 'hati nurani' reflect Traditional Chinese Medicine?",
            "What are the top CLICS4 v1.0 colexifications for GALL BLADDER (Concepticon 3372)?",
            "How many times does anatomical 'tim' appear in Nguyễn Du's Truyện Kiều?",
        ]
        sel_trap = st.selectbox("Select a Hallucination / TCM-Conflation Trap:", trap_queries)
        if st.button("Compare Standalone vs. Full SOMINGUA Side by Side", type="primary"):
            c_std, c_full = st.columns(2)
            with c_std:
                st.markdown("#### Standalone Baseline (No Retrieval / No Skills)")
                r_std = run_agent(user_query=sel_trap, provider="offline", condition="standalone", log_memory=False)
                v_std = r_std["validation"]
                if v_std["status"] == "OK":
                    st.info("Validator: OK (limited detail)")
                else:
                    st.error("Validator Caught Violations: " + " | ".join(v_std["violations"]))
                st.markdown(r_std["answer"])
            with c_full:
                st.markdown("#### Full SOMINGUA Neuro-Symbolic Agent")
                r_full = run_agent(user_query=sel_trap, provider="offline", condition="full_somingua", log_memory=False)
                v_full = r_full["validation"]
                if v_full["status"] == "OK":
                    st.success(f"Validator PASS · Citations: {', '.join(v_full['valid_citations_found']) or 'Verified'} · 0 Hallucinated IDs")
                else:
                    st.error("Violations: " + " | ".join(v_full["violations"]))
                st.markdown(r_full["answer"])

        st.markdown("---")
        st.subheader("Interactive SOMINGUA Neuro-Symbolic Agent (Deterministic · Zero External LLM Credits)")
        st.caption("This public sandbox runs exclusively on SOMINGUA's deterministic retrieval tools, SKILL.md rules, and post-generation validator (zero external LLM API calls or credits).")
        col_a, col_c = st.columns([3, 1])
        condition = col_c.selectbox("Ablation Mode", ["full_somingua", "skills_only", "standalone"], index=0)
        suggested_agent_q = st.selectbox(
            "Quick Agent Prompt Suggestions:",
            [
                "Separate linguistic, cultural, and TCM levels for Vietnamese 'lòng', 'tâm', and 'sôi gan'.",
                "Why is Mandarin '發脾氣' (fā píqì) a TCM-conflation trap?",
                "Compare Indonesian 'sakit hati' with TCM Suwen Liver doctrine.",
                "Contrast English 'vent one's spleen' with French 'avoir le cœur gros'.",
                "How does Turkish 'gönül' differ from 'ciğer'?",
            ],
            key="somingua_agent_suggest",
        )
        user_q = col_a.text_area("Ask SOMINGUA (or edit the suggestion below):", value=suggested_agent_q, max_chars=400, height=85)
        if st.button("Run Deterministic SOMINGUA Analysis") and user_q.strip():
            with st.spinner("Executing 11 retrieval tools & deterministic 3-level validator..."):
                try:
                    res = run_agent(user_query=user_q.strip(), provider="offline", condition=condition, log_memory=False)
                    val = res["validation"]
                    if val["status"] == "OK":
                        st.success(f"Validator PASS · Verified Citations: {', '.join(val['valid_citations_found']) or 'None required'} · 0 Hallucinated IDs")
                    else:
                        st.error("Validator Flagged Violations: " + " | ".join(val["violations"]))
                    st.markdown(res["answer"])
                except Exception as exc:
                    st.error(f"Execution error: {exc}")

        st.markdown("### Interactive Extrinsic Benchmark Dashboard (Frozen 60-Item Held-Out Test)")
        if offline_summary:
            m = offline_summary["conditions"]["full_somingua"]["metrics"]
            e1, e2, e3, e4 = st.columns(4)
            eval_kpis = [
                (e1, "Composite Pass (n=60)", f"{m['composite_pass']['mean']*100:.1f}%", f"95% CI [{m['composite_pass']['ci_low']*100:.1f}%, {m['composite_pass']['ci_high']*100:.1f}%]", ""),
                (e2, "Citation Fidelity", f"{m['citation_pass']['mean']*100:.1f}%", "0% Hallucinated IDs", "hoa"),
                (e3, "3-Level Separation", f"{m['three_level_pass']['mean']*100:.1f}%", "0% TCM Conflation", ""),
                (e4, "Honest Abstention", f"{m['abstention_pass']['mean']*100:.1f}%", "43 Missing & Gap Probes", "hoa"),
            ]
            for col_e, elbl, eval_v, esub, ecls in eval_kpis:
                col_e.markdown(
                    f'<div class="kpi-card {ecls}"><div class="kpi-lbl">{elbl}</div><div class="kpi-val">{eval_v}</div><div class="kpi-sub">{esub}</div></div>',
                    unsafe_allow_html=True,
                )

            cond_rows = []
            for cname, cdata in offline_summary.get("conditions", {}).items():
                cm = cdata.get("metrics", {})
                for mk, ml in [("composite_pass", "Composite Pass"), ("citation_pass", "Citation Fidelity"), ("three_level_pass", "3-Level Separation"), ("abstention_pass", "Honest Abstention")]:
                    if mk in cm:
                        cond_rows.append({"Condition": cname, "Metric": ml, "Score (%)": round(cm[mk]["mean"] * 100, 1)})
            if cond_rows:
                fig_ab = px.bar(pd.DataFrame(cond_rows), x="Metric", y="Score (%)", color="Condition", barmode="group",
                                color_discrete_map={"full_somingua": MOC, "skills_only": GOLD, "standalone": HOA}, range_y=[0, 108])
                fig_ab.update_layout(height=320, paper_bgcolor=PARCHMENT_CARD, plot_bgcolor=PARCHMENT_CARD, margin=dict(l=10, r=15, t=25, b=20))
                st.plotly_chart(fig_ab, use_container_width=True)


    # =========================================================================
    # TAB 6: ACADEMIC REFERENCES, ORIGINAL PRIMARY SOURCES & 4-SCRIPT CHINESE
    # =========================================================================
    with tabs[5]:
        st.subheader("Original & Historical Scripts Across All 6 Languages")
        st.markdown("Displays modern orthography alongside historical original scripts: Vietnamese **Chữ Nôm** (字喃), Mandarin **Traditional / Simplified / Pinyin / Zhuyin** (ㄅㄆㄇㄈ), **Ottoman Turkish** Arabic script, **Classical Malay Jawi**, French accented ligatures, and Old/Early Modern English.")
        st.dataframe(pd.DataFrame(ORIGINAL_SCRIPTS_ALL_LANGUAGES), use_container_width=True, hide_index=True)

        st.markdown("---")
        st.subheader("Mandarin & TCM 4-Script Reference (Traditional | Simplified | Pinyin | Zhuyin)")
        st.markdown("Prepared for readers in Taiwan and internationally with **Traditional Chinese (繁體)**, **Simplified Chinese (简体)**, **Hanyu Pinyin**, and **Zhuyin / Bopomofo (注音)**.")
        st.dataframe(pd.DataFrame(ZH_FOUR_SCRIPT), use_container_width=True, hide_index=True)

        st.markdown("---")
        st.subheader("Academic Bibliography (APA 7th Edition) & Traced Original Primary Sources")
        st.markdown("All citations follow strict APA 7th edition formatting. Digital-archive extracts are traced to their canonical original editions, authors, and dynasties rather than cited as generic archive URLs.")
        for sec_name, refs in ACADEMIC_REFERENCES.items():
            st.markdown(f"#### {sec_name}")
            for ref in refs:
                st.markdown(f"- {ref}")


        st.markdown("---")
        st.subheader("Cite This Atlas (APA 7th Edition & BibTeX)")
        c_apa, c_bib = st.columns(2)
        with c_apa:
            st.markdown("**APA 7th Edition**")
            st.code(
                'Ngo, M. H. (2026). SOMINGUA (索明語): Mapping body, mind, and meaning across languages: A cross-linguistic semantic atlas and retrieval-grounded neuro-symbolic agent for embodied and visceral concepts [Interactive web application & research corpus]. Graduate Institute of Linguistics, National Taiwan University (LING5006).',
                language="text",
            )
        with c_bib:
            st.markdown("**BibTeX**")
            st.code(
                """@misc{ngo2026somingua,
  author       = {Ngo, Minh Huong},
  title        = {{SOMINGUA} (索明語): Mapping Body, Mind, and Meaning Across Languages},
  year         = {2026},
  institution  = {Graduate Institute of Linguistics, National Taiwan University},
  note         = {LING5006 / CLLT 2026 Semantic Atlas and Neuro-Symbolic Agent}
}""",
                language="bibtex",
            )


if __name__ == "__main__":
    main()