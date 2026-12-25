#!/usr/bin/env python3
"""
Interactive Visualization Builders for SOMINGUA (索明語):
1. build_interactive_kg_html: Multi-Part Deep Neuro-Symbolic Atlas divided into 4 clear,
   spacious interactive views (zero stacked/cramped layouts):
     - Part 1: Organ-Centric Radial Constellation (Organ + TCM hub -> 6 Language Philosophies -> Idioms)
     - Part 2: TCM x Cultural Philosophy Dialogue Matrix (6 TCM Organs x 6 Philosophical Traditions)
     - Part 3: 3-Scale Comparative Typology Atlas (Intra-National, Intra-Family, Global/Cross-Family
       powered by CLICS4, ABVD, Concepticon, Truyen Kieu, MoEDict, and Historical/Literary Corpora)
     - Part 4: Full Expression & Corpus Explorer (All 90 Curated Idioms + Historical + MoEDict)
2. build_literature_kg_html: Editorial SVG Sankey-Ribbon Literary Constellation Atlas
   grouping canonical authors across 6 languages with proportional Bezier ribbons
   and a slidable Bilingual Literary Reading Room drawer.
3. build_body_map_html: Clickable Hoa & Moc SVG Anatomical Body Atlas.
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any
from src.zh_orthography import trace_primary_source

MOC = "#2D5A3D"
MOC_LIGHT = "#52796F"
HOA = "#8B2635"
HOA_WARM = "#B85D3B"
GOLD = "#C48B28"
PARCHMENT = "#F6F2EB"
PARCHMENT_CARD = "#FCF9F4"
INK = "#1C2420"
SLATE = "#4A5D6A"
AUTHOR_PLUM = "#6B3FA0"

LANGUAGE_COLORS = {
    "Vietnamese": "#8B2635",
    "Mandarin": "#C48B28",
    "English": "#355C7D",
    "French": "#6D466B",
    "Turkish": "#B85D3B",
    "Indonesian": "#2D5A3D",
}

LANGUAGE_CODES = {
    "Vietnamese": "VI",
    "Mandarin": "ZH",
    "English": "EN",
    "French": "FR",
    "Turkish": "TR",
    "Indonesian": "ID",
}

LANGUAGE_FAMILY_MAP = {
    "Vietnamese": "Austroasiatic",
    "Mandarin": "Sino-Tibetan",
    "English": "Indo-European",
    "French": "Indo-European",
    "Turkish": "Turkic",
    "Indonesian": "Austronesian",
}

LANGUAGE_HUMANITIES_LEVEL2 = {
    "Vietnamese": {
        "archaeological": "Dong Son bronze culture and early Chu Nom stelae/epigraphy preserve native Vietic visceral vocabulary alongside later Sino-Vietnamese temple inscriptions.",
        "anthropological": "Mainland Southeast Asian relational personhood anchors moral interiority in native long (inner cavity), bung (belly = character), and ruot (intestines = kinship grief).",
        "historical": "Millennium-long contact layered Sino-Vietnamese tam (心) and can/gan (肝) over a resilient Austroasiatic lexical core; in 19th-c. Truyen Kieu, native long appears 122 times vs. 0 for anatomical tim.",
        "geographical": "Crossroads of Mainland Southeast Asia (43 varieties across 5 families in CLICS4), bridging Austroasiatic, Tai-Kadai, Austronesian, Hmong-Mien, and Sinitic areal patterns.",
        "philosophical": "Tam giao (Confucian-Buddhist-Daoist synthesis) fused moral cultivation (tam/thien can) with folk ethics of long and bung.",
    },
    "Mandarin": {
        "archaeological": "Shang oracle-bone (甲骨文) and Zhou bronze graphs already depict the anatomical heart (心) as the central vessel of thought, will, and emotion.",
        "anthropological": "Holistic heart-mind (心, xin) cosmology contrasts with Cartesian mind-body dualism, treating cognition and affect as unified embodied states.",
        "historical": "Pre-Qin philosophical usage (Mencius, 4th-3rd c. BCE) predates and remains largely independent of later clinical TCM; 86% of audited MoEDict idioms carry no TCM label.",
        "geographical": "Core Sinosphere (Sino-Tibetan / Sinitic), whose literary vocabulary diffused into Vietnamese, Korean, and Japanese without erasing native organ seats.",
        "philosophical": "Confucian moral psychology (Mencius 6A:15: 心之官則思) and Daoist inner-cultivation traditions shape classical idioms independently of medical Five-Phase physiology.",
    },
    "English": {
        "archaeological": "Old English runic/manuscript records and Greco-Roman anatomical votives document early Mediterranean and Germanic traditions of breast/heart (heorte, breost) interiority.",
        "anthropological": "Modern Western folk psychology bifurcates rational head/brain from emotional heart while retaining gut and stomach for visceral instinct and resilience.",
        "historical": "Early Modern English (Shakespeare, 1605-1606) preserved Greek-Galenic four-humor idioms (lily-livered, vent one's spleen) before Enlightenment biomedical shifts.",
        "geographical": "Northwestern European Indo-European (West Germanic) sphere shaped by classical Greco-Latin medical and Christian textual transmission.",
        "philosophical": "Aristotelian-Galenic humoralism gave way to Cartesian mind-body dualism (17th c.) and Enlightenment rationalism elevating head/brain over viscera.",
    },
    "French": {
        "archaeological": "Gallo-Roman inscriptions and medieval French illuminated manuscripts trace the transition from Latin cor/iecur humoral vocabulary to vernacular coeur and bile.",
        "anthropological": "French cultural semantics pairs expressive coeur (sincerity, passion, courage) with pragmatic tete (reason) and earthy ventre/tripes (visceral courage).",
        "historical": "ATILF/TLFi primary attestations track medieval humoral bile and foie expressions through 17th-century moraliste prose into modern figurative idioms.",
        "geographical": "Western Mediterranean / Romance Indo-European hub linking Latin antiquity with pan-European intellectual movements.",
        "philosophical": "Descartes (Les Passions de l'ame, 1649) and Pascal (Pensees, 1670: 'Le coeur a ses raisons...') crystallized the tension between rational intellect and affective heart.",
    },
    "Turkish": {
        "archaeological": "Old Turkic Orkhon inscriptions and Seljuk/Anatolian architectural epigraphy attest early Turkic visceral and spiritual terms across the Eurasian steppe.",
        "anthropological": "Anatolian relational aesthetics distinguishes transcendent spiritual heart (gonul) from intense familial/visceral love and anguish located in ciger (liver/lungs).",
        "historical": "Migration from Central Asia into Anatolia layered Perso-Arabic kalp and Sufi metaphysics onto native Turkic yurek, bagir, and ciger.",
        "geographical": "Transcontinental Eurasian bridge (Oghuz Turkic) linking Central Asian steppe heritage, Persianate aesthetics, and Mediterranean worlds.",
        "philosophical": "Anatolian Sufism (Yunus Emre, ~1300 CE) elevated gonul as the sacred mirror of divine love, compassion, and ethical humility.",
    },
    "Indonesian": {
        "archaeological": "Srivijaya stone inscriptions and classical Jawi Malay manuscripts document deep Austronesian *qatey ('liver') semantics across Maritime Southeast Asia.",
        "anthropological": "Pan-Austronesian hepatocentrism treats hati (liver) as the primary seat of emotion (sakit hati), conscience (hati nurani), and moral sincerity (tulus hati).",
        "historical": "ABVD homeland comparison shows Formosan languages in Taiwan preserve 10-15 cognate sets per organ vs. 1-3 in Malay/Indonesian, reflecting rapid Malayo-Polynesian dispersal plus Islamic/Arabic lexical contact (nurani).",
        "geographical": "Maritime Austronesian archipelago (stretching from Taiwan to Island Southeast Asia and Oceania), statistically enriched for INTESTINES/BELLY (OR = 3.502) and depleted for STOMACH/BELLY (OR = 0.078).",
        "philosophical": "Classical Malay adab moral philosophy (Raja Ali Haji's Gurindam Dua Belas, 1847) frames governance of the hati (liver) as the foundation of ethical life.",
    },
}

CONCEPTICON_IDS = {
    "HEART": "1223",
    "LIVER": "1224",
    "HEAD": "1256",
    "BELLY": "1247",
    "STOMACH": "1246",
    "BRAIN": "1255",
    "INTESTINES": "1248",
    "GALLBLADDER": "1593",
    "LUNG": "1225",
    "KIDNEY": "1226",
    "SPLEEN": "1609",
}

CULTURAL_SHORT_LABELS = {
    "Vietnamese": "Vietic Visceral + Tam Giáo",
    "Mandarin": "Confucian / Daoist 心 (Heart-Mind)",
    "English": "Galenic Humorism & Dualism",
    "French": "Moraliste & Pascalian Cœur",
    "Turkish": "Anatolian Sufi Gönül",
    "Indonesian": "Austronesian Hepatocentrism & Adab",
}

# Explicit philosophical bridge commentary linking TCM Suwen doctrines to each language's philosophy
TCM_PHILOSOPHY_BRIDGES: dict[tuple[str, str], dict[str, str]] = {
    ("HEART", "Vietnamese"): {
        "status": "Layered",
        "tag": "Tam Giáo + Native Lòng",
        "bridge": "Vietnamese layers Confucian-Buddhist tâm (心, moral mind) over a native Austroasiatic core (lòng, inner cavity). Unlike clinical TCM Heart-Joy (心藏神/喜), Truyện Kiều uses lòng 122 times and tâm 16 times while anatomical tim appears 0 times.",
    },
    ("HEART", "Mandarin"): {
        "status": "Convergent",
        "tag": "Pre-Qin 心之官則思",
        "bridge": "Confucian moral psychology (Mencius 6A:15) and Daoist inner cultivation both treat 心 (xīn) as the unified seat of cognition and affect, converging with TCM Suwen's sovereign Heart (心藏神), yet everyday MoEDict idioms remain 86% non-TCM.",
    },
    ("HEART", "English"): {
        "status": "Divergent",
        "tag": "Cartesian Dualism",
        "bridge": "Post-Cartesian English splits rational Head/Brain from emotional Heart, contrasting sharply with TCM's holistic Heart-Mind (心) where thinking and consciousness reside in the Heart rather than the Brain.",
    },
    ("HEART", "French"): {
        "status": "Divergent",
        "tag": "Pascalian Cœur vs Raison",
        "bridge": "Pascal ('Le cœur a ses raisons') and Descartes (Les Passions de l'âme) frame cœur as moral intuition and sincerity distinct from analytical tête, differing structurally from TCM Five-Phase Heart-Fire cosmology.",
    },
    ("HEART", "Turkish"): {
        "status": "Independent",
        "tag": "Sufi Gönül Mirror",
        "bridge": "Anatolian Sufism (Yunus Emre) elevates gönül as the sacred mirror of divine love and compassion, layered with Perso-Arabic kalp and native yürek. It parallels TCM's spiritual Heart only by broad human metaphor, with independent Islamic-Turkic roots.",
    },
    ("HEART", "Indonesian"): {
        "status": "Divergent",
        "tag": "Hepatocentric Split",
        "bridge": "In Austronesian Malay-Indonesian, jantung (anatomical heart) plays a secondary figurative role (jantung hati, beloved) because the emotional and moral throne belongs to hati (liver), inverting TCM's Heart-sovereign hierarchy.",
    },
    ("LIVER", "Vietnamese"): {
        "status": "Layered",
        "tag": "Courage (Gan Dạ) vs Anger",
        "bridge": "Vietnamese gan (liver) primarily signifies courage and resilience (gan dạ, to gan), diverging from TCM Suwen's Liver-Anger (肝主怒) and aligning more closely with Southeast Asian visceral fortitude.",
    },
    ("LIVER", "Mandarin"): {
        "status": "Partial",
        "tag": "肝膽 Loyalty & 肝火 Anger",
        "bridge": "Mandarin preserves both clinical TCM Liver-Fire/Anger (動肝火) and classical literary Liver-Gallbladder loyalty/courage (肝膽相照), showing that literary idioms exceed medical Five-Phase rules.",
    },
    ("LIVER", "English"): {
        "status": "Divergent",
        "tag": "Galenic Lily-Livered",
        "bridge": "Early Modern English (Shakespeare's 'lily-livered boy') inherited Greek-Galenic humoral theory linking a bloodless liver to cowardice, independent of TCM Wood-Element Liver-Anger doctrine.",
    },
    ("LIVER", "French"): {
        "status": "Divergent",
        "tag": "Humoral Foie & Fear",
        "bridge": "French 'avoir les foies' (to be terrified) reflects European humoral traditions of hepatic blood and courage rather than TCM's Liver-Anger (肝怒) axis.",
    },
    ("LIVER", "Turkish"): {
        "status": "Divergent",
        "tag": "Ciğer Deep Kinship Love",
        "bridge": "Turkish ciğer (liver/lungs, 'ciğerim', 'ciğerparem') expresses the deepest parental grief and tender affection, standing in direct contrast to TCM's Liver-Anger mapping.",
    },
    ("LIVER", "Indonesian"): {
        "status": "Divergent",
        "tag": "Malay Adab Hati Throne",
        "bridge": "Pan-Austronesian hepatocentrism (*qatey) and Raja Ali Haji's Malay adab philosophy place grief (sakit hati), conscience (hati nurani), and virtue in the liver. Treating sakit hati as TCM Liver-Anger is a classic hallucination trap.",
    },
    ("SPLEEN", "Vietnamese"): {
        "status": "Independent",
        "tag": "Anatomical Boundary",
        "bridge": "Vietnamese everyday emotion rarely uses anatomical tỳ/lá lách (spleen), reserving visceral feeling for lòng, ruột, and bụng; tỳ appears mainly in specialized Sino-Vietnamese medical registers.",
    },
    ("SPLEEN", "Mandarin"): {
        "status": "Divergent",
        "tag": "發脾氣 (Anger) ≠ TCM 脾 (Pensiveness)",
        "bridge": "Crucial intra-Sinosphere trap: everyday Mandarin 發脾氣 (fā píqì, lose one's temper) links spleen-qi to anger, directly contradicting TCM Suwen Chapter 5 where Spleen governs Pensiveness/Worry (脾在志為思), NOT anger.",
    },
    ("SPLEEN", "English"): {
        "status": "Divergent",
        "tag": "Galenic Black Bile",
        "bridge": "English 'vent one's spleen' (malice, spite, melancholy) stems directly from Greek-Galenic humoral theory of black bile (melancholia) stored in the spleen, wholly independent of TCM Earth-Element Spleen-Pensiveness.",
    },
    ("SPLEEN", "French"): {
        "status": "Divergent",
        "tag": "Baudelairean Spleen",
        "bridge": "French 'le spleen' (existential ennui, popularized by Baudelaire via English humoral borrowing) reflects 19th-century European Romanticism and Galenic melancholia, unrelated to TCM clinical Spleen.",
    },
    ("SPLEEN", "Turkish"): {
        "status": "Independent",
        "tag": "Anatomical Dalak Control",
        "bridge": "Turkish dalak (spleen) functions predominantly as an anatomical control term with minimal figurative emotion extension compared to gönül, yürek, and ciğer.",
    },
    ("SPLEEN", "Indonesian"): {
        "status": "Independent",
        "tag": "Anatomical Limpa Control",
        "bridge": "Indonesian limpa (spleen) remains largely anatomical, confirming that Austronesian embodied psychology concentrates affect in hati (liver) and perut (belly) rather than TCM Five-Zàng symmetry.",
    },
    ("LUNG", "Vietnamese"): {
        "status": "Independent",
        "tag": "Breath & Anatomical Phổi",
        "bridge": "Vietnamese phổi (lung) stays mostly anatomical or breath-related (thở phào), whereas grief is strongly localized in ruột (đứt ruột, torn intestines) rather than TCM Lung-Grief (肺在志為憂).",
    },
    ("LUNG", "Mandarin"): {
        "status": "Partial",
        "tag": "肺腑 Sincerity vs Suwen Grief",
        "bridge": "Clinical TCM assigns Grief (憂/悲) to the Lungs (肺), whereas classical Mandarin idioms like 肺腑之言 (words from lungs and viscera) express deep sincerity and candor.",
    },
    ("LUNG", "English"): {
        "status": "Independent",
        "tag": "Speech Intensity Control",
        "bridge": "English 'at the top of one's lungs' is a direct physiological metonymy for vocal volume, unrelated to TCM Metal-Element Lung-Grief doctrine.",
    },
    ("LUNG", "French"): {
        "status": "Independent",
        "tag": "A Pleins Poumons",
        "bridge": "French 'à pleins poumons' encodes vocal and respiratory force via bodily metonymy, without the TCM grief-emotion link.",
    },
    ("LUNG", "Turkish"): {
        "status": "Divergent",
        "tag": "Akciğer / Ciğer Overlap",
        "bridge": "Turkish ciğer historically spans both liver and lung ('akciğer' white ciğer, 'karaciğer' black ciğer), channeling tender love and grief through Anatolian visceral poetics rather than TCM Metal-Phase theory.",
    },
    ("LUNG", "Indonesian"): {
        "status": "Independent",
        "tag": "Paru-Paru Ecological Control",
        "bridge": "Indonesian paru-paru serves mainly anatomical and ecological metaphors ('paru-paru dunia', lungs of the world), independent of TCM clinical grief mapping.",
    },
    ("KIDNEY", "Vietnamese"): {
        "status": "Independent",
        "tag": "Sino-Viet Medical Register",
        "bridge": "Vietnamese thận (kidney) carries Sino-Vietnamese vitality connotations in traditional health discourse, while everyday fear is expressed through vía, hồn, or tim rather than clinical TCM Kidney-Fear.",
    },
    ("KIDNEY", "Mandarin"): {
        "status": "Convergent",
        "tag": "腎精 Vitality & Suwen Fear",
        "bridge": "TCM Suwen links Kidneys (腎) to Essence/Vitality (精) and Fear (恐); Mandarin health idioms retain 腎虛 (vitality depletion), though everyday fear idioms mostly rely on 膽 (gallbladder) and 心 (heart).",
    },
    ("KIDNEY", "English"): {
        "status": "Independent",
        "tag": "Archaic Temperament ('of that kidney')",
        "bridge": "Early Modern English 'of that kidney' meant temperament or sort (Shakespeare), a fossilized Western humoral idiom unrelated to TCM Water-Element Kidney-Fear.",
    },
    ("KIDNEY", "French"): {
        "status": "Divergent",
        "tag": "Reins = Resilience & Strength",
        "bridge": "French 'avoir les reins solides' (have strong kidneys/lower back) denotes financial or moral resilience, an anatomical load-bearing metaphor opposite to TCM Kidney-Fear.",
    },
    ("KIDNEY", "Turkish"): {
        "status": "Independent",
        "tag": "Böbrek Anatomical Control",
        "bridge": "Turkish böbrek remains strictly anatomical in modern usage, serving as a clean cross-linguistic boundary control against over-projecting TCM organ-emotion pairs.",
    },
    ("KIDNEY", "Indonesian"): {
        "status": "Independent",
        "tag": "Ginjal Anatomical Control",
        "bridge": "Indonesian ginjal is an anatomical term with no systematic emotional colexification, underscoring Austronesian focus on hati and perut.",
    },
    ("GALLBLADDER", "Vietnamese"): {
        "status": "Partial",
        "tag": "Mật Courage & Bitterness",
        "bridge": "Vietnamese mật (gallbladder/bile) parallels Sinosphere courage (gan mật) and sensory bitterness (đắng như mật), bridging native taste metaphor with Sino-Vietnamese moral boldness.",
    },
    ("GALLBLADDER", "Mandarin"): {
        "status": "Convergent",
        "tag": "膽量 Courage & Suwen Decision",
        "bridge": "Strong convergence: TCM Suwen Chapter 8 calls Gallbladder (膽) the official of decision/judgment (決斷出焉), closely mirrored in Mandarin 膽量 (courage) and 膽小 (timid).",
    },
    ("GALLBLADDER", "English"): {
        "status": "Divergent",
        "tag": "Galenic Yellow Bile = Impudence",
        "bridge": "English 'have the gall' (audacity, bitterness) arises from Greek-Latin yellow bile (choler) humoralism, encoding irritation and insolence rather than TCM calm decisiveness.",
    },
    ("GALLBLADDER", "French"): {
        "status": "Divergent",
        "tag": "Se Faire de la Bile = Worry",
        "bridge": "French 'se faire de la bile' (to worry anxiously) and 'cracher sa bile' (spit rancor) descend from European humoralism, contrasting sharply with TCM Gallbladder-Courage.",
    },
    ("GALLBLADDER", "Turkish"): {
        "status": "Partial",
        "tag": "Ödü Patlamak (Extreme Fright)",
        "bridge": "Turkish 'ödü patlamak / ödü kopmak' (gallbladder bursting/snapping = terrified) links gallbladder rupture to sudden shock, an areal Eurasian parallel to Sinosphere 膽破 (gallbladder shattered).",
    },
    ("GALLBLADDER", "Indonesian"): {
        "status": "Independent",
        "tag": "Empedu Taste Metaphor",
        "bridge": "Indonesian empedu (gall/bile) centers on sensory bitterness ('pahit bagai empedu') rather than courage or TCM decision-making.",
    },
}


def _format_canonical_texts(items: list[Any]) -> str:
    parts = []
    for it in items or []:
        if isinstance(it, dict):
            lbl = it.get("work") or it.get("title") or it.get("text") or it.get("source") or str(it)
            per = it.get("period") or it.get("date") or ""
            parts.append(f"{lbl} ({per})" if per else str(lbl))
        else:
            parts.append(str(it))
    return "; ".join(parts)


def _classify_tcm_relation(rec: dict[str, Any]) -> str:
    level = str(rec.get("analytical_level", "")).lower()
    note = str(rec.get("tcm_overlap_note", "")).lower()
    lang = str(rec.get("language", ""))
    form = str(rec.get("lexical_form", "")).lower()
    meaning = str(rec.get("extended_meaning", "")).lower()
    organ = str(rec.get("body_concept", "")).upper()

    if level == "medical" or "tcm_clinical_term" in str(rec.get("relation_type", "")).lower():
        return "aligned"
    if (
        ("發脾氣" in form)
        or ("spleen" in organ.lower() and any(k in meaning for k in ["anger", "temper", "irritab", "melanchol", "malice"]))
        or ("liver" in organ.lower() and lang == "Indonesian")
        or ("liver" in organ.lower() and lang in ("English", "French") and any(k in meaning for k in ["coward", "fear", "courage"]))
        or ("bile" in form or "gall" in form)
        or any(k in note for k in ["diverg", "contradict", "not tcm", "non-tcm", "unlike tcm", "do not conflate", "contrast"])
    ):
        return "diverges"
    if lang == "Mandarin" and any(k in note for k in ["align", "overlap", "parallel", "consistent", "suwen"]):
        return "aligned"
    return "independent"


def _load_multi_corpus_bundle() -> dict[str, Any]:
    """Load real empirical stats from all available corpora in data/ using stdlib only."""
    data_dir = Path(__file__).resolve().parent.parent / "data"
    bundle: dict[str, Any] = {
        "inventory": [],
        "intra_national": [],
        "abvd_cognates": [],
        "clics4_top_colex": [],
        "clics4_macroareas": [],
        "austronesian_or": [
            {"pair": "INTESTINES / BELLY", "or_val": 3.502, "direction": "Enriched (3.5x)", "note": "Strong Austronesian visceral colexification"},
            {"pair": "STOMACH / BELLY", "or_val": 0.078, "direction": "Depleted (0.08x)", "note": "Strongly resisted across Austronesian vs. global baseline"},
            {"pair": "HEART / SOUL", "or_val": 0.151, "direction": "Depleted (0.15x)", "note": "Soul/emotion anchored in liver (*qatey) rather than heart"},
        ],
        "truyen_kieu": {},
        "moedict_stats": {"total": 50, "non_tcm_pct": 86, "classical_pct": 48, "samples": []},
        "historical_quotes": [],
        "literary_by_lang_organ": {},
    }

    # 1. CLICS4 summary & forms (intra-national + macroareas)
    clics_forms_p = data_dir / "clics4_anatomical_forms.csv"
    if clics_forms_p.exists():
        macro_c: Counter[str] = Counter()
        india_f: Counter[str] = Counter()
        india_langs: set[str] = set()
        viet_f: Counter[str] = Counter()
        viet_langs: set[str] = set()
        tw_f: Counter[str] = Counter()
        tw_langs: set[str] = set()
        total_forms = 0
        with clics_forms_p.open("r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                total_forms += 1
                m = (row.get("Macroarea") or "").strip()
                if m:
                    macro_c[m] += 1
                fam = (row.get("Family") or "Unknown").strip()
                lname = (row.get("Language_Name") or "").strip()
                try:
                    lat = float(row.get("Latitude") or 999)
                    lon = float(row.get("Longitude") or 999)
                except ValueError:
                    continue
                if 8.0 <= lat <= 35.0 and 68.0 <= lon <= 97.0:
                    india_f[fam] += 1
                    india_langs.add(lname)
                if 8.5 <= lat <= 23.5 and 102.0 <= lon <= 109.5:
                    viet_f[fam] += 1
                    viet_langs.add(lname)
                if 21.8 <= lat <= 25.4 and 119.5 <= lon <= 122.2:
                    tw_f[fam] += 1
                    tw_langs.add(lname)

        bundle["clics4_macroareas"] = [
            {"macroarea": k, "forms": int(v)} for k, v in macro_c.most_common()
        ]
        bundle["intra_national"] = [
            {
                "country": "India",
                "forms": int(sum(india_f.values())),
                "varieties": len(india_langs),
                "families": len(india_f),
                "breakdown": [{"family": k, "count": int(v)} for k, v in india_f.most_common(5)],
                "insight": "Extreme intra-national genealogical diversity (Indo-Aryan, Dravidian, Sino-Tibetan, Austroasiatic, Kusunda, Great Andamanese) showing distinct organ-emotion systems inside one nation-state.",
            },
            {
                "country": "Vietnam",
                "forms": int(sum(viet_f.values())),
                "varieties": len(viet_langs),
                "families": len(viet_f),
                "breakdown": [{"family": k, "count": int(v)} for k, v in viet_f.most_common(5)],
                "insight": "Mainland Southeast Asian convergence zone (Austroasiatic, Sino-Tibetan, Tai-Kadai, Hmong-Mien, Austronesian): Vietnamese preserves native Austroasiatic long/bung/ruot beneath Sino-Vietnamese tam/can.",
            },
            {
                "country": "Taiwan",
                "forms": int(sum(tw_f.values())),
                "varieties": len(tw_langs),
                "families": 2,
                "breakdown": [
                    {"family": "Austronesian (Formosan CLICS4)", "count": int(sum(tw_f.values()))},
                    {"family": "Mandarin (MoEDict Audited)", "count": 50},
                ],
                "insight": "Unique Austronesian homeland + Sinosphere laboratory: 80 Formosan varieties preserve 10-15 cognate sets per organ (ABVD) alongside Taiwan Mandarin MoEDict idioms (86% non-TCM).",
            },
        ]
        bundle["inventory"].append({
            "corpus": "CLICS4 v1.0",
            "scale": "Global (2,157 languages, 297 families)",
            "records": f"{total_forms:,} forms | 1,145 colexifications",
            "role": "Macroarea & intra-national cross-family typology",
        })

    # 2. CLICS4 top colexifications
    clics_c_p = data_dir / "clics4_anatomical_colexifications.csv"
    if clics_c_p.exists():
        rows_c = []
        with clics_c_p.open("r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                rows_c.append({
                    "pair": row.get("Pair", ""),
                    "families": int(float(row.get("Family_Count") or 0)),
                    "languages": int(float(row.get("Language_Count") or 0)),
                    "forms": int(float(row.get("Form_Count") or 0)),
                })
        rows_c.sort(key=lambda x: -x["families"])
        bundle["clics4_top_colex"] = rows_c[:12]

    # 3. ABVD Formosan vs Indonesian/Malay cognate diversity
    abvd_p = data_dir / "abvd_anatomical_forms.csv"
    if abvd_p.exists():
        form_cog: dict[str, set[str]] = {}
        ind_cog: dict[str, set[str]] = {}
        abvd_rows = 0
        with abvd_p.open("r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                abvd_rows += 1
                gloss = (row.get("Concepticon_Gloss") or "").strip().upper()
                cog = (row.get("Cognacy") or "").strip()
                if not gloss or not cog:
                    continue
                if row.get("Is_Formosan") == "yes":
                    form_cog.setdefault(gloss, set()).add(cog)
                if row.get("Is_Indonesian_Malay") == "yes":
                    ind_cog.setdefault(gloss, set()).add(cog)
        for c in ["LIVER", "BELLY", "HEAD", "THINK", "INTESTINES", "BLOOD", "BREAST", "BONE"]:
            bundle["abvd_cognates"].append({
                "concept": c,
                "formosan": len(form_cog.get(c, set())),
                "ind_malay": len(ind_cog.get(c, set())),
            })
        bundle["inventory"].append({
            "corpus": "ABVD Austronesian",
            "scale": "Intra-Family (1,970 Austronesian varieties)",
            "records": f"{abvd_rows:,} rows (763 Formosan | 147 ID/Malay)",
            "role": "Taiwan Formosan homeland vs. Malayo-Polynesian dispersal",
        })

    # 4. Concepticon summary
    conc_p = data_dir / "concepticon_summary.json"
    if conc_p.exists():
        with conc_p.open("r", encoding="utf-8") as fh:
            cs = json.load(fh)
        bundle["inventory"].append({
            "corpus": "CLDF Concepticon",
            "scale": "Semantic Ontology (5 semantic fields)",
            "records": f"{cs.get('project_scope_concepts_total', 836)} scoped concepts (of {cs.get('total_concepticon_concepts', 4166):,})",
            "role": "Cross-linguistic concept ID standardization",
        })

    # 5. Truyen Kieu
    tk_p = data_dir / "truyen_kieu_organ_counts.json"
    if tk_p.exists():
        with tk_p.open("r", encoding="utf-8") as fh:
            tk = json.load(fh)
        bundle["truyen_kieu"] = tk.get("organ_line_counts", {})
        bundle["inventory"].append({
            "corpus": "Truyện Kiều Full Parse",
            "scale": "Vietnamese Classical Literary (19th c.)",
            "records": f"{tk.get('total_verse_lines_parsed', 2605):,} verse lines parsed",
            "role": "Native lòng (122) vs. Sino-VI tâm (16) vs. anatomical tim (0)",
        })

    # 6. Taiwan MoEDict
    moe_p = data_dir / "moedict_mandarin_idioms.json"
    if moe_p.exists():
        with moe_p.open("r", encoding="utf-8") as fh:
            moe = json.load(fh)
        non_tcm = sum(1 for x in moe if not x.get("is_tcm_marked_in_moedict"))
        has_cl = sum(1 for x in moe if (x.get("classical_quote_count") or 0) > 0)
        bundle["moedict_stats"] = {
            "total": len(moe),
            "non_tcm_pct": round(100 * non_tcm / max(1, len(moe))),
            "classical_pct": round(100 * has_cl / max(1, len(moe))),
            "samples": [
                {
                    "term": x.get("term", ""),
                    "organ": str(x.get("body_concept", "")).upper(),
                    "is_tcm": bool(x.get("is_tcm_marked_in_moedict")),
                    "def": str(x.get("primary_definition", ""))[:110],
                    "quote": str(x.get("sample_classical_quote", ""))[:120],
                    "url": str(x.get("source_url", "")),
                }
                for x in moe[:18]
            ],
        }
        bundle["inventory"].append({
            "corpus": "Taiwan MoEDict Audit",
            "scale": "Mandarin Lexicographical Corpus",
            "records": f"{len(moe)} idioms ({bundle['moedict_stats']['non_tcm_pct']}% non-TCM)",
            "role": "Empirical test of everyday Mandarin vs. clinical TCM",
        })

    # 7. Historical attestations
    hist_p = data_dir / "historical_attestations.csv"
    if hist_p.exists():
        with hist_p.open("r", encoding="utf-8") as fh:
            hrows = list(csv.DictReader(fh))
        bundle["historical_quotes"] = [
            {
                "language": r.get("language", ""),
                "period": r.get("period", ""),
                "organ": r.get("body_concept", ""),
                "term": r.get("expression_or_term", ""),
                "source": r.get("source_name", ""),
                "quote": r.get("verbatim_quote", ""),
                "url": r.get("source_url", ""),
            }
            for r in hrows
        ]
        bundle["inventory"].append({
            "corpus": "Primary Historical Corpus",
            "scale": "Diachronic Primary Texts (6 languages)",
            "records": f"{len(hrows)} verified historical attestations",
            "role": "Diachronic semantic shift verification",
        })

    # 8. Classic literary corpus counts by language & organ
    lit_p = data_dir / "classic_corpus_attestations.csv"
    if lit_p.exists():
        lit_map: dict[str, list[dict[str, str]]] = {}
        lit_cnt = 0
        with lit_p.open("r", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                aw = (r.get("author_and_work") or "").lower()
                if "futbolu" in aw or "iddianamesi" in aw or "şike" in aw:
                    continue
                lit_cnt += 1
                key = f"{r.get('language','')}|{str(r.get('body_concept','')).upper()}"
                if len(lit_map.get(key, [])) < 4:
                    lit_map.setdefault(key, []).append({
                        "author": trace_primary_source(str(r.get("author_and_work", "")), str(r.get("language", ""))),
                        "term": r.get("matched_term", ""),
                        "line": str(r.get("verbatim_line", ""))[:180],
                        "url": r.get("source_url", ""),
                    })
        bundle["literary_by_lang_organ"] = lit_map
        bundle["inventory"].append({
            "corpus": "Classic Literary Corpus",
            "scale": "World Literature (6 languages, 18 canonical authors)",
            "records": f"{lit_cnt} verified passages",
            "role": "Literary embodiment across Shakespeare, Hugo, Du Fu, Nguyen Du, Yunus Emre, Raja Ali Haji",
        })

    return bundle


def build_interactive_kg_html(
    kg_data: dict[str, Any],
    curated_records: list[dict[str, Any]] | None = None,
    cultural_list: list[dict[str, Any]] | None = None,
    tcm_list: list[dict[str, Any]] | None = None,
) -> str:
    """
    SOMINGUA Multi-Part Neuro-Symbolic Semantic Atlas (4 Spacious Interactive Views).
    Zero stacked/cramped elements, zero raw HTML tags, zero external CDN dependencies.
    """
    curated_records = curated_records or []
    cultural_list = cultural_list or []
    tcm_list = tcm_list or []

    organ_counts = Counter(str(r.get("body_concept", "")).upper() for r in curated_records)
    organ_order = ["LIVER", "HEART", "SPLEEN", "INTESTINES", "HEAD", "GALLBLADDER", "BELLY", "STOMACH", "LUNG", "KIDNEY", "BRAIN"]
    for o in organ_counts:
        if o and o not in organ_order:
            organ_order.append(o)

    idioms_payload = []
    for idx, r in enumerate(curated_records):
        org = str(r.get("body_concept", "")).upper()
        lang = str(r.get("language", ""))
        idioms_payload.append({
            "id": str(r.get("record_id", f"REC_{idx}")),
            "organ": org,
            "language": lang,
            "lang_code": LANGUAGE_CODES.get(lang, lang[:2].upper()),
            "family": LANGUAGE_FAMILY_MAP.get(lang, str(r.get("family", ""))),
            "lexical_form": str(r.get("lexical_form", "")),
            "literal_gloss": str(r.get("literal_gloss", "")),
            "extended_meaning": str(r.get("extended_meaning", "")),
            "semantic_domain": str(r.get("semantic_domain", "emotion")),
            "analytical_level": str(r.get("analytical_level", "linguistic")),
            "relation_type": str(r.get("relation_type", "semantic_extension")),
            "period_and_source": str(r.get("period_and_source", "")),
            "historical_evidence": str(r.get("historical_evidence", "")),
            "change_interpretation": str(r.get("change_interpretation", "")),
            "tcm_overlap_note": str(r.get("tcm_overlap_note", "")),
            "tcm_relation": _classify_tcm_relation(r),
            "source_url": str(r.get("primary_source_url", "")),
        })

    tcm_by_organ: dict[str, dict[str, Any]] = {}
    for t in tcm_list:
        org = str(t.get("body_concept", "")).upper()
        tcm_by_organ[org] = {
            "organ": org,
            "chinese_term": str(t.get("chinese_term", "")),
            "pinyin": str(t.get("pinyin", "")),
            "category": str(t.get("category", "")),
            "functions": ", ".join(t.get("associated_functions", []) or []),
            "doctrine": str(t.get("tcm_doctrine_note", "")),
            "source_anchor": str(t.get("source_anchor", "")),
        }

    cultures_by_lang: dict[str, dict[str, Any]] = {}
    for c in cultural_list:
        lg = str(c.get("language", ""))
        cultures_by_lang[lg] = {
            "language": lg,
            "family": LANGUAGE_FAMILY_MAP.get(lg, str(c.get("language_family", ""))),
            "region": str(c.get("cultural_region", "")),
            "short_label": CULTURAL_SHORT_LABELS.get(lg, lg),
            "tradition_name": str(c.get("tradition_name", "")),
            "paradigm": str(c.get("core_conceptual_paradigm", "")),
            "pillars": ", ".join(c.get("intellectual_religious_pillars", []) or []),
            "canonical_texts": _format_canonical_texts(c.get("canonical_primary_texts", [])),
            "diachronic_shift": str(c.get("diachronic_shift_summary", "")),
            "tcm_boundary": str(c.get("tcm_boundary_statement", "")),
            "humanities": LANGUAGE_HUMANITIES_LEVEL2.get(lg, {}),
        }

    bridges_json_map = {f"{k[0]}|{k[1]}": v for k, v in TCM_PHILOSOPHY_BRIDGES.items()}
    corpora = _load_multi_corpus_bundle()

    payload = {
        "organs": organ_order,
        "organCounts": dict(organ_counts),
        "concepticonIds": CONCEPTICON_IDS,
        "languages": ["Vietnamese", "Mandarin", "English", "French", "Turkish", "Indonesian"],
        "langColors": LANGUAGE_COLORS,
        "langCodes": LANGUAGE_CODES,
        "langFamilies": LANGUAGE_FAMILY_MAP,
        "idioms": idioms_payload,
        "tcmByOrgan": tcm_by_organ,
        "culturesByLang": cultures_by_lang,
        "humanities": LANGUAGE_HUMANITIES_LEVEL2,
        "bridges": bridges_json_map,
        "corpora": corpora,
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>SOMINGUA Multi-Part Neuro-Symbolic Semantic Atlas</title>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600;700&family=Noto+Sans+TC:wght@400;600;700&family=Noto+Serif:wght@600;700&family=Noto+Serif+TC:wght@600;700&display=swap" rel="stylesheet" />
<style>
  :root {{
    --parchment: {PARCHMENT};
    --card: {PARCHMENT_CARD};
    --white: #FFFFFF;
    --ink: {INK};
    --muted: #5A645E;
    --border: #DDD4C3;
    --moc: {MOC};
    --hoa: {HOA};
    --gold: {GOLD};
    --slate: {SLATE};
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--parchment);
    color: var(--ink);
    font-family: "Noto Sans", "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    overflow: hidden;
  }}
  .app {{
    display: flex;
    flex-direction: column;
    height: 100vh;
    min-height: 740px;
  }}
  .topbar {{
    background: var(--card);
    border-bottom: 1.5px solid var(--border);
    padding: 10px 18px 0;
    z-index: 20;
  }}
  .top-row {{
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
    margin-bottom: 8px;
  }}
  .brand {{
    font-family: "Noto Serif", "Noto Serif TC", "Songti TC", Georgia, "Times New Roman", serif;
    font-size: 17px;
    font-weight: 700;
    color: var(--moc);
  }}
  .brand span {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    font-size: 12px;
    font-weight: 500;
    color: var(--muted);
    margin-left: 8px;
  }}
  .corpus-chip {{
    font-size: 11px;
    font-weight: 600;
    color: var(--hoa);
    background: #F6EAEB;
    border: 1px solid #E5C2C8;
    padding: 3px 10px;
    border-radius: 999px;
  }}
  .nav-tabs {{
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
  }}
  .nav-tab {{
    background: transparent;
    border: none;
    border-bottom: 3px solid transparent;
    padding: 8px 14px 9px;
    font-size: 12.5px;
    font-weight: 700;
    color: var(--muted);
    cursor: pointer;
    transition: all 0.15s ease;
  }}
  .nav-tab:hover {{ color: var(--ink); }}
  .nav-tab.active {{
    color: var(--hoa);
    border-bottom-color: var(--hoa);
    background: rgba(139, 38, 53, 0.04);
  }}

  .stage-wrap {{
    position: relative;
    flex: 1;
    overflow: hidden;
    display: flex;
  }}
  .view-panel {{
    display: none;
    flex: 1;
    overflow-y: auto;
    overflow-x: auto;
    padding: 14px 20px 28px;
  }}
  .view-panel.active {{ display: block; }}

  /* Sub-bar inside views */
  .subbar {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 7px;
    margin-bottom: 12px;
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 8px 12px;
  }}
  .pill {{
    border: 1px solid #CFC4B0;
    background: var(--white);
    color: var(--ink);
    border-radius: 999px;
    padding: 4px 11px;
    font-size: 11.5px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }}
  .pill:hover {{ background: #EFE8DB; }}
  .pill.active {{ background: var(--moc); color: #FFF; border-color: var(--moc); }}
  .pill.hoa-active {{ background: var(--hoa); color: #FFF; border-color: var(--hoa); }}

  /* Part 1: Spacious Radial Constellation SVG */
  .constellation-box {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 10px;
    display: flex;
    flex-direction: column;
    align-items: center;
  }}
  .legend-bar {{
    display: flex;
    flex-wrap: wrap;
    gap: 16px;
    font-size: 11.5px;
    color: var(--muted);
    margin-bottom: 6px;
  }}
  .leg-item {{ display: inline-flex; align-items: center; gap: 6px; }}
  .leg-line {{ width: 22px; height: 3px; border-radius: 2px; display: inline-block; }}
  .leg-dash {{ width: 22px; height: 0; border-top: 3px dashed var(--hoa); display: inline-block; }}
  svg#radialSvg {{
    width: 100%;
    max-width: 1140px;
    min-width: 820px;
    height: auto;
    user-select: none;
  }}
  .r-click {{ cursor: pointer; transition: opacity 0.18s ease; }}
  .r-click:hover {{ filter: brightness(0.96); }}

  /* Part 2: TCM x Cultural Philosophy Dialogue Matrix */
  .matrix-intro {{
    font-size: 12.5px;
    color: var(--muted);
    margin: 0 0 10px;
  }}
  table.phil-matrix {{
    width: 100%;
    min-width: 920px;
    border-collapse: separate;
    border-spacing: 6px;
    table-layout: fixed;
  }}
  table.phil-matrix th {{
    background: #EDE6D9;
    border: 1px solid #D8CEBC;
    border-radius: 7px;
    padding: 9px 8px;
    font-size: 11.5px;
    font-family: Georgia, serif;
    color: var(--ink);
    text-align: left;
  }}
  table.phil-matrix th .th-sub {{
    display: block;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    font-size: 10px;
    font-weight: 500;
    color: var(--muted);
    margin-top: 2px;
  }}
  .tcm-th {{
    width: 175px;
    background: #F6ECEE !important;
    border-color: #DFC0C6 !important;
    color: var(--hoa) !important;
  }}
  .m-cell {{
    background: var(--white);
    border: 1.2px solid #DED5C5;
    border-radius: 8px;
    padding: 8px 9px;
    vertical-align: top;
    cursor: pointer;
    transition: transform 0.14s ease, box-shadow 0.14s ease, border-color 0.14s ease;
  }}
  .m-cell:hover {{
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(28, 36, 32, 0.12);
    border-color: var(--moc);
  }}
  .m-badge {{
    display: inline-block;
    font-size: 9.5px;
    font-weight: 700;
    padding: 2px 6px;
    border-radius: 4px;
    margin-bottom: 5px;
  }}
  .b-conv {{ background: #E4F2E9; color: #1F5132; }}
  .b-part {{ background: #FBF3DF; color: #8A5D0A; }}
  .b-ind {{ background: #ECEFF2; color: #3A5061; }}
  .b-div {{ background: #FCE9EC; color: #8B2635; border: 1px solid #E5B4BD; }}
  .m-tag {{
    font-weight: 700;
    font-size: 11.5px;
    color: var(--ink);
    margin-bottom: 3px;
  }}
  .m-snippet {{
    font-size: 10.5px;
    color: var(--muted);
    line-height: 1.38;
  }}

  /* Part 3: 3-Scale Comparative Typology */
  .scale-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(310px, 1fr));
    gap: 14px;
    margin-top: 10px;
  }}
  .card {{
    background: var(--white);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 13px 15px;
    box-shadow: 0 1px 3px rgba(28, 36, 32, 0.04);
  }}
  .card h4 {{
    margin: 0 0 6px;
    font-family: Georgia, serif;
    font-size: 14px;
    color: var(--moc);
  }}
  .card .kicker {{
    font-size: 10.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    color: var(--hoa);
    margin-bottom: 4px;
  }}
  .card p {{
    margin: 6px 0 8px;
    font-size: 12px;
    color: var(--muted);
    line-height: 1.48;
  }}
  .bar-row {{
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 5px;
    font-size: 11.5px;
  }}
  .bar-lbl {{ width: 125px; font-weight: 600; color: var(--ink); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
  .bar-track {{ flex: 1; height: 9px; background: #EAE2D4; border-radius: 5px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 5px; }}
  .bar-val {{ width: 42px; text-align: right; font-weight: 700; font-size: 11px; color: var(--muted); }}
  .inv-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 11.8px;
    margin-top: 6px;
  }}
  .inv-table th, .inv-table td {{
    padding: 6px 8px;
    border-bottom: 1px solid #EAE2D4;
    text-align: left;
  }}
  .inv-table th {{ color: var(--moc); font-weight: 700; background: #F7F3EC; }}

  /* Part 4: Expression Cards Grid */
  .expr-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 10px;
  }}
  .expr-card {{
    background: var(--white);
    border: 1px solid var(--border);
    border-left: 4px solid var(--moc);
    border-radius: 8px;
    padding: 9px 11px;
    cursor: pointer;
    transition: transform 0.14s ease, box-shadow 0.14s ease;
  }}
  .expr-card:hover {{
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(28, 36, 32, 0.11);
  }}
  .ec-top {{ display: flex; align-items: center; gap: 6px; margin-bottom: 4px; }}
  .l-badge {{ font-size: 9.5px; font-weight: 700; color: #FFF; padding: 1px 6px; border-radius: 4px; }}
  .ec-form {{ font-weight: 700; font-size: 13px; color: var(--ink); }}
  .ec-gloss {{ font-size: 11px; color: var(--muted); font-style: italic; }}
  .ec-mean {{ font-size: 11.8px; color: var(--ink); margin-top: 3px; }}
  .controls select, .controls input {{
    background: var(--white);
    border: 1px solid #CFC4B0;
    border-radius: 6px;
    padding: 5px 8px;
    font-size: 12px;
    color: var(--ink);
  }}

  /* Slidable Editorial Inspector Drawer */
  .drawer {{
    position: absolute;
    top: 0; right: 0;
    width: 430px;
    max-width: 94vw;
    height: 100%;
    background: var(--card);
    border-left: 2px solid var(--moc);
    box-shadow: -8px 0 28px rgba(28, 36, 32, 0.18);
    transform: translateX(102%);
    transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1);
    z-index: 40;
    display: flex;
    flex-direction: column;
  }}
  .drawer.open {{ transform: translateX(0); }}
  .drawer-head {{
    padding: 13px 16px;
    border-bottom: 1px solid var(--border);
    background: #F1EAE0;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 10px;
  }}
  .drawer-title {{
    font-family: Georgia, serif;
    font-size: 16px;
    font-weight: 700;
    margin: 0;
  }}
  .drawer-sub {{ font-size: 11.5px; color: var(--muted); margin-top: 3px; }}
  .close-btn {{
    background: var(--white);
    border: 1px solid #CFC4B0;
    border-radius: 6px;
    width: 28px; height: 28px;
    font-size: 16px;
    font-weight: 700;
    cursor: pointer;
    flex-shrink: 0;
  }}
  .drawer-body {{
    flex: 1;
    overflow-y: auto;
    padding: 14px 16px 26px;
    font-size: 12.5px;
    line-height: 1.5;
  }}
  .sec-lbl {{
    font-size: 10.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    color: var(--moc);
    margin: 13px 0 6px;
    border-bottom: 1px solid #E4DCCD;
    padding-bottom: 3px;
  }}
  .box-tcm {{
    background: #FBF1F3;
    border: 1px solid #E5BAC2;
    border-left: 4px solid var(--hoa);
    border-radius: 6px;
    padding: 8px 10px;
    margin: 7px 0;
    font-size: 12px;
  }}
  .box-phil {{
    background: #EFF6F1;
    border: 1px solid #B9D4C2;
    border-left: 4px solid var(--moc);
    border-radius: 6px;
    padding: 8px 10px;
    margin: 7px 0;
    font-size: 12px;
  }}
  .hum-card {{
    background: var(--white);
    border: 1px solid #E5DDD0;
    border-left: 3px solid var(--gold);
    border-radius: 6px;
    padding: 6px 9px;
    margin-bottom: 6px;
    font-size: 11.8px;
  }}
  .quote-mini {{
    background: var(--white);
    border: 1px solid #E2D9C9;
    border-left: 3px solid var(--hoa);
    border-radius: 6px;
    padding: 7px 9px;
    margin-bottom: 6px;
    font-family: Georgia, serif;
    font-size: 12px;
  }}
  .rel-item {{
    background: var(--white);
    border: 1px solid #E2D9C9;
    border-left: 3px solid var(--moc);
    border-radius: 6px;
    padding: 6px 9px;
    margin-bottom: 6px;
    cursor: pointer;
  }}
  .rel-item:hover {{ background: #F5EFE4; }}
  a.src-link {{ color: var(--hoa); font-weight: 600; text-decoration: none; font-size: 11.5px; }}
  a.src-link:hover {{ text-decoration: underline; }}
</style>
</head>
<body>
<div class="app">
  <div class="topbar">
    <div class="top-row">
      <div class="brand">SOMINGUA (索明語) Multi-Part Neuro-Symbolic Atlas <span>Zero-clutter interactive views across 8 corpora</span></div>
      <span class="corpus-chip">CLICS4 (23,083) · ABVD (14,308) · Concepticon (836) · Classic & Historical (700) · MoEDict (50) · Curated (90)</span>
    </div>
    <div class="nav-tabs">
      <button class="nav-tab active" data-tab="p1">1. Organ Constellation (Radial)</button>
      <button class="nav-tab" data-tab="p2">2. TCM &times; Cultural Philosophy Matrix</button>
      <button class="nav-tab" data-tab="p3">3. 3-Scale Corpus Comparisons</button>
      <button class="nav-tab" data-tab="p4">4. All 90 Idioms &amp; Corpora Explorer</button>
    </div>
  </div>

  <div class="stage-wrap">
    <!-- PART 1: SPACIOUS ORGAN-CENTRIC RADIAL CONSTELLATION -->
    <section class="view-panel active" id="p1">
      <div class="subbar" id="organBar"></div>
      <div class="constellation-box">
        <div class="legend-bar">
          <span class="leg-item"><span class="leg-line" style="background:{MOC};"></span>Convergent / Aligned with TCM</span>
          <span class="leg-item"><span class="leg-line" style="background:{GOLD};"></span>Layered / Partial Overlap</span>
          <span class="leg-item"><span class="leg-line" style="background:{SLATE};"></span>Independent Cultural System</span>
          <span class="leg-item"><span class="leg-dash"></span>TCM Divergence Trap (&ne; TCM)</span>
          <span class="leg-item" style="color:{HOA};font-weight:600;">Click any organ, philosophy hub, or idiom to inspect</span>
        </div>
        <svg id="radialSvg" viewBox="0 0 1120 600"></svg>
      </div>
    </section>

    <!-- PART 2: TCM x CULTURAL PHILOSOPHY MATRIX -->
    <section class="view-panel" id="p2">
      <p class="matrix-intro">Each cell connects a <b>Level 3 Clinical TCM (Huangdi Neijing Suwen)</b> organ doctrine directly to a language's <b>Level 2 Philosophical &amp; Humanities Tradition</b>. Click any cell to open the full TCM vs. Philosophy dialogue, 5 humanities lenses, and verbatim corpus quotes.</p>
      <div id="matrixWrap"></div>
    </section>

    <!-- PART 3: 3-SCALE COMPARATIVE TYPOLOGY (ALL CORPORA) -->
    <section class="view-panel" id="p3">
      <div class="subbar" id="scaleBar">
        <button class="pill hoa-active" data-scale="intra_nation">Scale 1: Intra-National (India vs. Vietnam vs. Taiwan)</button>
        <button class="pill" data-scale="intra_family">Scale 2: Intra-Family (ABVD Austronesian, Indo-European, Sinosphere)</button>
        <button class="pill" data-scale="global">Scale 3: Global &amp; Cross-Family (CLICS4 297 Families &amp; Odds Ratios)</button>
        <button class="pill" data-scale="inventory">All 8 Corpora Inventory</button>
      </div>
      <div id="scaleContent"></div>
    </section>

    <!-- PART 4: ALL 90 IDIOMS & CORPORA EXPLORER -->
    <section class="view-panel" id="p4">
      <div class="subbar controls">
        <select id="eLang"><option value="">All 6 Languages</option></select>
        <select id="eFam">
          <option value="">All 5 Families</option>
          <option value="Austroasiatic">Austroasiatic</option>
          <option value="Sino-Tibetan">Sino-Tibetan</option>
          <option value="Indo-European">Indo-European</option>
          <option value="Turkic">Turkic</option>
          <option value="Austronesian">Austronesian</option>
        </select>
        <select id="eOrg"><option value="">All 11 Organs</option></select>
        <select id="eRel">
          <option value="">All TCM Relations</option>
          <option value="diverges">TCM Divergence Traps Only</option>
          <option value="aligned">TCM Aligned</option>
          <option value="independent">Independent</option>
        </select>
        <input id="eSearch" type="text" placeholder="Search idiom, gloss, meaning..." />
        <span id="eCount" style="margin-left:auto;font-size:11.5px;font-weight:700;color:{MOC};"></span>
      </div>
      <div id="exprGrid" class="expr-grid"></div>
    </section>

    <!-- SLIDABLE INSPECTOR DRAWER -->
    <aside class="drawer" id="drawer">
      <div class="drawer-head">
        <div>
          <h3 class="drawer-title" id="dTitle">Details</h3>
          <div class="drawer-sub" id="dSub"></div>
        </div>
        <button class="close-btn" id="btnClose">&times;</button>
      </div>
      <div class="drawer-body" id="dBody"></div>
    </aside>
  </div>
</div>

<script>
const DATA = {data_json};
const svgNS = "http://www.w3.org/2000/svg";
let activeOrgan = "LIVER";
let activeScale = "intra_nation";

function el(tag, cls, text) {{
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text !== undefined && text !== null) n.textContent = String(text);
  return n;
}}
function sEl(tag, attrs) {{
  const n = document.createElementNS(svgNS, tag);
  Object.entries(attrs || {{}}).forEach(([k, v]) => n.setAttribute(k, String(v)));
  return n;
}}

// Top tab navigation
document.querySelectorAll(".nav-tab").forEach(btn => {{
  btn.addEventListener("click", () => {{
    document.querySelectorAll(".nav-tab").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".view-panel").forEach(p => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(btn.dataset.tab).classList.add("active");
    document.getElementById("drawer").classList.remove("open");
  }});
}});

// ==================== PART 1: SPACIOUS ORGAN-CENTRIC RADIAL CONSTELLATION ====================
function renderOrganBar() {{
  const bar = document.getElementById("organBar");
  bar.innerHTML = "";
  const lbl = el("span", "", "Focus Organ:");
  lbl.style.fontWeight = "700"; lbl.style.fontSize = "12px"; lbl.style.color = "{MOC}";
  bar.appendChild(lbl);
  DATA.organs.forEach(org => {{
    const cnt = DATA.organCounts[org] || 0;
    const b = el("button", "pill" + (org === activeOrgan ? " hoa-active" : ""), org + " (" + cnt + ")");
    b.addEventListener("click", () => {{
      activeOrgan = org;
      renderOrganBar();
      renderRadial(org);
    }});
    bar.appendChild(b);
  }});
}}

function bridgeStyle(status) {{
  const s = (status || "").toLowerCase();
  if (s.includes("conv")) return {{ color: "{MOC}", dash: "", badge: "Aligned" }};
  if (s.includes("div")) return {{ color: "{HOA}", dash: "6,4", badge: "≠ TCM" }};
  if (s.includes("part") || s.includes("layer")) return {{ color: "{GOLD}", dash: "", badge: "Layered" }};
  return {{ color: "{SLATE}", dash: "", badge: "Independent" }};
}}

function renderRadial(org) {{
  const svg = document.getElementById("radialSvg");
  svg.innerHTML = "";
  const cx = 560, cy = 300;
  const tcm = DATA.tcmByOrgan[org];

  // Subtle architectural orbit guides
  svg.appendChild(sEl("circle", {{ cx, cy, r: 210, fill: "none", stroke: "#E5DDD0", "stroke-dasharray": "4,5", "stroke-width": 1.2 }}));
  svg.appendChild(sEl("circle", {{ cx, cy, r: 92, fill: "#F3ECE0", stroke: "#DFD5C3", "stroke-width": 1.2 }}));

  // 6 Language Philosophy Nodes placed cleanly around hexagon (zero collision!)
  const langCoords = [
    {{ lang: "Vietnamese", x: 315, y: 120, side: "left" }},
    {{ lang: "Mandarin",   x: 805, y: 120, side: "right" }},
    {{ lang: "English",    x: 245, y: 300, side: "left" }},
    {{ lang: "French",     x: 875, y: 300, side: "right" }},
    {{ lang: "Turkish",    x: 315, y: 480, side: "left" }},
    {{ lang: "Indonesian", x: 805, y: 480, side: "right" }},
  ];

  // Draw Spokes & Idiom Satellites first so center node sits cleanly on top
  langCoords.forEach(pt => {{
    const lg = pt.lang;
    const col = DATA.langColors[lg] || "{MOC}";
    const br = DATA.bridges[org + "|" + lg];
    const st = bridgeStyle(br ? br.status : "Independent");
    const idioms = DATA.idioms.filter(i => i.organ === org && i.language === lg);

    // Smooth curved bridge arc from Center Organ/TCM Hub to Language Philosophy Node
    const mx = (cx + pt.x) / 2;
    const my = (cy + pt.y) / 2 + (pt.y < cy ? -18 : pt.y > cy ? 18 : -16);
    const arc = sEl("path", {{
      d: `M ${{cx}} ${{cy}} Q ${{mx}} ${{my}}, ${{pt.x}} ${{pt.y}}`,
      fill: "none",
      stroke: st.color,
      "stroke-width": st.dash ? 2.6 : 2.2,
      "stroke-opacity": 0.78,
      "stroke-dasharray": st.dash || "none",
      class: "r-click",
    }});
    arc.addEventListener("click", () => openBridgeDrawer(org, lg));
    svg.appendChild(arc);

    // Small readable status pill at midpoint of bridge arc
    const px = (cx + 2 * mx + pt.x) / 4;
    const py = (cy + 2 * my + pt.y) / 4;
    const pillG = sEl("g", {{ class: "r-click" }});
    pillG.appendChild(sEl("rect", {{ x: px - 38, y: py - 10, width: 76, height: 19, rx: 9, fill: "#FFFFFF", stroke: st.color, "stroke-width": 1.2 }}));
    const ptTxt = sEl("text", {{ x: px, y: py + 3, "text-anchor": "middle", fill: st.color, "font-size": 9.8, "font-weight": 700 }});
    ptTxt.textContent = st.badge;
    pillG.appendChild(ptTxt);
    pillG.addEventListener("click", () => openBridgeDrawer(org, lg));
    svg.appendChild(pillG);

    // Idiom satellite pills fanned neatly outward into left or right margin (zero overlap!)
    const showIdioms = idioms.slice(0, 3);
    showIdioms.forEach((it, idx) => {{
      const offsetY = (idx - (showIdioms.length - 1) / 2) * 44;
      const ix = pt.side === "left" ? pt.x - 165 : pt.x + 165;
      const iy = Math.max(32, Math.min(568, pt.y + offsetY));
      // Connector line
      svg.appendChild(sEl("line", {{
        x1: pt.x + (pt.side === "left" ? -78 : 78), y1: pt.y,
        x2: ix + (pt.side === "left" ? 68 : -68), y2: iy,
        stroke: col, "stroke-width": 1.3, "stroke-opacity": 0.45
      }}));
      const ig = sEl("g", {{ class: "r-click" }});
      ig.appendChild(sEl("rect", {{
        x: ix - 74, y: iy - 18, width: 148, height: 36, rx: 7,
        fill: "#FFFFFF", stroke: it.tcm_relation === "diverges" ? "{HOA}" : "#D8CEBE", "stroke-width": 1.2
      }}));
      ig.appendChild(sEl("rect", {{
        x: ix - 74, y: iy - 18, width: 4, height: 36, rx: 2, fill: col
      }}));
      const formLbl = it.lexical_form.length > 20 ? it.lexical_form.slice(0, 19) + "…" : it.lexical_form;
      const meanLbl = it.extended_meaning.length > 23 ? it.extended_meaning.slice(0, 22) + "…" : it.extended_meaning;
      const t1 = sEl("text", {{ x: ix - 64, y: iy - 3, fill: "#1C2420", "font-size": 10.8, "font-weight": 700 }});
      t1.textContent = formLbl;
      const t2 = sEl("text", {{ x: ix - 64, y: iy + 11, fill: "#5A645E", "font-size": 9.3 }});
      t2.textContent = meanLbl;
      ig.appendChild(t1); ig.appendChild(t2);
      ig.addEventListener("click", () => openIdiomDrawer(it));
      svg.appendChild(ig);
    }});

    // Language + Philosophy Hub Card
    const lgG = sEl("g", {{ class: "r-click" }});
    lgG.appendChild(sEl("rect", {{
      x: pt.x - 84, y: pt.y - 28, width: 168, height: 56, rx: 10,
      fill: "#FCF9F4", stroke: col, "stroke-width": 2
    }}));
    lgG.appendChild(sEl("rect", {{
      x: pt.x - 84, y: pt.y - 28, width: 168, height: 19, rx: 8, fill: col
    }}));
    const lt1 = sEl("text", {{ x: pt.x, y: pt.y - 15, "text-anchor": "middle", fill: "#FFFFFF", "font-size": 10.8, "font-weight": 700 }});
    lt1.textContent = lg;
    const lt2 = sEl("text", {{ x: pt.x, y: pt.y + 6, "text-anchor": "middle", fill: "#1C2420", "font-size": 9.8, "font-weight": 600 }});
    const shortP = (DATA.culturesByLang[lg] ? DATA.culturesByLang[lg].short_label : lg);
    lt2.textContent = shortP.length > 26 ? shortP.slice(0, 25) + "…" : shortP;
    const lt3 = sEl("text", {{ x: pt.x, y: pt.y + 20, "text-anchor": "middle", fill: "#6A736D", "font-size": 8.8 }});
    lt3.textContent = DATA.langFamilies[lg] + " · 5 Humanities Lenses";
    lgG.appendChild(lt1); lgG.appendChild(lt2); lgG.appendChild(lt3);
    lgG.addEventListener("click", () => openBridgeDrawer(org, lg));
    svg.appendChild(lgG);
  }});

  // Center Focal Hub: Organ + Level 3 TCM Suwen Doctrine
  const cG = sEl("g", {{ class: "r-click" }});
  cG.appendChild(sEl("circle", {{ cx, cy, r: 78, fill: "{HOA}", stroke: "#FCF9F4", "stroke-width": 3.5 }}));
  const ct1 = sEl("text", {{ x: cx, y: cy - 22, "text-anchor": "middle", fill: "rgba(255,255,255,0.85)", "font-size": 9.5, "font-weight": 700 }});
  ct1.textContent = "CONCEPTICON #" + (DATA.concepticonIds[org] || "");
  const ct2 = sEl("text", {{ x: cx, y: cy + 2, "text-anchor": "middle", fill: "#FFFFFF", "font-family": "Georgia, serif", "font-size": 18, "font-weight": 700 }});
  ct2.textContent = org;
  const ct3 = sEl("text", {{ x: cx, y: cy + 22, "text-anchor": "middle", fill: "#FCE8B2", "font-size": 11, "font-weight": 700 }});
  ct3.textContent = tcm ? ("TCM " + tcm.chinese_term + " (" + tcm.pinyin + ")") : "Anatomical Anchor";
  const ct4 = sEl("text", {{ x: cx, y: cy + 38, "text-anchor": "middle", fill: "rgba(255,255,255,0.88)", "font-size": 9.3 }});
  const fnTxt = tcm ? tcm.functions : ((DATA.organCounts[org] || 0) + " curated idioms");
  ct4.textContent = fnTxt.length > 24 ? fnTxt.slice(0, 23) + "…" : fnTxt;
  cG.appendChild(ct1); cG.appendChild(ct2); cG.appendChild(ct3); cG.appendChild(ct4);
  cG.addEventListener("click", () => openOrganDrawer(org));
  svg.appendChild(cG);
}}

// ==================== PART 2: TCM x CULTURAL PHILOSOPHY MATRIX ====================
function renderMatrix() {{
  const wrap = document.getElementById("matrixWrap");
  wrap.innerHTML = "";
  const tcmOrgans = ["HEART", "LIVER", "SPLEEN", "LUNG", "KIDNEY", "GALLBLADDER"];
  const tbl = el("table", "phil-matrix");

  const thead = el("thead");
  const hr = el("tr");
  const h0 = el("th", "tcm-th", "Level 3 TCM Suwen");
  h0.appendChild(el("span", "th-sub", "Five Zàng + Gallbladder"));
  hr.appendChild(h0);

  DATA.languages.forEach(lg => {{
    const th = el("th", "", lg);
    th.style.borderTop = "3px solid " + DATA.langColors[lg];
    const c = DATA.culturesByLang[lg];
    th.appendChild(el("span", "th-sub", c ? c.short_label : DATA.langFamilies[lg]));
    hr.appendChild(th);
  }});
  thead.appendChild(hr);
  tbl.appendChild(thead);

  const tbody = el("tbody");
  tcmOrgans.forEach(org => {{
    const tr = el("tr");
    const tcm = DATA.tcmByOrgan[org];
    const th = el("th", "tcm-th", (tcm ? tcm.chinese_term + " " : "") + org);
    th.appendChild(el("span", "th-sub", tcm ? (tcm.pinyin + " · " + tcm.functions) : ""));
    th.style.cursor = "pointer";
    th.addEventListener("click", () => openOrganDrawer(org));
    tr.appendChild(th);

    DATA.languages.forEach(lg => {{
      const td = el("td", "m-cell");
      const br = DATA.bridges[org + "|" + lg] || {{ status: "Independent", tag: lg + " Tradition", bridge: "Independent cultural trajectory." }};
      const st = br.status.toLowerCase();
      const bCls = st.includes("conv") ? "b-conv" : st.includes("div") ? "b-div" : (st.includes("part") || st.includes("layer")) ? "b-part" : "b-ind";
      td.appendChild(el("span", "m-badge " + bCls, br.status));
      td.appendChild(el("div", "m-tag", br.tag));
      td.appendChild(el("div", "m-snippet", br.bridge.length > 92 ? br.bridge.slice(0, 91) + "…" : br.bridge));
      td.addEventListener("click", () => openBridgeDrawer(org, lg));
      tr.appendChild(td);
    }});
    tbody.appendChild(tr);
  }});
  tbl.appendChild(tbody);
  wrap.appendChild(tbl);
}}

// ==================== PART 3: 3-SCALE COMPARATIVE TYPOLOGY ====================
document.querySelectorAll("#scaleBar .pill").forEach(btn => {{
  btn.addEventListener("click", () => {{
    document.querySelectorAll("#scaleBar .pill").forEach(b => b.classList.remove("hoa-active"));
    btn.classList.add("hoa-active");
    activeScale = btn.dataset.scale;
    renderScale(activeScale);
  }});
}});

function addBar(parent, label, val, maxV, color, valText) {{
  const r = el("div", "bar-row");
  r.appendChild(el("div", "bar-lbl", label));
  const tr = el("div", "bar-track");
  const fl = el("div", "bar-fill");
  fl.style.width = Math.max(2, (val / Math.max(1, maxV)) * 100) + "%";
  fl.style.background = color;
  tr.appendChild(fl);
  r.appendChild(tr);
  r.appendChild(el("div", "bar-val", valText !== undefined ? valText : String(val)));
  parent.appendChild(r);
}}

function renderScale(scale) {{
  const box = document.getElementById("scaleContent");
  box.innerHTML = "";
  const C = DATA.corpora;

  if (scale === "intra_nation") {{
    const grid = el("div", "scale-grid");
    (C.intra_national || []).forEach((nat, idx) => {{
      const card = el("div", "card");
      card.appendChild(el("div", "kicker", "Intra-National Comparison · CLICS4"));
      card.appendChild(el("h4", "", nat.country + " (" + nat.varieties + " varieties, " + nat.families + " families)"));
      card.appendChild(el("p", "", nat.insight));
      const maxV = Math.max(1, ...nat.breakdown.map(b => b.count));
      const cols = ["{HOA}", "{MOC}", "{GOLD}", "{SLATE}", "#6D466B"];
      nat.breakdown.forEach((b, bi) => addBar(card, b.family, b.count, maxV, cols[bi % cols.length]));
      grid.appendChild(card);
    }});
    box.appendChild(grid);

  }} else if (scale === "intra_family") {{
    const grid = el("div", "scale-grid");

    // Card 1: ABVD Austronesian Formosan vs Indonesian/Malay
    const c1 = el("div", "card");
    c1.appendChild(el("div", "kicker", "Austronesian Intra-Family · ABVD (14,308 rows)"));
    c1.appendChild(el("h4", "", "Taiwan Formosan Homeland vs. Indonesian/Malay Cognate Diversity"));
    c1.appendChild(el("p", "", "Formosan languages in Taiwan preserve 10 to 15 cognate sets per anatomical concept (e.g., LIVER: 15 vs. 1), confirming deep homeland diversity before rapid Malayo-Polynesian dispersal."));
    (C.abvd_cognates || []).forEach(r => {{
      addBar(c1, r.concept + " (Formosan)", r.formosan, 16, "{MOC}", r.formosan + " cog");
      addBar(c1, r.concept + " (ID/Malay)", r.ind_malay, 16, "{GOLD}", r.ind_malay + " cog");
    }});
    grid.appendChild(c1);

    // Card 2: Sinosphere & Vietnamese Truyện Kiều vs MoEDict
    const c2 = el("div", "card");
    c2.appendChild(el("div", "kicker", "Sinosphere Contact · Truyện Kiều (2,605 lines) & MoEDict (50 idioms)"));
    c2.appendChild(el("h4", "", "Native Vietic Core vs. Sino-Vietnamese & Mandarin Non-TCM Baseline"));
    c2.appendChild(el("p", "", "In Nguyễn Du's Truyện Kiều, native lòng appears in 122 lines vs. 16 for Sino-Vietnamese tâm and 0 for anatomical tim. Meanwhile, 86% of audited Taiwan MoEDict Mandarin idioms carry no TCM label."));
    const tkEntries = Object.entries(C.truyen_kieu || {{}}).sort((a, b) => b[1] - a[1]).slice(0, 8);
    const tkMax = Math.max(1, ...tkEntries.map(e => e[1]));
    tkEntries.forEach(([k, v]) => addBar(c2, k.split(" (")[0], v, tkMax, k.includes("lòng") ? "{HOA}" : "{MOC}", v + " lines"));
    const mNote = el("p", "", "Taiwan MoEDict Audit: " + C.moedict_stats.non_tcm_pct + "% Non-TCM | " + C.moedict_stats.classical_pct + "% Classical Literary Quotes.");
    mNote.style.fontWeight = "700"; mNote.style.color = "{HOA}";
    c2.appendChild(mNote);
    grid.appendChild(c2);

    // Card 3: Indo-European Intra-Family (English vs French)
    const c3 = el("div", "card");
    c3.appendChild(el("div", "kicker", "Indo-European Intra-Family · Germanic vs. Romance"));
    c3.appendChild(el("h4", "", "English (Shakespeare) vs. French (La Fontaine, Hugo, Pascal)"));
    c3.appendChild(el("p", "", "Both branches inherited Greco-Roman humoral vocabulary (spleen, bile, liver), yet diverge in modern emotional anchors: English foregrounds gut/stomach resilience alongside heart, while French retains moraliste cœur and anxious bile (se faire de la bile) with 0 liver hits in classical 17th-c. verse."));
    const enCnt = DATA.idioms.filter(i => i.language === "English").length;
    const frCnt = DATA.idioms.filter(i => i.language === "French").length;
    addBar(c3, "English Curated Idioms", enCnt, 20, "{LANGUAGE_COLORS['English']}");
    addBar(c3, "French Curated Idioms", frCnt, 20, "{LANGUAGE_COLORS['French']}");
    addBar(c3, "Shakespeare HEART hits", 170, 230, "{LANGUAGE_COLORS['English']}");
    addBar(c3, "French 17c HEAD hits", 228, 230, "{LANGUAGE_COLORS['French']}");
    grid.appendChild(c3);

    box.appendChild(grid);

  }} else if (scale === "global") {{
    const grid = el("div", "scale-grid");

    // Top 12 CLICS4 Global Colexifications
    const c1 = el("div", "card");
    c1.appendChild(el("div", "kicker", "Global Cross-Family · CLICS4 (297 Families)"));
    c1.appendChild(el("h4", "", "Top 12 Global Anatomical Colexifications"));
    c1.appendChild(el("p", "", "Ranked by independent language family count across 2,157 varieties in CLICS4 v1.0."));
    const maxF = Math.max(1, ...(C.clics4_top_colex || []).map(x => x.families));
    (C.clics4_top_colex || []).forEach(x => addBar(c1, x.pair, x.families, maxF, "{MOC}", x.families + " fam"));
    grid.appendChild(c1);

    // Macroareas + Austronesian Odds Ratios
    const c2 = el("div", "card");
    c2.appendChild(el("div", "kicker", "Global Macroareas · 23,083 Anatomical Forms"));
    c2.appendChild(el("h4", "", "Forms by Linguistic Macroarea"));
    const maxM = Math.max(1, ...(C.clics4_macroareas || []).map(x => x.forms));
    (C.clics4_macroareas || []).forEach(x => addBar(c2, x.macroarea, x.forms, maxM, "{SLATE}", x.forms.toLocaleString()));

    const hOr = el("h4", "", "Austronesian Odds Ratios (Chi-sq = 244.03, p = 3.68e-33)");
    hOr.style.marginTop = "14px";
    c2.appendChild(hOr);
    (C.austronesian_or || []).forEach(x => {{
      const p = el("div", "hum-card");
      p.innerHTML = "";
      const b = el("b", "", x.pair + " (OR = " + x.or_val + ", " + x.direction + "): ");
      b.style.color = x.or_val > 1 ? "{MOC}" : "{HOA}";
      p.appendChild(b);
      p.appendChild(document.createTextNode(x.note));
      c2.appendChild(p);
    }});
    grid.appendChild(c2);

    box.appendChild(grid);

  }} else {{
    const card = el("div", "card");
    card.appendChild(el("div", "kicker", "Complete Data Architecture"));
    card.appendChild(el("h4", "", "All 8 Empirical Corpora Powering SOMINGUA"));
    const tbl = el("table", "inv-table");
    const th = el("tr");
    ["Corpus", "Comparative Scale", "Verified Volume", "Analytical Role"].forEach(h => th.appendChild(el("th", "", h)));
    tbl.appendChild(th);
    (C.inventory || []).forEach(r => {{
      const tr = el("tr");
      tr.appendChild(el("td", "", r.corpus));
      tr.appendChild(el("td", "", r.scale));
      tr.appendChild(el("td", "", r.records));
      tr.appendChild(el("td", "", r.role));
      tbl.appendChild(tr);
    }});
    card.appendChild(tbl);
    box.appendChild(card);
  }}
}}

// ==================== PART 4: ALL 90 IDIOMS EXPLORER ====================
DATA.languages.forEach(lg => {{
  const o = el("option", "", lg); o.value = lg;
  document.getElementById("eLang").appendChild(o);
}});
DATA.organs.forEach(org => {{
  const o = el("option", "", org); o.value = org;
  document.getElementById("eOrg").appendChild(o);
}});

function renderExprGrid() {{
  const lg = document.getElementById("eLang").value;
  const fam = document.getElementById("eFam").value;
  const org = document.getElementById("eOrg").value;
  const rel = document.getElementById("eRel").value;
  const q = document.getElementById("eSearch").value.trim().toLowerCase();

  const items = DATA.idioms.filter(it => {{
    if (lg && it.language !== lg) return false;
    if (fam && it.family !== fam) return false;
    if (org && it.organ !== org) return false;
    if (rel && it.tcm_relation !== rel) return false;
    if (q) {{
      const hay = (it.lexical_form + " " + it.literal_gloss + " " + it.extended_meaning + " " + it.language + " " + it.organ + " " + it.semantic_domain).toLowerCase();
      if (!hay.includes(q)) return false;
    }}
    return true;
  }});

  document.getElementById("eCount").textContent = items.length + " of " + DATA.idioms.length + " curated idioms";
  const grid = document.getElementById("exprGrid");
  grid.innerHTML = "";
  items.forEach(it => {{
    const c = el("div", "expr-card");
    c.style.borderLeftColor = DATA.langColors[it.language] || "{MOC}";
    const top = el("div", "ec-top");
    const lb = el("span", "l-badge", it.lang_code);
    lb.style.background = DATA.langColors[it.language] || "{MOC}";
    top.appendChild(lb);
    top.appendChild(el("span", "ec-form", it.lexical_form));
    if (it.tcm_relation === "diverges") {{
      const tb = el("span", "m-badge b-div", "≠ TCM");
      tb.style.marginLeft = "auto"; tb.style.marginBottom = "0";
      top.appendChild(tb);
    }}
    c.appendChild(top);
    c.appendChild(el("div", "ec-gloss", it.organ + ' · "' + it.literal_gloss + '"'));
    c.appendChild(el("div", "ec-mean", it.extended_meaning));
    c.addEventListener("click", () => openIdiomDrawer(it));
    grid.appendChild(c);
  }});
}}
["eLang", "eFam", "eOrg", "eRel"].forEach(id => document.getElementById(id).addEventListener("change", renderExprGrid));
document.getElementById("eSearch").addEventListener("input", renderExprGrid);

// ==================== SHARED SLIDABLE INSPECTOR DRAWER ====================
function appendHumanities(parent, lang) {{
  const hum = DATA.humanities[lang];
  if (!hum) return;
  parent.appendChild(el("div", "sec-lbl", "Level 2: 5 Humanities Perspectives (" + lang + ")"));
  [["archaeological", "Archaeological"], ["anthropological", "Anthropological"], ["historical", "Historical"], ["geographical", "Geographical"], ["philosophical", "Philosophical"]].forEach(([k, lbl]) => {{
    if (!hum[k]) return;
    const c = el("div", "hum-card");
    const b = el("b", "", lbl + ": ");
    b.style.color = "{MOC}";
    c.appendChild(b);
    c.appendChild(document.createTextNode(hum[k]));
    parent.appendChild(c);
  }});
}}

function appendCorpusQuotes(parent, lang, organ) {{
  const lit = (DATA.corpora.literary_by_lang_organ || {{}})[lang + "|" + organ] || [];
  if (!lit.length) return;
  parent.appendChild(el("div", "sec-lbl", "Primary Literary Corpus Passages (" + lit.length + " sample)"));
  lit.forEach(q => {{
    const box = el("div", "quote-mini");
    box.appendChild(el("div", "", '"' + q.line + '"'));
    const ft = el("div", "", q.author + (q.term ? " | term: " + q.term : ""));
    ft.style.fontFamily = "sans-serif"; ft.style.fontSize = "10.5px"; ft.style.color = "#5A645E"; ft.style.marginTop = "4px";
    box.appendChild(ft);
    parent.appendChild(box);
  }});
}}

function openBridgeDrawer(org, lang) {{
  const dTitle = document.getElementById("dTitle");
  const dSub = document.getElementById("dSub");
  const dBody = document.getElementById("dBody");
  dBody.innerHTML = "";

  const tcm = DATA.tcmByOrgan[org];
  const br = DATA.bridges[org + "|" + lang];
  const cult = DATA.culturesByLang[lang];

  dTitle.textContent = org + " : TCM vs. " + lang + " Philosophy";
  dSub.textContent = (br ? br.status + " (" + br.tag + ")" : lang) + " | " + DATA.langFamilies[lang];

  if (br) {{
    const bp = el("div", "box-phil");
    bp.appendChild(el("b", "", "Philosophical & Cultural Dialogue: "));
    bp.appendChild(document.createTextNode(br.bridge));
    dBody.appendChild(bp);
  }}
  if (tcm) {{
    const bt = el("div", "box-tcm");
    bt.appendChild(el("b", "", "Level 3 Clinical TCM (" + tcm.chinese_term + " " + tcm.pinyin + "): "));
    bt.appendChild(document.createTextNode(tcm.functions + ". " + tcm.doctrine + " [" + tcm.source_anchor + "]"));
    dBody.appendChild(bt);
  }}
  if (cult) {{
    dBody.appendChild(el("div", "sec-lbl", "Core Cultural Paradigm"));
    dBody.appendChild(el("div", "", cult.paradigm));
  }}
  appendHumanities(dBody, lang);

  const idioms = DATA.idioms.filter(i => i.organ === org && i.language === lang);
  dBody.appendChild(el("div", "sec-lbl", lang + " Curated Expressions for " + org + " (" + idioms.length + ")"));
  idioms.forEach(it => {{
    const r = el("div", "rel-item");
    r.style.borderLeftColor = DATA.langColors[lang];
    r.appendChild(el("b", "", it.lexical_form + ' ("' + it.literal_gloss + '")'));
    r.appendChild(el("div", "", it.extended_meaning));
    r.addEventListener("click", () => openIdiomDrawer(it));
    dBody.appendChild(r);
  }});
  appendCorpusQuotes(dBody, lang, org);
  document.getElementById("drawer").classList.add("open");
}}

function openOrganDrawer(org) {{
  const dTitle = document.getElementById("dTitle");
  const dSub = document.getElementById("dSub");
  const dBody = document.getElementById("dBody");
  dBody.innerHTML = "";
  const tcm = DATA.tcmByOrgan[org];
  const idioms = DATA.idioms.filter(i => i.organ === org);

  dTitle.textContent = org + " (Concepticon #" + (DATA.concepticonIds[org] || "") + ")";
  dSub.textContent = idioms.length + " curated expressions across 6 languages";

  if (tcm) {{
    const bt = el("div", "box-tcm");
    bt.appendChild(el("b", "", "Level 3 TCM Suwen (" + tcm.chinese_term + " " + tcm.pinyin + "): "));
    bt.appendChild(document.createTextNode(tcm.functions + ". " + tcm.doctrine));
    dBody.appendChild(bt);
  }}
  dBody.appendChild(el("div", "sec-lbl", "All Cross-Linguistic Expressions (" + idioms.length + ")"));
  idioms.forEach(it => {{
    const r = el("div", "rel-item");
    r.style.borderLeftColor = DATA.langColors[it.language];
    r.appendChild(el("b", "", "[" + it.lang_code + "] " + it.lexical_form + ' ("' + it.literal_gloss + '")'));
    r.appendChild(el("div", "", it.extended_meaning));
    r.addEventListener("click", () => openIdiomDrawer(it));
    dBody.appendChild(r);
  }});
  document.getElementById("drawer").classList.add("open");
}}

function openIdiomDrawer(it) {{
  const dTitle = document.getElementById("dTitle");
  const dSub = document.getElementById("dSub");
  const dBody = document.getElementById("dBody");
  dBody.innerHTML = "";

  dTitle.textContent = it.lexical_form;
  dSub.textContent = it.language + " (" + it.family + ") | " + it.organ + " | " + it.analytical_level.toUpperCase();

  const addKV = (k, v) => {{
    if (!v) return;
    const d = el("div"); d.style.marginBottom = "5px";
    d.appendChild(el("b", "", k + ": "));
    d.appendChild(document.createTextNode(v));
    dBody.appendChild(d);
  }};
  addKV("Literal Gloss", it.literal_gloss);
  addKV("Extended Meaning", it.extended_meaning);
  addKV("Semantic Domain", it.semantic_domain.replaceAll("_", " "));
  addKV("Relation Mechanism", it.relation_type.replaceAll("_", " "));
  addKV("Historical Period & Source", it.period_and_source);
  addKV("Historical Evidence", it.historical_evidence);
  addKV("Diachronic Shift", it.change_interpretation);

  const bt = el("div", it.tcm_relation === "aligned" ? "box-phil" : "box-tcm");
  bt.appendChild(el("b", "", it.tcm_relation === "diverges" ? "TCM Divergence Boundary: " : "TCM Comparison Note: "));
  bt.appendChild(document.createTextNode(it.tcm_overlap_note || "Evaluated independently of TCM doctrine."));
  dBody.appendChild(bt);

  const br = DATA.bridges[it.organ + "|" + it.language];
  if (br) {{
    const bp = el("div", "box-phil");
    bp.appendChild(el("b", "", "Philosophy x TCM Link (" + br.tag + "): "));
    bp.appendChild(document.createTextNode(br.bridge));
    dBody.appendChild(bp);
  }}
  if (it.source_url && it.source_url.startsWith("http")) {{
    const a = el("a", "src-link", "Open Primary Source ->");
    a.href = it.source_url; a.target = "_blank"; a.rel = "noopener noreferrer";
    dBody.appendChild(a);
  }}
  appendHumanities(dBody, it.language);
  appendCorpusQuotes(dBody, it.language, it.organ);
  document.getElementById("drawer").classList.add("open");
}}

document.getElementById("btnClose").addEventListener("click", () => {{
  document.getElementById("drawer").classList.remove("open");
}});

// Initial render
renderOrganBar();
renderRadial(activeOrgan);
renderMatrix();
renderScale(activeScale);
renderExprGrid();
</script>
</body>
</html>
"""


