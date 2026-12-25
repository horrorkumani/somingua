# Skill: Three-Level Analytical Separation

## When to Use
Invoke on every SOMINGUA query involving body-part idioms, cross-linguistic comparisons, or questions about Traditional Chinese Medicine (TCM), cultural metaphors, or everyday emotion/cognition expressions.

## Procedure
1. Retrieve matching records from `curated_records` (90 entries) and—only when relevant to East Asian/TCM questions—from `tcm_reference` (11 Five *Zàng* + Six *Fǔ* entries).
2. Explicitly partition the answer into three labeled sections:
   - **Linguistic Level:** Lexical polysemy, colexification, conventional idioms, metaphor/metonymy in everyday language use.
   - **Cultural–Philosophical Level:** Documented conceptual models (Confucian–Buddhist *xīn/tâm*, Turco-Islamic/Sufi *gönül*, Malay-Islamic *hati*, Greco-Roman Four Humors, Cartesian dualism) grounded in primary texts or Cultural Linguistics scholarship.
   - **Traditional Medical Level (TCM):** Doctrinal *Zàng–Fǔ* mappings from *Huangdi Neijing Suwen* (Ch. 5, 8, 23), reported strictly in its own section.
3. Explicitly note **divergences** whenever everyday usage does not follow TCM (e.g., Mandarin *發脾氣* = anger vs. TCM Spleen = pensiveness; Vietnamese *Truyện Kiều* `lòng` 122× vs. anatomical `tim` 0×; Indonesian `hati` = liver as primary seat of love/conscience; Turkish `ciğer` = grief/endearment).

## Pitfalls
- **TCM Over-Generalization:** Never claim that Indonesian `hati`, Turkish `ciğer`/`ödü patlamak`, French `bile`/`rate`, or English `lily-livered`/`spleen` derive from TCM.
- **Everyday-Medical Conflation:** Never treat a colloquial Mandarin or Vietnamese idiom (e.g., *肝火*, *nóng gan*, *đứt ruột*) as proof that modern speakers hold clinical TCM beliefs without checking MoEDict / literary divergence.
- **Unanchored Cultural Stereotypes:** Never explain a figurative expression with generic "Eastern vs. Western" clichés; cite the specific tradition or primary text.

## Verification
- Confirm all three levels are clearly distinguished (or state explicitly that the Medical/TCM level is not applicable for non-Sinospheric languages).
- Run `tools/validate_somingua_output.py` to confirm zero TCM-conflation violations and valid `record_id` citations.
