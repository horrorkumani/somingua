# SOMINGUA (索明語)

**Mapping Body, Mind, and Meaning Across Languages: A Cross-Linguistic Semantic Atlas and Retrieval-Grounded Neuro-Symbolic Agent for Embodied and Visceral Concepts**

- **Author:** NGO Minh Huong (`D15142005`), Graduate Institute of Linguistics, National Taiwan University (GIL NTU)
- **Course:** LING5006 / CLLT 2026: *Linguistic Foundations of Large Language Models* (Prof. Shu-Kai Hsieh)
- **Live Interactive Web App:** [https://somingua.streamlit.app/](https://somingua.streamlit.app/)
- **GitHub Repository:** [https://github.com/horrorkumani/somingua](https://github.com/horrorkumani/somingua)

## Origin of the Name: SOMINGUA (索明語)

**SOMINGUA** (Chinese name: **索明語**) combines ***soma*** ('body'), **Ming (明)** (from the author's name, *Minh*, meaning intelligence, brilliance, and clarity in Vietnamese), and ***lingua*** ('language'). Its Chinese name can also be read as **"exploring and illuminating language"** or **"retrieving clarity through language."**

The project's initial inspiration came from Traditional Chinese Medicine (TCM), which associates internal organs with emotions, thoughts, and psychological functions. Rather than applying the TCM framework to every language, SOMINGUA connects Natural Language Processing (NLP) with comparative and historical linguistics to investigate how different linguistic communities express relationships between the human body and abstract concepts across six languages: Vietnamese, Mandarin, English, French, Turkish, and Indonesian.

## 1. Research Questions

- **RQ1 (Cross-Linguistic Embodied Mapping):** How are `HEAD` and internal organs (`HEART`, `LIVER`, `STOMACH`, `BELLY`, `BRAIN`, `LUNG`, `KIDNEY`, `GALLBLADDER`/`BILE`, `SPLEEN`, `INTESTINES`) mapped to emotion, cognition, intention, and personality across languages?
- **RQ2 (Genealogy vs. Cultural/Areal Contact):** Which associations are shared cross-linguistically vs. specific to linguistic or cultural traditions (including intra-national diversity in India, Vietnam, Taiwan, and Indonesia)?
- **RQ3 (Three Analytical Levels & TCM Alignment):** How do traditional medical systems (*Huangdi Neijing Suwen*) relate to and diverge from everyday linguistic idioms and documented cultural-philosophical models across six traditions?
- **RQ4 (Neuro-Symbolic Retrieval-Grounded Agent):** How can a retrieval-grounded agent with explicit domain skills and a deterministic validator support cross-linguistic comparison while enforcing 3-level separation and honest missing-data abstention?

## 2. Live Web Portal Highlights (6 Tabs)

Deployed publicly at [https://somingua.streamlit.app/](https://somingua.streamlit.app/):

1. **Overview & Name Origin:** Project architecture, Core Research Questions (RQ1 to RQ4), Five-Element (*Wǔ Xíng*) reference strip, interactive clickable *Xiāngshēng/Xiāngkè* SVG pentagram, and 11-organ *Suwen* Five-Phase & Five-Emotion (*Wǔ Zhì*) table, and Guided Demo Tour.
2. **3-Scale Typology & World Map:** Global CLICS4 macroarea heatmaps, world map, Austronesian odds ratios, and intra-national/intra-family diversity.
3. **Languages, Humanities & Body Atlas:** Six-language 3-level explorer, 5-lens humanities cards, clickable 11-pin bilingual TCM anatomy plate, and 66-entry dictionary IPA + native pronunciation studio (`gTTS`).
4. **Knowledge & Literature Graphs:** Clean concentric 3-ring Knowledge Graph (`vis-network`), 4-part Semantic Atlas, Literary Constellation Atlas, and intra-national/intra-family graphs.
5. **Live Agent & Trap Lab:** Locked zero-credit deterministic neuro-symbolic agent (no external LLM API credits exposed), in-page search with suggestions, and Spot-the-TCM-Myth quiz.
6. **References & 4-Script Guide:** 4-script Mandarin orthographic reference (Traditional, Simplified, Pinyin, Zhuyin), bibliography, and all 18 publication figures.

Visual design features six gemstone palettes (Minh Huong Signature Amethyst & Carnelian plus separate Five-Element themes for Mộc, Hỏa, Thổ, Kim, and Thủy dark mode) powered by a WCAG 2.1 auto-contrast engine over a full-bleed TCM botanical herbs, Five-Element compass, and multilingual calligraphy mural (`figures/somingua_bg_mural.jpg`).

## 3. Three-Tier Data Separation & Key Findings

| Tier | Resource | Verified Scope |
| :--- | :--- | :--- |
| **Tier 1 (Typological Index)** | **CLICS4 v1.0**, **ABVD**, **Concepticon** | 3,447 CLICS4 varieties (23,083 global anatomical forms; 1,145 colexification edges), 14,308 ABVD Austronesian rows (763 Formosan), 836 Concepticon concepts |
| **Tier 2 (Verbatim Primary Corpus)** | **Classic Literary Corpus**, **MoEDict API**, **Historical Attestations** | 659 clean literary passages across 6 languages, 50 MoEDict Mandarin idioms (86% without explicit TCM tag), 41 dated historical attestations (*Truyện Kiều* 2,605 lines, Shakespeare, ATILF/TLFi, Yunus Emre, *Gurindam Dua Belas*) |
| **Tier 3 (Curated 3-Layer Atlas & Benchmark)** | **Curated Atlas**, **Cultural Profiles**, **TCM Ref**, **Frozen Benchmark** | 90 curated 3-layer idioms, 6 cultural-philosophical profiles, 11 TCM *Suwen* records (with *Wǔ Xíng* Five Phases & *Wǔ Zhì* Five Emotions), 72-item frozen benchmark (12 dev, 60 held-out test) |

- **Global Macroarea Typology:** Strong macroarea dependence across 8 pairs x 6 macroareas ($\chi^2 = 244.03, p = 3.68 \times 10^{-33}$).
- **RQ3 TCM vs. Literary Alignment:** Mandarin literature aligns closer to TCM (`JSD = 0.2972`) than Vietnamese literature (`JSD = 0.5060`); in *Truyện Kiều*, `lòng` appears 122 times vs. `tim` 0 times. In MoEDict ($n = 50$), 86% of Mandarin body-organ idioms carry no TCM tag.
- **Knowledge Graph:** 97 nodes, 179 edges, 9 Louvain communities ($Q = 0.6645$).
- **Held-Out Evaluation ($n = 60$):** 98.3% composite pass (95% bootstrap CI `[95.0%, 100.0%]`), 100% 3-level separation, 100% honest abstention, and 0% hallucinated IDs.

## 4. Repository & Submission File Tree

```text
somingua/
├── app.py                              # 6-tab Streamlit web app (https://somingua.streamlit.app/)
├── requirements.txt                    # Python dependencies (incl. gTTS for native audio)
├── .streamlit/
│   └── config.toml                     # Streamlit theme configuration
├── README.md                           # Project overview, live links, findings & reproducibility
├── ANNOTATION_CODEBOOK.md              # Coding protocol and Level 1 / 2 / 3 separation rules
├── DATA_PROVENANCE.md                  # 3-tier provenance audit and coverage-gap documentation
├── CITATIONS.bib                       # BibTeX bibliography
├── LICENSE                             # MIT (code) + CC-BY-4.0 (curated data)
├── docs/
│   ├── SOMINGUA_LING5006_Final_Report.pdf
│   ├── SOMINGUA_LING5006_Final_Report.docx
│   └── SOMINGUA_LING5006_Presentation.pptx
├── src/
│   ├── agent.py                        # 3-condition ablation & zero-credit deterministic agent
│   ├── retrieval_tools.py              # 11 deterministic retrieval tools
│   ├── kg_views.py                     # 3-ring Knowledge Graph & 4-part Atlas builders
│   ├── extra_graphs.py                 # Literary, intra-national & intra-family graph views
│   ├── zh_orthography.py               # Traditional/Simplified Mandarin orthography normalizer
│   └── evaluate.py                     # Benchmark evaluation runner
├── skills/
│   ├── three_level_separation/SKILL.md
│   ├── diachronic_source_grounding/SKILL.md
│   └── missing_data_abstention/SKILL.md
├── tools/
│   └── validate_somingua_output.py     # Post-generation citation, 3-level & abstention validator
├── tests/
│   └── test_somingua.py                # Unit test suite (6/6 passing)
├── scripts/                            # Reproducible data extraction, analysis & plotting scripts
├── data/                               # Tier 1 (CLICS4, ABVD, Concepticon), Tier 2 & Tier 3 data
├── eval_outputs/                       # Knowledge Graph (GraphML/JSON) & benchmark outputs
├── figures/                            # 18 publication PNG figures + anatomy plate & bg mural
└── memory/
    └── episodic_memory.json            # Agent session memory store
```

## 5. Quickstart & Local Reproducibility

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run unit test suite (6/6 passing)
python3 -m unittest discover -s tests -v

# 3. Launch the 6-tab web app locally
streamlit run app.py

# 4. Run offline deterministic verification on the 60-item held-out benchmark
python3 scripts/run_extrinsic_ablation.py --provider offline --split test
```
