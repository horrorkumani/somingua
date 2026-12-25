# Skill: Diachronic & Primary-Source Grounding

## When to Use
Invoke when answering historical, literary, dictionary, or cross-linguistic attestation questions across Vietnamese, Mandarin, English, French, Turkish, and Indonesian.

## Procedure
1. Call `query_classic_corpus()` and `query_moedict()` (for Mandarin) alongside `query_anatomical_concept()` to retrieve verbatim primary-text lines and dictionary quotes.
2. Anchor every empirical claim to an exact retrieved identifier or primary source:
   - Curated records: cite exact `record_id` (e.g., `VIE_INTESTINES_01`, `CMN_SPLEEN_01`, `IND_LIVER_02`).
   - TCM canon: cite exact `tcm_id` and *Huangdi Neijing Suwen* chapter (e.g., `TCM_02`, *Suwen* Ch. 5/8).
   - Primary corpora: cite author, work, period, and verbatim excerpt (e.g., *Truyện Kiều* ~1815, ATILF/TLFi ca. 1050, MoEDict API, Shakespeare *Macbeth* 1606, Yunus Emre ~1300, Raja Ali Haji *Gurindam Dua Belas* 1847).
3. Distinguish **diachronic recession** (e.g., English *liver* as Renaissance seat of passion in Shakespeare vs. modern fossilized *lily-livered*) from **continuous productivity** (e.g., Indonesian *hati* from 1847 *Gurindam Dua Belas* to modern KBBI).

## Pitfalls
- **Unverified Quotations:** Never quote a poem, play, or dictionary definition from parametric memory if it is not present in retrieved tool output.
- **Invented Record IDs:** Never cite a `record_id` or `tcm_id` that was not returned by a retrieval tool.

## Verification
- Verify every cited `record_id` and `tcm_id` exists in `data/curated_records.json` or `data/tcm_reference.json` via `tools/validate_somingua_output.py`.
