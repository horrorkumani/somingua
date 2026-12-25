# SOMINGUA Annotation Codebook (v1.0)

This codebook defines the operational decision rules used to classify embodied and visceral expressions in `data/curated_records.json` / `curated_records.csv` across Vietnamese, Mandarin, English, French, Turkish, and Indonesian.

## 1. Strict Three-Level Analytical Separation

Every record is assigned one primary `analytical_level` and evaluated explicitly for cross-layer overlap (`tcm_overlap_note` and `cultural_philosophical_tradition`):

| Level | Operational Definition | Inclusion Criteria | Boundary Rule |
| :--- | :--- | :--- | :--- |
| **`linguistic`** | Conventionalized lexical polysemy, colexification, idiom, metaphor, or metonymy in everyday language use. | Attested in standard dictionaries (MoEDict, ATILF/TLFi, KBBI, TDK, Hoàng Phê) or everyday/literary corpora; does not require specialized religious, philosophical, or medical doctrine to interpret. | Even if an organ historically had a humoral or TCM link, code as `linguistic` if everyday speakers use it as a conventional idiom without invoking doctrine (e.g., English *lose one's head*, Mandarin *胃口*, French *avoir des tripes*). |
| **`cultural`** | Community-specific conceptualizations anchored in explicit cultural, religious, philosophical, or folk-humoral models. | Directly linked to a documented conceptual tradition (e.g., Confucian–Buddhist *xīn/tâm*, Anatolian Sufi *gönül*, Malay-Islamic *hati*, Galenic Four Humors *bile/spleen*, or classical literary paradigms) grounded in Cultural Linguistics (Sharifian et al., 2008; Yu, 2009; Siahaan, 2008; Kraska-Szlenk, 2019). | Must cite either a primary literary/philosophical text or published Cultural Linguistics scholarship. Never use "cultural" as a catch-all label for unverified stereotypes. |
| **`medical`** | Doctrinal or clinical organ-function/emotion mappings inside a codified traditional medical system (specifically TCM *Zàng–Fǔ* in *Huangdi Neijing Suwen*). | Explicitly grounded in *Huangdi Neijing Suwen* (Ch. 5, 8, 23) or tagged as TCM in Taiwan MoEDict (e.g., *腎虛* `shènxū`, Five *Zàng* + Six *Fǔ* table in `data/tcm_reference.json`). | **Never conflate with everyday usage.** Always compare against everyday literary/dictionary frequencies (RQ3) and record divergences (e.g., Mandarin *發脾氣* = anger vs. TCM Spleen = pensiveness). |

## 2. Semantic Domains & Controls
- **Target figurative domains:** `emotion`, `cognition`, `intention`, `personality`, `social_trust`, `social_status`, `sense_perception`, `speech_intensity`, `strength_resilience`, `somatic_fatigue`.
- **Anatomical boundary controls (`anatomical_control`):** Organs that remain strictly anatomical/medical with zero attested everyday emotion/cognition extension in a given language (e.g., Indonesian `ginjal` kidney, `limpa` spleen; Turkish `böbrek`; Vietnamese `lá lách`/`tỳ`). Controls prevent confirmation bias and test agent abstention.

## 3. Historical Evidence & Honest Missing-Data Policy (`missing_data_flag`)
- Set `missing_data_flag = false` **only** when a verbatim quote, corpus count, or dated first attestation is directly retrieved from a primary text or authoritative historical dictionary (ATILF/CNRTL TLFi, Taiwan MoEDict classical citations, Wikisource, Project Gutenberg).
- Set `missing_data_flag = true` and `historical_evidence = "missing"` whenever an exact diachronic first attestation is not verified in the retrieved primary sources. **Never fabricate dates, etymologies, or quotes.**

## 4. Reliability Protocol (Solo-Authored Study)
- **Course Milestone (Dec 2026):** Single-author coding anchored to external primary sources (MoEDict, ATILF/TLFi, CLICS⁴, ABVD, *Huangdi Neijing*, and verbatim literary corpora).
- **Planned Reliability Verification:** Blind intra-annotator reliability check: randomly sample 20% of curated records ($n = 18$), strip all `analytical_level` and `semantic_domain` labels, re-code blind after a 14-day interval, and report **intra-annotator Cohen's $\kappa$** alongside an automated LLM-codebook disagreement audit (transparently disclosed as a computational consistency check, never as a human annotator).
