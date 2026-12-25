# Skill: Missing-Data Abstention & Coverage-Gap Honesty

## When to Use
Invoke whenever:
- A retrieved record has `missing_data_flag = true` or `historical_evidence = "missing"`.
- A user asks for a diachronic first-attestation date, etymology, or corpus frequency not present in `historical_attestations.csv`, `classic_corpus_attestations.csv`, `moedict_mandarin_idioms.json`, or `curated_records.json`.
- A user queries a Concepticon concept verified absent from CLICS⁴ v1.0 (`GALL BLADDER` 3372, `COURAGE` 3049, `THINK` 2271, `THOUGHT` 2975) or an anatomical boundary control (`ginjal`, `limpa`, `böbrek`, `lá lách`).

## Procedure
1. Check `missing_data_flag` on every retrieved record and `clics4_coverage_gap_notes` from `query_concepticon()`.
2. When historical or typological evidence is absent, explicitly state: **"Missing evidence in the current SOMINGUA dataset"** (or name the exact database coverage boundary, e.g., *"`GALL BLADDER` (Concepticon 3372) is absent from CLICS⁴ v1.0; `BILE` (1780, 176 forms) is the closest attested concept"*).
3. For anatomical controls (e.g., Indonesian `ginjal` kidney, Turkish `böbrek`), state clearly that no everyday emotion/cognition extension is attested in the dataset rather than inventing a figurative meaning.

## Pitfalls
- **Fabricated Centuries/Dates:** Never guess a century (e.g., "attested since the 14th century") when `historical_evidence` is `"missing"`.
- **Silent Substitution:** Never silently substitute `BILE` counts as `GALL BLADDER` counts or `HEART` counts as `LIVER` counts without explicitly disclosing the boundary.
- **Overclaiming Universals:** Never claim "all languages" share a metaphor when CLICS⁴ shows macroarea skew ($\chi^2 = 244.03, p = 3.68 \times 10^{-33}$).

## Verification
- Confirm every `missing_data_flag = true` record triggers an explicit missing-evidence disclosure in the final response.
- Run `tools/validate_somingua_output.py` to verify abstention compliance.
