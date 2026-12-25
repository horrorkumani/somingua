#!/usr/bin/env python3
"""
Extract all project-relevant Concepticon concepts & ontological relations for SOMINGUA
and append SPLEEN (Concepticon ID 1744) to CLICS4 anatomical extractions.

Project-relevant Concepticon semantic fields:
  - The body (342)
  - Emotions and values (194)
  - Cognition (116)
  - Sense perception (120)
  - Religion and belief (64; includes SOUL, SPIRIT, etc.)
"""

import csv
import io
import json
import zipfile
from collections import Counter
from pathlib import Path

csv.field_size_limit(10**7)

INTERMEDIATE = Path("/working_dir/c_9b90c1decff1b968/artifacts/file_generation/ttl=63d/intermediate")
DATA_DIR = INTERMEDIATE / "somingua" / "data"
CONCEPTICON_DIR = INTERMEDIATE / "concepticon_raw"
CLICS4_ZIP = INTERMEDIATE / "clics4_raw" / "clics4-v1.0.zip"
ABVD_RAW = INTERMEDIATE / "abvd_raw"

PROJECT_FIELDS = {
    "The body",
    "Emotions and values",
    "Cognition",
    "Sense perception",
    "Religion and belief",
}

CORE_5_IDS = {"1256", "1223", "1224", "819", "1251"}  # HEAD, HEART, LIVER, STOMACH, BELLY
EXTENDED_ORGAN_IDS = {
    "1583",  # BRAIN
    "688",   # LUNG
    "489",   # KIDNEY
    "3372",  # GALL BLADDER
    "1744",  # SPLEEN
    "1780",  # BILE
    "1334",  # GUTS
    "1991",  # INTESTINES
    "1592",  # CHEST
    "946",   # BLOOD
}
MIND_SOUL_EMOTION_ANCHOR_IDS = {
    "1562",  # MIND
    "811",   # SOUL
    "82",    # ANGER
    "3049",  # COURAGE
    "1668",  # GRIEF
    "699",   # SAD
    "1162",  # INTENTION
    "2271",  # THINK
    "2975",  # THOUGHT
    "1961",  # FEAR (FRIGHT)
    "1930",  # LOVE
    "1342",  # SHAME
}

TARGET_CLICS4_ANATOMICAL_IDS = {
    "1256",  # HEAD
    "1223",  # HEART
    "1224",  # LIVER
    "819",   # STOMACH
    "1251",  # BELLY
    "1583",  # BRAIN
    "688",   # LUNG
    "489",   # KIDNEY
    "1744",  # SPLEEN (newly added!)
    "1780",  # BILE
    "1334",  # GUTS
    "1991",  # INTESTINES
    "1592",  # CHEST
    "1562",  # MIND
    "811",   # SOUL
}


def read_nested_csv_from_zip(outer_zip: zipfile.ZipFile, inner_zip_path: str):
    with outer_zip.open(inner_zip_path) as zf:
        with zipfile.ZipFile(io.BytesIO(zf.read())) as inner:
            csv_name = inner.namelist()[0]
            with inner.open(csv_name) as cf:
                return list(csv.DictReader(io.TextIOWrapper(cf, encoding="utf-8")))