def _canonicalize_author_group(lang: str, raw_author_work: str, period: str) -> tuple[str, str, str] | None:
    s = (raw_author_work or "").strip()
    sl = s.lower()
    if "futbolu" in sl or "iddianamesi" in sl or "şike" in sl:
        return None
    if lang == "English":
        if "shakespeare" in sl:
            return ("eng_shakespeare", "William Shakespeare", "5 Plays (1597-1606)")
        if "o. henry" in sl:
            return ("eng_ohenry", "O. Henry", "3 Story Collections (1904-1907)")
        return ("eng_other", "English Classics", period or "Classical")
    if lang == "French":
        if "fontaine" in sl:
            return ("fra_lafontaine", "Jean de La Fontaine", "Fables (1668-1694)")
        if "hugo" in sl:
            return ("fra_hugo", "Victor Hugo", "Notre-Dame de Paris (1831)")
        if "molière" in sl or "moliere" in sl:
            return ("fra_moliere", "Molière", "Le Malade imaginaire (1673)")
        return ("fra_other", "French Classics", period or "Classical")
    if lang == "Vietnamese":
        if "kiều" in sl or "nguyễn du" in sl:
            return ("vie_nguyendu", "Nguyễn Du", "Truyện Kiều (early 19th c.)")
        if "chinh phụ" in sl:
            return ("vie_chinhphu", "Đặng Trần Côn & Đoàn Thị Điểm", "Chinh Phụ Ngâm (18th c.)")
        if "nguyễn trãi" in sl or "bình ngô" in sl or "tự thán" in sl:
            return ("vie_nguyentrai", "Nguyễn Trãi", "Bình Ngô Đại Cáo & Tự Thán (15th c.)")
        if "đại nam" in sl or "cần giuộc" in sl:
            return ("vie_epic", "Nguyễn Đình Chiểu & Epic Verse", "Văn tế Cần Giuộc & Đại Nam Quốc Sử")
        return ("vie_poets", "Hồ Xuân Hương & Classical Poets", "Nôm Verse & Lyric Classics")
    if lang == "Mandarin":
        if "moedict" in sl or "moe revised" in sl:
            return ("cmn_moedict", "Taiwan MoEDict Corpus", "50 Audited Mandarin Idioms")
        if any(k in s for k in ["素問", "黃帝內經", "本草", "三指禪", "神仙濟世", "規中指南"]):
            return ("cmn_medical", "Huangdi Neijing & Medical Classics", "Suwen & Classical Materia Medica")
        if any(k in s for k in ["三國", "紅樓夢"]):
            return ("cmn_fiction", "Classical Chinese Fiction", "三國演義 & 紅樓夢")
        if any(k in s for k in ["孟子", "莊子"]):
            return ("cmn_preqin", "Pre-Qin Philosophers", "Mencius (孟子) & Zhuangzi (莊子)")
        return ("cmn_tangsong", "Tang & Song Literary Masters", "Du Fu (杜甫), Su Shi & Anthologies")
    if lang == "Turkish":
        if "leylâ" in sl or "leyla" in sl or "mecnûn" in sl:
            return ("tur_fuzuli", "Fuzûlî", "Leylâ vü Mecnûn (16th c.)")
        return ("tur_yunus", "Yunus Emre", "Anatolian Sufi Divan (~1300 CE)")
    if lang == "Indonesian":
        if "gurindam" in sl:
            return ("ind_rajaali", "Raja Ali Haji", "Gurindam Dua Belas (1847)")
        if "sitti nurbaya" in sl:
            return ("ind_marah", "Marah Roesli", "Sitti Nurbaya (1922)")
        return ("ind_nusantara", "Nusantara Classical Texts", "Malay & Indonesian Literary Corpus")
    return (f"{lang.lower()}_misc", s[:34], period or "")


