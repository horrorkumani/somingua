# SOMINGUA Data Provenance & Three-Tier Architecture

To prevent conflating large-scale background typological indices with hand-curated linguistic records, SOMINGUA strictly separates its data into **three distinct, transparent tiers**.

---

## Tier 1 — Global Quantitative Typological Index (Background Baseline)
Used for macroarea independence testing ($\chi^2$), family enrichment/depletion (Fisher's exact tests), and intra-national/intra-family contrasts (India, Taiwan, Vietnam, Indonesia).

| File | Source & License | Verified Size | Scope |
| :--- | :--- | :---: | :--- |
| `data/clics4_anatomical_forms.csv` | CLICS⁴ v1.0 (Tjuka et al., 2026; DOI `10.5281/zenodo.19608447`, CC-BY-4.0) | **23,083 rows** | 15 anatomical/mind concepts (incl. `SPLEEN` 1744) across 2,157+ languages & 253 families |
| `data/clics4_target_languages_forms.csv` | CLICS⁴ v1.0 (CC-BY-4.0) | **15,940 rows** | Full concept lexicons for Mandarin, English, Vietnamese, French, Turkish, Indonesian, Amis |
| `data/clics4_anatomical_colexifications.csv` | CLICS⁴ v1.0 (CC-BY-4.0) | **1,145 edges** | Global colexification edges involving the 15 anatomical/mind anchors |
| `data/abvd_anatomical_forms.csv` | Austronesian Basic Vocabulary Database (`lexibank/abvd`, CC-BY-4.0) | **14,308 rows** | 1,970 Austronesian varieties (incl. **763 Formosan rows / 80 varieties** & 147 Indonesian/Malay rows) |
| `data/concepticon_project_concepts.csv` | CLDF Concepticon (`concepticon/concepticon-data`, CC-BY-4.0) | **836 concepts** | All Concepticon concepts across 5 embodied/semantic fields (*The body*, *Emotions & values*, *Sense perception*, *Cognition*, *Religion & belief*), cross-linked to CLICS⁴ (386) & ABVD (70) |
| `data/concepticon_project_relations.csv` | CLDF Concepticon (`conceptrelations.tsv`, CC-BY-4.0) | **264 edges** | Ontological relations (`partof`, `narrower`, `instanceof`, `similar`, `antonymof`, etc.) |

**Verified Coverage Gaps in CLICS⁴ v1.0 (logged in `data/concepticon_summary.json`):** `GALL BLADDER` (Concepticon 3372; `BILE` 1780 is present with 176 forms), `COURAGE` (3049), `THINK` (2271; present in ABVD with 1,421 forms), and `THOUGHT` (2975).

---

## Tier 2 — Verbatim Primary Literary & Dictionary Attestation Corpus (753 Records)
Bridges global typology and curated 3-layer analysis with verifiable primary quotes, frequency counts, and first-attestation dates across all 6 deep-dive languages.

| File | Primary Sources | Verified Size |
| :--- | :--- | :---: |
| `data/classic_corpus_attestations.csv` | Project Gutenberg (Shakespeare 5 plays, O. Henry 3 collections), Chinese/Vietnamese/Turkish/Indonesian/French Wikisource (*Truyện Kiều*, *Hịch tướng sĩ*, *Bình Ngô đại cáo*, *Chinh phụ ngâm*, *Văn tế nghĩa sĩ Cần Giuộc*, Nguyễn Trãi, Hồ Xuân Hương, Tang–Song poets, *Mencius*, *Zhuangzi*, *Hongloumeng*, *Huangdi Neijing Suwen*, Hugo, La Fontaine, Molière, Yunus Emre, Fuzûlî, Raja Ali Haji *Gurindam Dua Belas*) | **662 verbatim rows** (Mandarin 255, English 142, Vietnamese 122, Turkish 60, French 57, Indonesian 26) |
| `data/moedict_mandarin_idioms.json` | Taiwan Ministry of Education Revised Mandarin Dictionary API (`https://www.moedict.tw/uni/<term>`) | **50 entries** (24 with classical quotes; 7 explicitly TCM-marked) |
| `data/historical_attestations.csv` | ATILF/CNRTL TLFi (`https://www.cnrtl.fr/definition/`), MoEDict classical quotes, *Truyện Kiều* (2,605 parsed lines), Shakespeare, Yunus Emre, Raja Ali Haji | **41 dated attestations** |

---

## Tier 3 — Curated Three-Layer Semantic Atlas & TCM Reference Table
Hand-coded under `ANNOTATION_CODEBOOK.md` for structured comparison, Knowledge Graph construction, and retrieval-grounded agent evaluation.

| File | Verified Size | Coverage |
| :--- | :---: | :--- |
| `data/curated_records.json` & `.csv` | **90 entries** | Balanced **15 per language** × 6 languages across **11 anatomical anchors** (`HEAD`, `HEART`, `LIVER`, `STOMACH`, `BELLY`, `BRAIN`, `LUNG`, `KIDNEY`, `GALLBLADDER`, `SPLEEN`, `INTESTINES`); 38 with verified diachronic evidence, 52 explicitly flagged `missing_data_flag: true` |
| `data/tcm_reference.json` | **11 entries** | Complete TCM Five *Zàng* (心, 肝, 脾, 肺, 腎) + Six *Fǔ* (胃, 膽, 小腸, 大腸, 膀胱, 三焦) grounded in *Huangdi Neijing Suwen* (Ch. 5, 8, 23) |