def main():
    # 1. Load Concepticon concepts & relations
    with open(CONCEPTICON_DIR / "concepticon.tsv", encoding="utf-8") as f:
        concepticon_rows = list(csv.DictReader(f, delimiter="\t"))
    c_by_id = {r["ID"]: r for r in concepticon_rows}

    with open(CONCEPTICON_DIR / "conceptrelations.tsv", encoding="utf-8") as f:
        relation_rows = list(csv.DictReader(f, delimiter="\t"))

    # 2. Load CLICS4 concepts, languages, forms, colexifications
    with zipfile.ZipFile(CLICS4_ZIP) as z:
        clics_concepts = read_nested_csv_from_zip(z, "clics-clics4-4b8ae9b/cldf/concepts.csv.zip")
        clics_colex = read_nested_csv_from_zip(z, "clics-clics4-4b8ae9b/cldf/colexifications.csv.zip")
        with z.open("clics-clics4-4b8ae9b/cldf/languages.csv") as lf:
            clics_langs = {
                r["ID"]: r for r in csv.DictReader(io.TextIOWrapper(lf, encoding="utf-8"))
            }
        # Stream forms.csv.zip to extract SPLEEN (1744) rows
        spleen_forms = []
        with z.open("clics-clics4-4b8ae9b/cldf/forms.csv.zip") as fzf:
            with zipfile.ZipFile(io.BytesIO(fzf.read())) as inner:
                csv_name = inner.namelist()[0]
                with inner.open(csv_name) as ff:
                    freader = csv.DictReader(io.TextIOWrapper(ff, encoding="utf-8"))
                    clics_param_to_cid = {c["ID"]: (c["Concepticon_ID"], c["Concepticon_Gloss"]) for c in clics_concepts}
                    for row in freader:
                        cid, gloss = clics_param_to_cid.get(row["Parameter_ID"], ("", ""))
                        if cid == "1744":
                            spleen_forms.append((row, cid, gloss))

    clics_by_cid = {c["Concepticon_ID"]: c for c in clics_concepts if c.get("Concepticon_ID")}
    clics_gloss_to_cid = {c["Concepticon_Gloss"]: c["Concepticon_ID"] for c in clics_concepts if c.get("Concepticon_Gloss")}

    # Check ABVD concepts present
    abvd_cids = set()
    abvd_params = ABVD_RAW / "parameters.csv"
    if abvd_params.exists():
        with open(abvd_params, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("Concepticon_ID"):
                    abvd_cids.add(r["Concepticon_ID"])
    else:
        # fallback to existing abvd_anatomical_forms.csv
        with open(DATA_DIR / "abvd_anatomical_forms.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("Concepticon_ID"):
                    abvd_cids.add(r["Concepticon_ID"])

    # 3. Build concepticon_project_concepts.csv
    project_concepts = []
    project_ids = set()
    for r in concepticon_rows:
        if r["SEMANTICFIELD"] in PROJECT_FIELDS:
            cid = r["ID"]
            project_ids.add(cid)
            cc = clics_by_cid.get(cid)
            if cid in CORE_5_IDS:
                tier = "core_5_organ"
            elif cid in EXTENDED_ORGAN_IDS:
                tier = "extended_organ"
            elif cid in MIND_SOUL_EMOTION_ANCHOR_IDS:
                tier = "key_embodied_target"
            else:
                tier = "project_semantic_field"

            project_concepts.append({
                "Concepticon_ID": cid,
                "Gloss": r["GLOSS"],
                "Semantic_Field": r["SEMANTICFIELD"],
                "Ontological_Category": r["ONTOLOGICAL_CATEGORY"],
                "Definition": r["DEFINITION"],
                "SOMINGUA_Tier": tier,
                "In_CLICS4": "yes" if cc else "no",
                "CLICS4_Form_Count": cc["Form_Count"] if cc else "0",
                "CLICS4_Language_Count": cc["Language_Count"] if cc else "0",
                "CLICS4_Family_Count": cc["Family_Count"] if cc else "0",
                "CLICS4_Community": cc["Community"] if cc else "",
                "In_ABVD": "yes" if cid in abvd_cids else "no",
            })

    concepts_out = DATA_DIR / "concepticon_project_concepts.csv"
    with open(concepts_out, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(project_concepts[0].keys()))
        writer.writeheader()
        writer.writerows(project_concepts)

    # 4. Build concepticon_project_relations.csv (any relation touching a project concept)
    project_rels = []
    for rel in relation_rows:
        sid, tid = rel["SOURCE"], rel["TARGET"]
        if sid in project_ids or tid in project_ids:
            sr = c_by_id.get(sid, {})
            tr = c_by_id.get(tid, {})
            project_rels.append({
                "Source_ID": sid,
                "Source_Gloss": sr.get("GLOSS", rel.get("SOURCE_GLOSS", "")),
                "Source_Field": sr.get("SEMANTICFIELD", ""),
                "Relation": rel["RELATION"],
                "Target_ID": tid,
                "Target_Gloss": tr.get("GLOSS", rel.get("TARGET_GLOSS", "")),
                "Target_Field": tr.get("SEMANTICFIELD", ""),
                "Both_In_Project_Scope": "yes" if (sid in project_ids and tid in project_ids) else "no",
            })

    rels_out = DATA_DIR / "concepticon_project_relations.csv"
    with open(rels_out, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(project_rels[0].keys()))
        writer.writeheader()
        writer.writerows(project_rels)

    # 5. Append SPLEEN (1744) to clics4_anatomical_forms.csv (deduplicated by Form_ID)
    forms_path = DATA_DIR / "clics4_anatomical_forms.csv"
    with open(forms_path, encoding="utf-8") as f:
        existing_forms = list(csv.DictReader(f))
        forms_fieldnames = list(existing_forms[0].keys())
    existing_form_ids = {r["Form_ID"] for r in existing_forms}

    target_glotto_map = {
        "stan1293": "English",
        "stan1290": "French",
        "mand1415": "Mandarin",
        "beij1234": "Mandarin",
        "viet1252": "Vietnamese",
        "nucl1301": "Turkish",
        "indo1316": "Indonesian",
        "amis1246": "Formosan_Amis",
    }

    added_spleen_forms = 0
    for row, cid, gloss in spleen_forms:
        if row["ID"] in existing_form_ids:
            continue
        lang = clics_langs.get(row["Language_ID"], {})
        glotto = lang.get("Glottocode", "")
        existing_forms.append({
            "Form_ID": row["ID"],
            "Language_ID": row["Language_ID"],
            "Language_Name": lang.get("Name", ""),
            "Target_Group": target_glotto_map.get(glotto, ""),
            "Glottocode": glotto,
            "Family": lang.get("Family", ""),
            "Macroarea": lang.get("Macroarea", ""),
            "Latitude": lang.get("Latitude", ""),
            "Longitude": lang.get("Longitude", ""),
            "Parameter_ID": row["Parameter_ID"],
            "Concepticon_ID": cid,
            "Concepticon_Gloss": gloss,
            "Form": row.get("Form", ""),
            "Segments": row.get("Segments", ""),
            "Source": row.get("Source", ""),
            "ConceptInSource": row.get("ConceptInSource", ""),
            "Loan": row.get("Loan", ""),
        })
        existing_form_ids.add(row["ID"])
        added_spleen_forms += 1

    with open(forms_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=forms_fieldnames)
        writer.writeheader()
        writer.writerows(existing_forms)

    # 6. Append SPLEEN colexifications to clics4_anatomical_colexifications.csv
    colex_path = DATA_DIR / "clics4_anatomical_colexifications.csv"
    with open(colex_path, encoding="utf-8") as f:
        existing_colex = list(csv.DictReader(f))
        colex_fieldnames = list(existing_colex[0].keys())
    existing_colex_ids = {r["Colex_ID"] for r in existing_colex}

    added_spleen_colex = 0
    for row in clics_colex:
        pair = row.get("ConceptA", "") + "/" + row.get("ConceptB", "")
        # Check column names dynamically
        ca = row.get("Concept_A") or row.get("ConceptA") or ""
        cb = row.get("Concept_B") or row.get("ConceptB") or ""
        if not ca and "Name" in row and "/" in row["Name"]:
            ca, cb = row["Name"].split("/", 1)
        if "SPLEEN" in (ca, cb) and row["ID"] not in existing_colex_ids:
            anchor = "SPLEEN"
            other = cb if ca == "SPLEEN" else ca
            existing_colex.append({
                "Colex_ID": row["ID"],
                "Pair": f"{ca}/{cb}",
                "Anchor_Concept": anchor,
                "Colexified_Concept": other,
                "Is_Core_5": "no",
                "Form_Count": row.get("Form_Count", "0"),
                "Variety_Count": row.get("Variety_Count", "0"),
                "Language_Count": row.get("Language_Count", "0"),
                "Family_Count": row.get("Family_Count", "0"),
                "Family_Weight": row.get("Family_Weight", "0"),
                "Language_Weight": row.get("Language_Weight", "0"),
            })
            existing_colex_ids.add(row["ID"])
            added_spleen_colex += 1

    # Re-sort colexifications by Language_Count descending
    existing_colex.sort(key=lambda r: int(r["Language_Count"] or 0), reverse=True)
    with open(colex_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=colex_fieldnames)
        writer.writeheader()
        writer.writerows(existing_colex)

    # 7. Update clics4_summary.json
    summary_path = DATA_DIR / "clics4_summary.json"
    with open(summary_path, encoding="utf-8") as f:
        clics_summary = json.load(f)

    by_param = Counter(r["Parameter_ID"] for r in existing_forms)
    unique_langs = {r["Glottocode"] for r in existing_forms if r.get("Glottocode")}
    unique_fams = {r["Family"] for r in existing_forms if r.get("Family")}

    clics_summary["anatomical_global_form_rows"] = len(existing_forms)
    clics_summary["anatomical_colexification_edges"] = len(existing_colex)
    clics_summary["unique_languages_in_anatomical_forms"] = len(unique_langs)
    clics_summary["unique_families_in_anatomical_forms"] = len(unique_fams)
    clics_summary["anatomical_counts_by_concept"] = dict(by_param.most_common())
    clics_summary["spleen_added"] = {
        "concepticon_id": "1744",
        "forms_added": added_spleen_forms,
        "colexification_edges_added": added_spleen_colex,
    }
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(clics_summary, f, ensure_ascii=False, indent=2)

    # 8. Write concepticon_summary.json
    by_field = Counter(r["Semantic_Field"] for r in project_concepts)
    in_clics_by_field = Counter(r["Semantic_Field"] for r in project_concepts if r["In_CLICS4"] == "yes")
    in_abvd_by_field = Counter(r["Semantic_Field"] for r in project_concepts if r["In_ABVD"] == "yes")

    concepticon_summary = {
        "source": "CLDF Concepticon (concepticon/concepticon-data)",
        "total_concepticon_concepts": len(concepticon_rows),
        "project_scope_semantic_fields": sorted(PROJECT_FIELDS),
        "project_scope_concepts_total": len(project_concepts),
        "project_scope_concepts_in_clics4": sum(in_clics_by_field.values()),
        "project_scope_concepts_in_abvd": sum(in_abvd_by_field.values()),
        "counts_by_semantic_field": {
            k: {
                "concepticon_total": by_field[k],
                "in_clics4": in_clics_by_field[k],
                "in_abvd": in_abvd_by_field[k],
            }
            for k in sorted(PROJECT_FIELDS)
        },
        "project_relations_total": len(project_rels),
        "project_relations_both_in_scope": sum(1 for r in project_rels if r["Both_In_Project_Scope"] == "yes"),
        "spleen_1744_in_clics4": {
            "forms_extracted": added_spleen_forms,
            "colexification_edges_extracted": added_spleen_colex,
        },
        "verified_missing_in_clics4_v1": [
            {"Concepticon_ID": "3372", "Gloss": "GALL BLADDER", "Note": "Present in Concepticon (The body); absent from CLICS4 v1.0 (BILE 1780 is present with 176 forms)."},
            {"Concepticon_ID": "3049", "Gloss": "COURAGE", "Note": "Present in Concepticon (Emotions and values); absent from CLICS4 v1.0."},
            {"Concepticon_ID": "2271", "Gloss": "THINK", "Note": "Present in Concepticon (Cognition); present in ABVD (1,421 forms); absent from CLICS4 v1.0."},
            {"Concepticon_ID": "2975", "Gloss": "THOUGHT", "Note": "Present in Concepticon (Cognition); absent from CLICS4 v1.0."},
        ],
    }
    with open(DATA_DIR / "concepticon_summary.json", "w", encoding="utf-8") as f:
        json.dump(concepticon_summary, f, ensure_ascii=False, indent=2)

    print(json.dumps(concepticon_summary, indent=2, ensure_ascii=False))
    print(f"\nUpdated CLICS4 anatomical forms total: {len(existing_forms)} (+{added_spleen_forms} SPLEEN)")
    print(f"Updated CLICS4 colexifications total: {len(existing_colex)} (+{added_spleen_colex} SPLEEN)")


if __name__ == "__main__":
    main()