def build_literature_kg_html(classic_records: list[dict[str, Any]]) -> str:
    """
    Editorial SVG Sankey-Ribbon Literary Constellation Atlas + Bilingual Reading Room Drawer.
    18 clean canonical author groups across 6 languages, proportional translucent Bezier ribbons,
    hover/click spotlight, and verbatim original-language quotes with highlighted somatic terms.
    """
    authors_map: dict[str, dict[str, Any]] = {}
    clean_rows: list[dict[str, Any]] = []

    for r in classic_records or []:
        lang = str(r.get("language", "")).strip()
        raw_aw = str(r.get("author_and_work", "")).strip()
        period = str(r.get("period", "")).strip()
        raw_organ = str(r.get("body_concept", "")).strip().upper()
        _CONCEPT_MAP = {
            "HEART": "HEART", "HEART (心)": "HEART", "LÒNG (HEART/FEELINGS)": "HEART",
            "TIM (HEART)": "HEART", "TÂM (HEART/MIND)": "HEART", "TÂM (HEART/MIND SINO-VI)": "HEART",
            "GÖNÜL (HEART/INNER SELF)": "HEART", "YÜREK (HEART)": "HEART",
            "HEAD": "HEAD", "HEAD (頭)": "HEAD", "HEAD (頭/首)": "HEAD",
            "ĐẦU (HEAD)": "HEAD", "BAŞ (HEAD)": "HEAD", "KEPALA (HEAD)": "HEAD",
            "BRAIN": "BRAIN", "BRAIN (腦)": "BRAIN", "ÓC (BRAIN)": "BRAIN",
            "LIVER": "LIVER", "LIVER (肝)": "LIVER", "GAN (LIVER)": "LIVER",
            "HATI (LIVER→EMOTION/SELF)": "LIVER", "CİĞER (LIVER/LUNG)": "LIVER",
            "GALLBLADDER": "GALLBLADDER / BILE", "GALLBLADDER (膽)": "GALLBLADDER / BILE",
            "BILE": "GALLBLADDER / BILE", "BILE/GALL": "GALLBLADDER / BILE",
            "GALL": "GALLBLADDER / BILE", "MẬT (GALLBLADDER)": "GALLBLADDER / BILE",
            "STOMACH": "STOMACH", "STOMACH (胃)": "STOMACH",
            "DẠ (STOMACH/INNER SELF)": "STOMACH", "DẠ (STOMACH/SELF)": "STOMACH",
            "BELLY": "BELLY", "BELLY (肚/腹)": "BELLY", "BỤNG (BELLY)": "BELLY", "PERUT (BELLY)": "BELLY",
            "INTESTINES": "INTESTINES", "INTESTINES (腸)": "INTESTINES", "RUỘT (INTESTINES/GUTS)": "INTESTINES",
            "LUNG": "LUNG", "LUNG (肺)": "LUNG", "PHỔI (LUNG)": "LUNG",
            "SPLEEN": "SPLEEN", "SPLEEN (脾)": "SPLEEN",
            "KIDNEY": "KIDNEY", "KIDNEY (腎)": "KIDNEY",
            "BLOOD": "BLOOD", "MÁU (BLOOD)": "BLOOD",
            "MIND": "MIND / SOUL", "SOUL": "MIND / SOUL", "AKAL/BUDI (MIND/REASON)": "MIND / SOUL",
            "AKIL (MIND/REASON)": "MIND / SOUL", "BATIN (INNER SELF)": "MIND / SOUL",
            "CAN (SOUL/LIFE)": "MIND / SOUL", "JIWA/NYAWA (SOUL)": "MIND / SOUL",
            "XƯƠNG (BONE)": "BONE", "GÖZ (EYE)": "EYE",
        }
        organ = _CONCEPT_MAP.get(raw_organ, raw_organ.split("(")[0].strip())
        if not lang or not organ:
            continue
        grp = _canonicalize_author_group(lang, raw_aw, period)
        if grp is None:
            continue
        aid, aname, asub = grp
        if aid not in authors_map:
            authors_map[aid] = {
                "id": aid,
                "name": aname,
                "subtitle": asub,
                "language": lang,
                "family": LANGUAGE_FAMILY_MAP.get(lang, ""),
                "count": 0,
                "organs": Counter(),
            }
        authors_map[aid]["count"] += 1
        authors_map[aid]["organs"][organ] += 1
        clean_rows.append({
            "language": lang,
            "author_id": aid,
            "author_name": aname,
            "raw_work": trace_primary_source(raw_aw, lang),
            "period": period,
            "organ": organ,
            "orig_label": raw_organ,
            "term": str(r.get("matched_term", "")).strip(),
            "line": str(r.get("verbatim_line", "")).strip(),
            "url": str(r.get("source_url", "")).strip(),
            "hits": int(r.get("corpus_hit_count_in_work") or 1),
        })

    lang_order = ["Mandarin", "English", "Vietnamese", "French", "Turkish", "Indonesian"]
    lang_counts = Counter(x["language"] for x in clean_rows)
    langs_payload = [
        {
            "id": lg,
            "label": lg,
            "code": LANGUAGE_CODES.get(lg, lg[:2].upper()),
            "family": LANGUAGE_FAMILY_MAP.get(lg, ""),
            "color": LANGUAGE_COLORS.get(lg, MOC),
            "count": int(lang_counts.get(lg, 0)),
        }
        for lg in lang_order
        if lang_counts.get(lg, 0) > 0
    ]

    authors_payload = []
    for lg in lang_order:
        lg_auths = [a for a in authors_map.values() if a["language"] == lg]
        lg_auths.sort(key=lambda x: -x["count"])
        for a in lg_auths:
            authors_payload.append({
                "id": a["id"],
                "name": a["name"],
                "subtitle": a["subtitle"],
                "language": a["language"],
                "family": a["family"],
                "color": LANGUAGE_COLORS.get(a["language"], MOC),
                "count": int(a["count"]),
                "organs": dict(a["organs"]),
            })

    organ_counts = Counter(x["organ"] for x in clean_rows)
    organs_payload = [
        {"id": org, "label": org, "count": int(cnt)}
        for org, cnt in organ_counts.most_common()
    ]

    payload = {
        "total": len(clean_rows),
        "languages": langs_payload,
        "authors": authors_payload,
        "organs": organs_payload,
        "rows": clean_rows,
        "langColors": LANGUAGE_COLORS,
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>SOMINGUA Literary Constellation Atlas</title>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600;700&family=Noto+Sans+TC:wght@400;600;700&family=Noto+Serif:wght@600;700&family=Noto+Serif+TC:wght@600;700&display=swap" rel="stylesheet" />
<style>
  :root {{
    --parchment: {PARCHMENT};
    --card: {PARCHMENT_CARD};
    --white: #FFFFFF;
    --ink: {INK};
    --muted: #5A645E;
    --border: #DDD4C3;
    --moc: {MOC};
    --hoa: {HOA};
    --gold: {GOLD};
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--parchment);
    color: var(--ink);
    font-family: "Noto Sans", "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    overflow: hidden;
  }}
  .app {{ display: flex; flex-direction: column; height: 100vh; min-height: 620px; }}
  .topbar {{
    background: var(--card);
    border-bottom: 1.5px solid var(--border);
    padding: 10px 16px 9px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    z-index: 20;
  }}
  .title-row {{ display: flex; align-items: baseline; justify-content: space-between; flex-wrap: wrap; gap: 8px; }}
  .brand {{ font-family: "Noto Serif", "Noto Serif TC", "Songti TC", Georgia, "Times New Roman", serif; font-size: 16.5px; font-weight: 700; color: var(--hoa); }}
  .brand span {{ color: var(--muted); font-size: 12px; font-weight: 500; margin-left: 8px; font-family: sans-serif; }}
  .controls {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }}
  .pill {{
    border: 1px solid #CFC4B0; background: var(--white); color: var(--ink);
    border-radius: 999px; padding: 4px 10px; font-size: 11.5px; font-weight: 600; cursor: pointer;
  }}
  .pill:hover {{ background: #EFE8DB; }}
  .pill.active {{ color: #FFF; border-color: transparent; }}
  .controls select, .controls input {{
    background: var(--white); border: 1px solid #CFC4B0; border-radius: 6px; padding: 4px 8px; font-size: 12px; color: var(--ink);
  }}
  .controls input {{ width: 170px; }}
  .stats-pill {{
    margin-left: auto; font-size: 11.5px; font-weight: 600; color: var(--moc);
    background: #EAE3D5; padding: 4px 10px; border-radius: 999px;
  }}
  .stage-wrap {{ position: relative; flex: 1; overflow: hidden; display: flex; }}
  .canvas-scroll {{ flex: 1; overflow: auto; padding: 12px 18px 20px; display: flex; justify-content: center; }}
  svg#sankey {{ width: 100%; max-width: 1120px; min-width: 820px; height: auto; overflow: visible; user-select: none; }}
  .col-cap {{ font-family: Georgia, serif; font-size: 12.5px; font-weight: 700; fill: var(--muted); letter-spacing: 0.4px; }}
  .s-node {{ cursor: pointer; transition: opacity 0.2s ease; }}
  .s-node:hover rect {{ filter: brightness(0.95); stroke: var(--ink); stroke-width: 1.5; }}
  .s-ribbon {{ fill: none; cursor: pointer; transition: stroke-opacity 0.2s ease; }}
  .dim {{ opacity: 0.08 !important; }}
  .r-dim {{ stroke-opacity: 0.04 !important; }}
  .r-hi {{ stroke-opacity: 0.72 !important; }}
  .tooltip {{
    position: fixed; pointer-events: none; background: #1C2420; color: #FCF9F4;
    padding: 6px 10px; border-radius: 6px; font-size: 11.5px; opacity: 0; transition: opacity 0.12s ease; z-index: 50;
  }}
  .tooltip.show {{ opacity: 0.96; }}
  .drawer {{
    position: absolute; top: 0; right: 0; width: 410px; max-width: 92vw; height: 100%;
    background: var(--card); border-left: 2px solid var(--hoa); box-shadow: -8px 0 28px rgba(28, 36, 32, 0.16);
    transform: translateX(102%); transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1); z-index: 30;
    display: flex; flex-direction: column;
  }}
  .drawer.open {{ transform: translateX(0); }}
  .drawer-head {{ padding: 13px 16px; border-bottom: 1px solid var(--border); background: #F1EAE0; display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; }}
  .drawer-title {{ font-family: Georgia, serif; font-size: 16px; font-weight: 700; margin: 0; }}
  .drawer-sub {{ font-size: 11.5px; color: var(--muted); margin-top: 3px; }}
  .close-btn {{ background: var(--white); border: 1px solid #CFC4B0; border-radius: 6px; width: 28px; height: 28px; font-size: 15px; font-weight: 700; cursor: pointer; flex-shrink: 0; }}
  .drawer-body {{ flex: 1; overflow-y: auto; padding: 13px 16px 24px; font-size: 12.5px; line-height: 1.5; }}
  .sec-lbl {{ font-size: 10.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.6px; color: var(--hoa); margin: 12px 0 6px; border-bottom: 1px solid #E4DCCD; padding-bottom: 3px; }}
  .bar-row {{ display: flex; align-items: center; gap: 8px; margin-bottom: 4px; font-size: 11px; }}
  .bar-lbl {{ width: 82px; font-weight: 600; }}
  .bar-track {{ flex: 1; height: 8px; background: #EAE2D4; border-radius: 4px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 4px; }}
  .bar-val {{ width: 24px; text-align: right; font-weight: 700; color: var(--muted); }}
  .quote-card {{ background: var(--white); border: 1px solid #E3DACB; border-left: 3.5px solid var(--hoa); border-radius: 7px; padding: 9px 11px; margin-bottom: 8px; }}
  .q-meta {{ display: flex; justify-content: space-between; gap: 6px; font-size: 10.5px; color: var(--muted); margin-bottom: 4px; }}
  .q-badge {{ font-weight: 700; font-size: 9.5px; padding: 1px 6px; border-radius: 4px; background: #EFE8DB; color: var(--ink); }}
  .q-text {{ font-family: "Noto Serif", "Noto Serif TC", "Songti TC", Georgia, "Times New Roman", serif; font-size: 13px; color: var(--ink); line-height: 1.52; word-break: break-word; }}
  .q-hi {{ background: #FBE6EA; color: var(--hoa); font-weight: 700; padding: 0 3px; border-radius: 3px; }}
  .q-foot {{ display: flex; justify-content: space-between; align-items: center; margin-top: 6px; font-size: 10.5px; color: var(--muted); }}
  .q-foot a {{ color: var(--moc); font-weight: 600; text-decoration: none; }}
</style>
</head>
<body>
<div class="app">
  <div class="topbar">
    <div class="title-row">
      <div class="brand">SOMINGUA Literary Constellation Atlas <span>Click any language, canonical author, organ, or ribbon to read original-language passages</span></div>
      <span id="statsPill" class="stats-pill"></span>
    </div>
    <div class="controls">
      <div id="langPills" style="display:flex;gap:5px;flex-wrap:wrap;"></div>
      <select id="fOrg"><option value="">All Organs (11)</option></select>
      <input id="fSearch" type="text" placeholder="Search passage, term, author..." />
      <button id="btnReset" class="pill" style="background:{HOA};color:#FFF;border-color:{HOA};">Reset</button>
    </div>
  </div>
  <div class="stage-wrap">
    <div class="canvas-scroll"><svg id="sankey"></svg></div>
    <aside class="drawer" id="drawer">
      <div class="drawer-head">
        <div><h3 class="drawer-title" id="dTitle">Literary Reading Room</h3><div class="drawer-sub" id="dSub"></div></div>
        <button class="close-btn" id="btnClose">&times;</button>
      </div>
      <div class="drawer-body" id="dBody"></div>
    </aside>
  </div>
</div>
<div class="tooltip" id="tooltip"></div>
<script>
const DATA = {data_json};
let state = {{ lang: "", org: "", search: "", locked: null }};
const pillWrap = document.getElementById("langPills");
function makePill(val, label, color) {{
  const b = document.createElement("button");
  b.className = "pill" + (state.lang === val ? " active" : "");
  b.textContent = label;
  if (state.lang === val) b.style.background = color || "{MOC}";
  b.addEventListener("click", () => {{
    state.lang = val; state.locked = null;
    document.getElementById("drawer").classList.remove("open");
    updatePills(); renderSankey();
  }});
  return b;
}}
function updatePills() {{
  pillWrap.innerHTML = "";
  pillWrap.appendChild(makePill("", "All 6 Languages", "{MOC}"));
  DATA.languages.forEach(l => pillWrap.appendChild(makePill(l.id, l.label + " (" + l.count + ")", l.color)));
}}
const elOrg = document.getElementById("fOrg");
DATA.organs.forEach(o => {{ const opt = document.createElement("option"); opt.value = o.id; opt.textContent = o.label + " (" + o.count + ")"; elOrg.appendChild(opt); }});
function getFilteredRows() {{
  const q = state.search.trim().toLowerCase();
  return DATA.rows.filter(r => {{
    if (state.lang && r.language !== state.lang) return false;
    if (state.org && r.organ !== state.org) return false;
    if (q) {{
      const hay = (r.author_name + " " + r.raw_work + " " + r.term + " " + r.line + " " + r.organ + " " + r.language).toLowerCase();
      if (!hay.includes(q)) return false;
    }}
    return true;
  }});
}}
const svgNS = "http://www.w3.org/2000/svg";
function sEl(tag, attrs) {{ const n = document.createElementNS(svgNS, tag); Object.entries(attrs || {{}}).forEach(([k, v]) => n.setAttribute(k, String(v))); return n; }}
const tooltip = document.getElementById("tooltip");
function showTip(evt, text) {{ tooltip.textContent = text; tooltip.style.left = Math.min(window.innerWidth - 310, evt.clientX + 14) + "px"; tooltip.style.top = Math.min(window.innerHeight - 60, evt.clientY + 14) + "px"; tooltip.classList.add("show"); }}
function hideTip() {{ tooltip.classList.remove("show"); }}
let renderRefs = {{ nodes: [], ribbons: [] }};
function renderSankey() {{
  const rows = getFilteredRows();
  document.getElementById("statsPill").textContent = rows.length + " literary passages across " + new Set(rows.map(r => r.author_id)).size + " canonical authors";
  const svg = document.getElementById("sankey"); svg.innerHTML = ""; renderRefs = {{ nodes: [], ribbons: [] }};
  if (!rows.length) {{ svg.setAttribute("viewBox", "0 0 960 200"); const t = sEl("text", {{ x: 480, y: 100, "text-anchor": "middle", fill: "#5A645E", "font-size": 14 }}); t.textContent = "No literary passages match the current filter."; svg.appendChild(t); return; }}
  const langCnt = {{}}, authCnt = {{}}, orgCnt = {{}}, authOrg = {{}};
  rows.forEach(r => {{ langCnt[r.language] = (langCnt[r.language] || 0) + 1; authCnt[r.author_id] = (authCnt[r.author_id] || 0) + 1; orgCnt[r.organ] = (orgCnt[r.organ] || 0) + 1; const k = r.author_id + "|" + r.organ; authOrg[k] = (authOrg[k] || 0) + 1; }});
  const activeLangs = DATA.languages.filter(l => langCnt[l.id]);
  const activeAuths = DATA.authors.filter(a => authCnt[a.id]);
  const activeOrgs = DATA.organs.filter(o => orgCnt[o.id]);
  const W = 1040, topY = 34, padY = 14, minAuthH = 26, authGap = 7;
  const H = Math.max(540, topY + activeAuths.length * minAuthH + Math.max(0, activeAuths.length - 1) * authGap + 40);
  svg.setAttribute("viewBox", `0 0 ${{W}} ${{H}}`);
  const xL = 16, wL = 152, xM = 345, wM = 285, xR = 855, wR = 165;
  [[xL, "1. LANGUAGE TRADITIONS"], [xM, "2. CANONICAL AUTHORS & CORPORA"], [xR, "3. ANATOMICAL CONCEPTS"]].forEach(([x, txt]) => {{ const c = sEl("text", {{ x, y: 18, class: "col-cap" }}); c.textContent = txt; svg.appendChild(c); }});
  const usableH = H - topY - padY;
  function layoutColumn(items, countMap, gap, minH) {{
    const totalVal = items.reduce((s, it) => s + countMap[it.id], 0);
    const totalGap = Math.max(0, items.length - 1) * gap;
    const rawH = items.map(it => Math.max(minH, (countMap[it.id] / totalVal) * (usableH - totalGap)));
    const scale = (usableH - totalGap) / rawH.reduce((a, b) => a + b, 0);
    let y = topY; const out = {{}};
    items.forEach((it, idx) => {{ const h = rawH[idx] * scale; out[it.id] = {{ ...it, y, h, val: countMap[it.id], outY: y, inY: y }}; y += h + gap; }});
    return out;
  }}
  const posL = layoutColumn(activeLangs, langCnt, 10, 32), posM = layoutColumn(activeAuths, authCnt, 6, 24), posR = layoutColumn(activeOrgs, orgCnt, 8, 24);
  const gRibbons = sEl("g"), gNodes = sEl("g"); svg.appendChild(gRibbons); svg.appendChild(gNodes);
  activeAuths.forEach(a => {{
    const src = posL[a.language], dst = posM[a.id], cnt = authCnt[a.id];
    const thickL = Math.max(2, (cnt / src.val) * src.h), sw = Math.min(thickL, Math.max(2, dst.h * 0.78));
    const y1 = src.outY + thickL / 2; src.outY += thickL; const y2 = dst.y + dst.h / 2, x1 = xL + wL, x2 = xM, cx = (x1 + x2) / 2;
    const path = sEl("path", {{ d: `M ${{x1}} ${{y1}} C ${{cx}} ${{y1}}, ${{cx}} ${{y2}}, ${{x2}} ${{y2}}`, class: "s-ribbon", stroke: a.color, "stroke-width": sw, "stroke-opacity": 0.28 }});
    renderRefs.ribbons.push({{ el: path, lang: a.language, author: a.id, organ: null }});
    path.addEventListener("mousemove", e => showTip(e, `${{a.language}} -> ${{a.name}}: ${{cnt}} passages`));
    path.addEventListener("mouseleave", () => {{ hideTip(); applyHighlight(state.locked); }});
    path.addEventListener("mouseenter", () => applyHighlight({{ type: "author", id: a.id }}));
    path.addEventListener("click", () => lockAndOpen({{ type: "author", id: a.id }}));
    gRibbons.appendChild(path);
  }});
  activeAuths.forEach(a => {{
    const src = posM[a.id];
    activeOrgs.map(o => [o.id, authOrg[a.id + "|" + o.id] || 0]).filter(p => p[1] > 0).forEach(([orgId, cnt]) => {{
      const dst = posR[orgId], thickM = Math.max(1.5, (cnt / src.val) * src.h), thickR = Math.max(1.5, (cnt / dst.val) * dst.h), sw = Math.max(1.8, Math.min(thickM, thickR));
      const y1 = src.outY + thickM / 2; src.outY += thickM; const y2 = dst.inY + thickR / 2; dst.inY += thickR;
      const x1 = xM + wM, x2 = xR, cx = (x1 + x2) / 2;
      const path = sEl("path", {{ d: `M ${{x1}} ${{y1}} C ${{cx}} ${{y1}}, ${{cx}} ${{y2}}, ${{x2}} ${{y2}}`, class: "s-ribbon", stroke: a.color, "stroke-width": sw, "stroke-opacity": 0.28 }});
      renderRefs.ribbons.push({{ el: path, lang: a.language, author: a.id, organ: orgId }});
      path.addEventListener("mousemove", e => showTip(e, `${{a.name}} -> ${{orgId}}: ${{cnt}} passages`));
      path.addEventListener("mouseleave", () => {{ hideTip(); applyHighlight(state.locked); }});
      path.addEventListener("mouseenter", () => applyHighlight({{ type: "ribbon", id: a.id, subId: orgId }}));
      path.addEventListener("click", () => lockAndOpen({{ type: "ribbon", id: a.id, subId: orgId }}));
      gRibbons.appendChild(path);
    }});
  }});
  activeLangs.forEach(l => {{
    const p = posL[l.id], g = sEl("g", {{ class: "s-node" }});
    g.appendChild(sEl("rect", {{ x: xL, y: p.y, width: wL, height: p.h, rx: 7, fill: l.color, stroke: "#FCF9F4", "stroke-width": 1.2 }}));
    const t1 = sEl("text", {{ x: xL + 11, y: p.y + p.h / 2 - (p.h > 42 ? 3 : -4), fill: "#FFF", "font-size": 12.5, "font-weight": 700 }}); t1.textContent = l.label; g.appendChild(t1);
    if (p.h > 42) {{ const t2 = sEl("text", {{ x: xL + 11, y: p.y + p.h / 2 + 12, fill: "rgba(255,255,255,0.86)", "font-size": 10.5 }}); t2.textContent = l.family; g.appendChild(t2); }}
    
    renderRefs.nodes.push({{ el: g, type: "lang", id: l.id }});
    g.addEventListener("mouseenter", () => applyHighlight({{ type: "lang", id: l.id }}));
    g.addEventListener("mouseleave", () => applyHighlight(state.locked));
    g.addEventListener("click", () => lockAndOpen({{ type: "lang", id: l.id }}));
    gNodes.appendChild(g);
  }});
  activeAuths.forEach(a => {{
    const p = posM[a.id], g = sEl("g", {{ class: "s-node" }});
    g.appendChild(sEl("rect", {{ x: xM, y: p.y, width: wM, height: p.h, rx: 6, fill: "#FFFFFF", stroke: "#D8CEBE", "stroke-width": 1.1 }}));
    g.appendChild(sEl("rect", {{ x: xM, y: p.y, width: 5, height: p.h, rx: 2, fill: a.color }}));
    const showSub = p.h >= 34;
    const t1 = sEl("text", {{ x: xM + 13, y: p.y + (showSub ? p.h / 2 - 2 : p.h / 2 + 4), fill: "#1C2420", "font-size": 11.8, "font-weight": 700 }}); t1.textContent = a.name; g.appendChild(t1);
    if (showSub) {{ const t2 = sEl("text", {{ x: xM + 13, y: p.y + p.h / 2 + 11, fill: "#646E68", "font-size": 9.8 }}); t2.textContent = a.subtitle; g.appendChild(t2); }}
    
    renderRefs.nodes.push({{ el: g, type: "author", id: a.id }});
    g.addEventListener("mousemove", e => showTip(e, `${{a.name}} (${{a.subtitle}}): ${{p.val}} passages`));
    g.addEventListener("mouseleave", () => {{ hideTip(); applyHighlight(state.locked); }});
    g.addEventListener("mouseenter", () => applyHighlight({{ type: "author", id: a.id }}));
    g.addEventListener("click", () => lockAndOpen({{ type: "author", id: a.id }}));
    gNodes.appendChild(g);
  }});
  activeOrgs.forEach(o => {{
    const p = posR[o.id], g = sEl("g", {{ class: "s-node" }});
    g.appendChild(sEl("rect", {{ x: xR, y: p.y, width: wR, height: p.h, rx: 6, fill: "#FCF9F4", stroke: "{MOC}", "stroke-width": 1.2 }}));
    const t1 = sEl("text", {{ x: xR + 12, y: p.y + p.h / 2 + 4, fill: "{MOC}", "font-size": 11.8, "font-weight": 700 }}); t1.textContent = o.label; g.appendChild(t1);
    
    renderRefs.nodes.push({{ el: g, type: "organ", id: o.id }});
    g.addEventListener("mouseenter", () => applyHighlight({{ type: "organ", id: o.id }}));
    g.addEventListener("mouseleave", () => applyHighlight(state.locked));
    g.addEventListener("click", () => lockAndOpen({{ type: "organ", id: o.id }}));
    gNodes.appendChild(g);
  }});
  applyHighlight(state.locked);
}}
function applyHighlight(target) {{
  if (!target) {{ renderRefs.nodes.forEach(n => n.el.classList.remove("dim")); renderRefs.ribbons.forEach(r => r.el.classList.remove("r-dim", "r-hi")); return; }}
  const litL = new Set(), litA = new Set(), litO = new Set();
  renderRefs.ribbons.forEach(r => {{
    let hit = false;
    if (target.type === "lang") hit = (r.lang === target.id);
    else if (target.type === "author") hit = (r.author === target.id);
    else if (target.type === "organ") hit = (r.organ === target.id);
    else if (target.type === "ribbon") hit = (r.author === target.id && (r.organ === target.subId || r.organ === null));
    r.el.classList.toggle("r-hi", hit); r.el.classList.toggle("r-dim", !hit);
    if (hit) {{ if (r.lang) litL.add(r.lang); if (r.author) litA.add(r.author); if (r.organ) litO.add(r.organ); }}
  }});
  if (target.type === "lang") litL.add(target.id);
  if (target.type === "author") litA.add(target.id);
  if (target.type === "organ") litO.add(target.id);
  renderRefs.nodes.forEach(n => {{
    const keep = (n.type === "lang" && litL.has(n.id)) || (n.type === "author" && litA.has(n.id)) || (n.type === "organ" && litO.has(n.id));
    n.el.classList.toggle("dim", !keep);
  }});
}}
function highlightTermNode(line, term) {{
  const span = document.createElement("div"); span.className = "q-text";
  if (!term) {{ span.textContent = line; return span; }}
  const idx = line.toLowerCase().indexOf(term.toLowerCase());
  if (idx === -1) {{ span.textContent = line; return span; }}
  span.appendChild(document.createTextNode(line.slice(0, idx)));
  const hi = document.createElement("span"); hi.className = "q-hi"; hi.textContent = line.slice(idx, idx + term.length);
  span.appendChild(hi); span.appendChild(document.createTextNode(line.slice(idx + term.length)));
  return span;
}}
function lockAndOpen(target) {{
  state.locked = target; applyHighlight(target);
  const rows = getFilteredRows().filter(r => {{
    if (target.type === "lang") return r.language === target.id;
    if (target.type === "author") return r.author_id === target.id;
    if (target.type === "organ") return r.organ === target.id;
    if (target.type === "ribbon") return r.author_id === target.id && r.organ === target.subId;
    return true;
  }});
  const dTitle = document.getElementById("dTitle"), dSub = document.getElementById("dSub"), dBody = document.getElementById("dBody");
  dBody.innerHTML = "";
  if (target.type === "author") {{ const au = DATA.authors.find(a => a.id === target.id); dTitle.textContent = au ? au.name : target.id; dSub.textContent = (au ? au.language + " | " + au.subtitle : "") + " | " + rows.length + " attested passages"; }}
  else if (target.type === "lang") {{ const lg = DATA.languages.find(l => l.id === target.id); dTitle.textContent = target.id + " Literary Tradition"; dSub.textContent = (lg ? lg.family : "") + " | " + rows.length + " attested passages"; }}
  else if (target.type === "organ") {{ dTitle.textContent = target.id + " Across World Literature"; dSub.textContent = rows.length + " attested passages"; }}
  else {{ const au = DATA.authors.find(a => a.id === target.id); dTitle.textContent = (au ? au.name : target.id) + " : " + target.subId; dSub.textContent = rows.length + " attested passages"; }}
  const dist = {{}}; rows.forEach(r => {{ const k = (target.type === "organ") ? r.language : r.organ; dist[k] = (dist[k] || 0) + 1; }});
  const entries = Object.entries(dist).sort((a, b) => b[1] - a[1]), maxV = Math.max(1, ...entries.map(e => e[1]));
  const lbl = document.createElement("div"); lbl.className = "sec-lbl"; lbl.textContent = (target.type === "organ") ? "Distribution by Language" : "Organ Frequency"; dBody.appendChild(lbl);
  entries.forEach(([k, v]) => {{
    const row = document.createElement("div"); row.className = "bar-row";
    const l = document.createElement("div"); l.className = "bar-lbl"; l.textContent = k;
    const tr = document.createElement("div"); tr.className = "bar-track";
    const fl = document.createElement("div"); fl.className = "bar-fill"; fl.style.width = ((v / maxV) * 100) + "%"; fl.style.background = DATA.langColors[k] || "{HOA}";
    tr.appendChild(fl); const val = document.createElement("div"); val.className = "bar-val"; val.textContent = String(v);
    row.appendChild(l); row.appendChild(tr); row.appendChild(val); dBody.appendChild(row);
  }});
  const byLangTerms = {{}};
  rows.forEach(r => {{
    const lg = r.language || "Other";
    const tlabel = (r.term && r.term.trim()) ? r.term.trim() : (r.orig_label || r.organ);
    if (!byLangTerms[lg]) byLangTerms[lg] = {{}};
    byLangTerms[lg][tlabel] = (byLangTerms[lg][tlabel] || 0) + 1;
  }});
  const tlbl = document.createElement("div"); tlbl.className = "sec-lbl"; tlbl.textContent = "Original-Language Terms Included"; dBody.appendChild(tlbl);
  const tBox = document.createElement("div"); tBox.style.cssText = "background:#FCF9F4;border:1px solid #E2D9C8;border-radius:8px;padding:8px 10px;margin-bottom:10px;font-size:12px;line-height:1.6;";
  Object.entries(byLangTerms).forEach(([lg, tmap]) => {{
    const line = document.createElement("div");
    const b = document.createElement("b"); b.style.color = DATA.langColors[lg] || "{MOC}"; b.textContent = lg + ": ";
    line.appendChild(b);
    const items = Object.entries(tmap).sort((a, b) => b[1] - a[1]).map(([tm, cnt]) => tm + " (" + cnt + ")").join(" · ");
    line.appendChild(document.createTextNode(items));
    tBox.appendChild(line);
  }});
  dBody.appendChild(tBox);
  const qlbl = document.createElement("div"); qlbl.className = "sec-lbl"; qlbl.textContent = "Original-Language Passages (" + rows.length + ")"; dBody.appendChild(qlbl);
  rows.slice(0, 60).forEach(r => {{
    const c = document.createElement("div"); c.className = "quote-card"; c.style.borderLeftColor = DATA.langColors[r.language] || "{HOA}";
    const meta = document.createElement("div"); meta.className = "q-meta";
    const leftM = document.createElement("span"); leftM.textContent = r.author_name + " (" + r.language + ")";
    const badge = document.createElement("span"); badge.className = "q-badge"; badge.textContent = (r.orig_label || r.organ) + (r.term ? " · " + r.term : "");
    meta.appendChild(leftM); meta.appendChild(badge); c.appendChild(meta);
    c.appendChild(highlightTermNode(r.line, r.term));
    const ft = document.createElement("div"); ft.className = "q-foot";
    const per = document.createElement("span"); per.textContent = r.period || r.raw_work; ft.appendChild(per);
    if (r.url && r.url.startsWith("http")) {{ const a = document.createElement("a"); a.href = r.url; a.target = "_blank"; a.rel = "noopener noreferrer"; a.textContent = "Primary Source ->"; ft.appendChild(a); }}
    c.appendChild(ft); dBody.appendChild(c);
  }});
  document.getElementById("drawer").classList.add("open");
}}
document.getElementById("fOrg").addEventListener("change", e => {{ state.org = e.target.value; state.locked = null; document.getElementById("drawer").classList.remove("open"); renderSankey(); }});
document.getElementById("fSearch").addEventListener("input", e => {{ state.search = e.target.value; renderSankey(); }});
document.getElementById("btnReset").addEventListener("click", () => {{ state = {{ lang: "", org: "", search: "", locked: null }}; document.getElementById("fOrg").value = ""; document.getElementById("fSearch").value = ""; document.getElementById("drawer").classList.remove("open"); updatePills(); renderSankey(); }});
document.getElementById("btnClose").addEventListener("click", () => {{ state.locked = null; document.getElementById("drawer").classList.remove("open"); applyHighlight(null); }});
updatePills(); renderSankey();
</script>
</body>
</html>
"""


def build_body_map_html(
    curated_records: list[dict[str, Any]],
    tcm_list: list[dict[str, Any]],
    theme: str = "hoa_moc",
    custom_colors: dict[str, str] | None = None,
) -> str:
    """Medical-school editorial watercolor anatomy plate with original scripts, 4-script Chinese, and TCM Suwen."""
    from src.extra_graphs import build_detailed_anatomy_html
    return build_detailed_anatomy_html(curated_records, tcm_list, theme=theme, custom_colors=custom_colors)