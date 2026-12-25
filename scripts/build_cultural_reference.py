#!/usr/bin/env python3
"""
Build SOMINGUA Level-2 Cultural–Philosophical Reference Database:
  - data/cultural_traditions_reference.json
  - data/cultural_traditions_reference.csv
  - figures/fig17_cultural_organ_seat_matrix.png (1 standalone plot per file)

Provides primary-source-grounded cultural, philosophical, religious, and
literary profiles for all 6 languages in SOMINGUA, parallel to
data/tcm_reference.json (Level 3: Traditional Medical).
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt

import matplotlib as _mpl_scale
_mpl_scale.rcParams.update({
    "font.size": 13.5,
    "axes.titlesize": 15.0,
    "axes.labelsize": 13.5,
    "xtick.labelsize": 12.5,
    "ytick.labelsize": 12.5,
    "legend.fontsize": 12.0,
})
import matplotlib.patches as mpatches
from matplotlib import font_manager
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
FIG_DIR = BASE_DIR / "figures"


def build_cultural_profiles() -> list[dict]:
    curated = json.loads((DATA_DIR / "curated_records.json").read_text(encoding="utf-8"))
    by_lang: dict[str, list[str]] = {}
    for r in curated:
        by_lang.setdefault(r["language"], []).append(r["record_id"])

    profiles = [
        {
            "culture_id": "CULT_VIE",
            "language": "Vietnamese",
            "language_family": "Austroasiatic (Vietic)",
            "cultural_region": "Mainland Southeast Asia / Sinosphere",
            "tradition_name": "Indigenous Southeast Asian Visceral Model + Tam Giáo (Confucianism, Mahayana Buddhism, Daoism)",
            "core_conceptual_paradigm": "Dual Native–Sino-Vietnamese Interiority (lòng / bụng / gan vs. tâm)",
            "primary_organ_seats": {
                "emotion_affect": "HEART/INNER CAVITY (lòng)",
                "cognition_intellect": "HEAD/BRAIN (đầu óc) & STOMACH (sáng dạ)",
                "morality_conscience": "HEART (tâm / lòng) & BELLY (tốt bụng)",
                "courage_will": "LIVER (gan dạ / to gan)",
                "grief_suffering": "INTESTINES (đứt ruột) & HEART (đau lòng)",
                "anger_temper": "LIVER (sôi gan / nóng gan)",
                "anatomical_only_controls": ["KIDNEY (thận)", "SPLEEN (tỳ / lá lách)", "HEART-anatomical (tim in 19th-c. Kiều = 0)"],
            },
            "intellectual_religious_pillars": [
                "Indigenous Mainland Southeast Asian visceral/abdomen-centered semantics (lòng, bụng, ruột, gan, dạ)",
                "Tam Giáo đồng nguyên (Syncretic Three Teachings: Confucian moral cultivation, Mahayana Buddhist tâm/karma, Daoist balance)",
                "Classical Chữ Nôm vernacular literary tradition (Nguyễn Du, Truyện Kiều)",
                "Local Vietnamese medical synthesis (Thuốc Nam / Đông y — Tuệ Tĩnh, Hải Thượng Lãn Ông), kept distinct from everyday idioms",
            ],
            "canonical_primary_texts": [
                {
                    "author": "Nguyễn Du (1765–1820)",
                    "work": "Truyện Kiều (The Tale of Kiều, Chữ Nôm)",
                    "period": "Early 19th century",
                    "verbatim_quote": "Thiện căn ở tại lòng ta / Chữ tâm kia mới bằng ba chữ tài.",
                    "english_gloss": "The root of goodness lies within our own heart-cavity (lòng); the word 'heart-mind' (tâm) is worth three times the word 'talent' (tài).",
                    "significance": "Explicitly pairs native Vietnamese visceral 'lòng' (122 occurrences in our 2,605-line parsed text) with Sino-Vietnamese Buddhist-Confucian 'tâm' (16 occurrences), while anatomical 'tim' appears 0 times.",
                    "source_url": "https://baophapluat.vn/luan-ve-tam-tai-trong-truyen-kieu-cua-nguyen-du-post439412.html",
                }
            ],
            "diachronic_shift_summary": "Classical Chữ Nôm literature centered emotional life in native 'lòng', 'ruột', and 'gan' alongside Sino-Vietnamese 'tâm'. Modern Vietnamese retains this visceral system while adding 'đầu óc'/'động não' for cognition; anatomical 'tim' entered emotional idioms ('đau tim', 'trái tim') primarily in modern usage.",
            "tcm_boundary_statement": "Despite deep Sinospheric contact and shared Sino-Vietnamese vocabulary (tâm, can, phế, tỳ, thận), everyday Vietnamese 'lòng', 'bụng' (moral character), and 'gan' (courage) reflect indigenous Southeast Asian conceptualizations that diverge from clinical Huangdi Neijing Five Zàng doctrine (where Liver governs anger/planning, not courage, and Belly is not the seat of kindness).",
            "related_curated_record_ids": by_lang.get("Vietnamese", []),
        },
        {
            "culture_id": "CULT_CMN",
            "language": "Mandarin",
            "language_family": "Sino-Tibetan (Sinitic)",
            "cultural_region": "East Asia / Sinosphere",
            "tradition_name": "Confucian–Daoist–Chan Buddhist Holistic Heart-Mind (Xīn 心) & Paired-Organ Literary Culture",
            "core_conceptual_paradigm": "Holistic Anti-Cartesian Heart-Mind (xīn 心) + Paired Visceral Dyads (肝膽, 肺腑, 肝腸, 心腹)",
            "primary_organ_seats": {
                "emotion_affect": "HEART-MIND (心 xīn)",
                "cognition_intellect": "HEART-MIND (心之官則思) & HEAD/BRAIN (頭腦 / 腦筋)",
                "morality_conscience": "HEART-MIND (心 / 良心)",
                "courage_will": "GALLBLADDER (膽量 / 膽)",
                "grief_suffering": "INTESTINES (斷腸 / 肝腸寸斷)",
                "anger_temper": "LIVER (肝火), BELLY (一肚子氣), SPLEEN (發脾氣)",
                "anatomical_only_controls": ["KIDNEY (腎虛 is clinical TCM, not everyday emotion)"],
            },
            "intellectual_religious_pillars": [
                "Confucian moral psychology (Mencius 6A:15 心之官則思; Great Learning 正心誠意)",
                "Daoist inner cultivation (Zhuangzi 心齋 'fasting of the heart-mind'; Daodejing 虛其心，實其腹)",
                "Chinese Mahayana & Chan Buddhism (心性 mind-nature, 明心見性)",
                "Classical historical and poetic idiom tradition (Shiji, Tang–Song poetry, four-character chengyu)",
            ],
            "canonical_primary_texts": [
                {
                    "author": "Mencius (孟子, 372–289 BCE)",
                    "work": "Mengzi (孟子), Book 6A:15 (告子上)",
                    "period": "Warring States (4th–3rd c. BCE)",
                    "verbatim_quote": "心之官則思，思則得之，不思則不得也。",
                    "english_gloss": "The office of the heart-mind (xīn) is to think; by thinking it gets it, by not thinking it fails to get it.",
                    "significance": "Foundational anti-Cartesian anchor establishing the heart (心) as the unified seat of cognition, reflection, and moral agency prior to modern brain-centered models.",
                    "source_url": "https://ruism.org/library/mencius/6A",
                }
            ],
            "diachronic_shift_summary": "Classical Chinese localized nearly all thought, intention, and emotion in 心 (xīn) and paired viscera (肝膽, 肺腑, 斷腸). Modern Mandarin preserves this rich chengyu layer while adding HEAD/BRAIN compounds (頭腦, 腦筋) for analytical cognition.",
            "tcm_boundary_statement": "Cultural-philosophical idioms co-evolved with TCM cosmology around qi and Five Phases, yet SOMINGUA's MoEDict audit shows 86% (43/50) of Mandarin body-organ idioms carry no explicit TCM tag. Everyday idioms diverge from clinical Suwen doctrine—most famously 發脾氣 (losing one's temper via Spleen), whereas TCM assigns Spleen to pensiveness (思) and Liver to anger (怒).",
            "related_curated_record_ids": by_lang.get("Mandarin", []),
        },
        {
            "culture_id": "CULT_ENG",
            "language": "English",
            "language_family": "Indo-European (Germanic)",
            "cultural_region": "Western Europe / Anglosphere",
            "tradition_name": "Greco-Roman Galenic Four Humors → Biblical Cardiocentrism → Enlightenment Cartesian Mind–Body Dualism",
            "core_conceptual_paradigm": "Head/Brain (Reason) vs. Heart (Emotion) vs. Gut (Intuition/Courage), with Galenic Humoral Fossils",
            "primary_organ_seats": {
                "emotion_affect": "HEART (warm-hearted / heavy heart)",
                "cognition_intellect": "HEAD/BRAIN (cool head / rack one's brain)",
                "morality_conscience": "HEART (heart of gold / heart of stone)",
                "courage_will": "INTESTINES (have the guts) & BELLY (fire in the belly)",
                "grief_suffering": "HEART (broken heart) & INTESTINES (gut-wrenching)",
                "anger_temper": "SPLEEN (vent one's spleen) & GALLBLADDER (bitter as gall)",
                "anatomical_only_controls": ["KIDNEY (modern anatomical; archaic 'of that kidney')", "LUNG (vocal volume metonymy only)"],
            },
            "intellectual_religious_pillars": [
                "Classical Greco-Roman & Galenic Four Humors (blood/heart, yellow bile/liver-gallbladder, black bile/spleen, phlegm/brain)",
                "Biblical / Judeo-Christian cardiocentrism (King James Bible heart, bowels of mercies, reins)",
                "Early Modern English dramatic physiology (Shakespearean liver = passion/cowardice, spleen = melancholy/spite)",
                "Enlightenment & post-Cartesian mind–body dualism (splitting rational head/brain from affective heart)",
            ],
            "canonical_primary_texts": [
                {
                    "author": "William Shakespeare (1564–1616)",
                    "work": "Macbeth (V.iii.15) & King Lear (IV.ii.50)",
                    "period": "Early Modern English (1605–1606)",
                    "verbatim_quote": "Go prick thy face, and over-red thy fear, / Thou lily-livered boy.",
                    "english_gloss": "A pale, bloodless ('lily') liver signified cowardice under Galenic physiology, which held that the liver generated blood and martial/amorous ardor.",
                    "significance": "Demonstrates that English liver/spleen/gall idioms preserve European Galenic humoral physiology—historically independent of East Asian TCM.",
                    "source_url": "https://www.enotes.com/topics/william-shakespeare/criticism/social-class/overviews/david-shelley-berkeley-essay-date",
                }
            ],
            "diachronic_shift_summary": "Old and Early Modern English treated the heart as cognitive ('learn by heart') and the liver/spleen/gall as humoral seats of passion, cowardice, and melancholy. Post-17th-century scientific and Cartesian shifts relocated reason to HEAD/BRAIN, leaving Galenic viscera as fossilized idioms while elevating 'gut' for intuition and courage.",
            "tcm_boundary_statement": "Completely independent of Traditional Chinese Medicine. Any surface resemblance (e.g., liver/gallbladder or spleen linking to temperament) derives exclusively from European Galenic humoralism and Biblical imagery, never TCM.",
            "related_curated_record_ids": by_lang.get("English", []),
        },
        {
            "culture_id": "CULT_FRA",
            "language": "French",
            "language_family": "Indo-European (Romance)",
            "cultural_region": "Western Europe / Francosphere",
            "tradition_name": "Greco-Latin Galenic Humoralism, Cartesian Rationalism & Pascalian 'Raison du Cœur'",
            "core_conceptual_paradigm": "Tête/Cerveau (Reason) vs. Cœur (Affective Reason) + Culturally Salient Humoral/Digestive Viscera (bile, foie, rate, reins, tripes)",
            "primary_organ_seats": {
                "emotion_affect": "HEART (cœur — avoir le cœur gros)",
                "cognition_intellect": "HEAD/BRAIN (tête / se creuser la cervelle)",
                "morality_conscience": "HEART (avoir bon cœur)",
                "courage_will": "INTESTINES (tripes), BELLY (ventre), STOMACH (estomac), KIDNEY (reins solides)",
                "grief_suffering": "HEART (le cœur gros) & INTESTINES (prendre aux tripes)",
                "anger_temper": "GALLBLADDER/BILE (cracher sa bile / se faire de la bile)",
                "anatomical_only_controls": ["LUNG (à pleins poumons — vocal/respiratory metonymy only)"],
            },
            "intellectual_religious_pillars": [
                "Greco-Latin & Galenic humoral vocabulary attested in Old/Middle French (ATILF/TLFi: foie 8th c., cœur/ventre/tête ~1050, estomac late 11th c., bile 1539)",
                "Cartesian rationalism (René Descartes, Discours de la méthode 1637, Les Passions de l'âme 1649)",
                "Pascalian affective epistemology (Blaise Pascal, Pensées 1670: 'raison du cœur')",
                "Modern French cultural-somatic idiom ('crise de foie', 'se dilater la rate', 'avoir les reins solides')",
            ],
            "canonical_primary_texts": [
                {
                    "author": "Blaise Pascal (1623–1662)",
                    "work": "Pensées (posthumous)",
                    "period": "1670 (17th-c. French)",
                    "verbatim_quote": "Le cœur a ses raisons, que la raison ne connaît point.",
                    "english_gloss": "The heart has its reasons, which reason does not know.",
                    "significance": "Crystallizes the classic French philosophical polarity between cognitive reason (tête/raison) and intuitive affective-moral knowledge (cœur), formulated in direct dialogue with Cartesian rationalism (Descartes, Les Passions de l'âme, 1649).",
                    "source_url": "https://shs.cairn.info/article/MARD_RILLA_2012_01_0286/pdf?lang=fr",
                }
            ],
            "diachronic_shift_summary": "Medieval French inherited Latin anatomical-humoral terms (cœur, foie, ventre, estomac, rate) and expanded 'bile' in the 16th century (1539). While Cartesianism solidified the head/heart split, French uniquely retained productive colloquial idioms for kidneys ('avoir les reins solides'), spleen ('se dilater la rate'), and cultural 'crise de foie'.",
            "tcm_boundary_statement": "Completely independent of Traditional Chinese Medicine. French 'bile', 'rate', and 'crise de foie' belong to Mediterranean Galenic humoral heritage and modern French cultural-medical discourse, with zero historical link to TCM.",
            "related_curated_record_ids": by_lang.get("French", []),
        },
        {
            "culture_id": "CULT_TUR",
            "language": "Turkish",
            "language_family": "Turkic (Oghuz)",
            "cultural_region": "Anatolia / Turco-Islamic & Mediterranean",
            "tradition_name": "Old Turkic Somatic Heritage, Anatolian Sufi Mysticism (Gönül) & Persian–Arabic Literary Synthesis",
            "core_conceptual_paradigm": "Tripartite Heart (gönül / yürek / kalp) + Ciğer (Liver/Viscera of Deepest Love & Grief)",
            "primary_organ_seats": {
                "emotion_affect": "HEART-SPIRITUAL (gönül) & HEART-ROMANTIC (kalp)",
                "cognition_intellect": "HEAD/BRAIN (kafası çalışmak / beyni durmak)",
                "morality_conscience": "HEART-SPIRITUAL (gönül — seat of divine presence & empathy)",
                "courage_will": "HEART-NATIVE (yürekli — native Turkic heart)",
                "grief_suffering": "LIVER/VISCERA (ciğeri yanmak) & HEART (yüreği yanmak)",
                "anger_temper": "GALLBLADDER (ödü patlamak = terror) & STOMACH (midesi bulanmak = moral disgust)",
                "anatomical_only_controls": ["KIDNEY (böbrek)", "LUNG (akciğer — white-ciğer)", "SPLEEN (dalak — physical exhaustion only)", "INTESTINES (bağırsak)"],
            },
            "intellectual_religious_pillars": [
                "Old Turkic indigenous somatic lexicon (yürek, baş, karın, öd, bağır)",
                "Anatolian Sufi & Turco-Islamic mysticism (Yunus Emre ~1240–1320, Rumi/Mevlana: gönül as sacred interiority)",
                "Persian–Arabic literary and medical contact (ciğer < Persian jigar; kalp < Arabic qalb; mide < Arabic ma'ida)",
                "Folk poetry (Aşık tradition) and everyday Anatolian kinship endearments (ciğerparem 'piece of my liver')",
            ],
            "canonical_primary_texts": [
                {
                    "author": "Yunus Emre (~1240–1320)",
                    "work": "Divan (Anatolian Sufi Poetry)",
                    "period": "Late 13th / early 14th century",
                    "verbatim_quote": "Bir kez gönül yıktın ise / Bu kıldığın namaz değil.",
                    "english_gloss": "If you have broken a single heart (gönül), that prayer you perform is no prayer at all.",
                    "significance": "Elevates 'gönül' (spiritual heart/willingness) above ritual formalism, anchoring Turkish's tripartite distinction among gönül (spiritual/affective), yürek (courage/visceral grief), and kalp (Arabic-loan emotional/anatomical heart).",
                    "source_url": "https://www.antoloji.com/bir-kez-gonul-yiktin-ise-siiri/",
                }
            ],
            "diachronic_shift_summary": "Old Turkic 'yürek', 'gönül', and 'öd' merged during the Seljuk and Ottoman eras with Persian 'jigar' (ciğer) and Arabic 'qalb' (kalp) and 'ma'ida' (mide). This created a finely layered somatic vocabulary where native, Persian, and Arabic organ terms divide emotional, spiritual, and anatomical labor.",
            "tcm_boundary_statement": "Completely independent of Traditional Chinese Medicine. Turkish 'ciğer' (grief/parental love) and 'gönül' (Sufi heart) reflect Turkic, Persian-Islamic, and Anatolian Sufi traditions, never TCM Liver-anger or Heart-Spirit doctrine.",
            "related_curated_record_ids": by_lang.get("Turkish", []),
        },
        {
            "culture_id": "CULT_IND",
            "language": "Indonesian",
            "language_family": "Austronesian (Malayo-Polynesian)",
            "cultural_region": "Maritime Southeast Asia / Malay-Islamic Archipelago",
            "tradition_name": "Pan-Austronesian Hepatocentrism (*qatay = Liver) + Classical Malay-Islamic Adab Ethics",
            "core_conceptual_paradigm": "Liver-Centered Self (hati = Emotion, Morality, Intention, Conscience) + Belly as Hidden Interior (perut)",
            "primary_organ_seats": {
                "emotion_affect": "LIVER (hati — sakit hati, patah hati, besar/kecil hati)",
                "cognition_intellect": "HEAD/BRAIN (kepala dingin / otak encer / putar otak)",
                "morality_conscience": "LIVER (hati nurani / baik hati / rendah hati)",
                "courage_will": "LIVER (besar hati / tabah hati) & INTESTINES (panjang usus = patience)",
                "grief_suffering": "LIVER (patah hati / sakit hati)",
                "anger_temper": "LIVER (panas hati / iri hati) & HEAD (naik ke kepala)",
                "anatomical_only_controls": ["KIDNEY (ginjal)", "SPLEEN (limpa)", "STOMACH-anatomical (lambung)", "LUNG (paru-paru — ecological metaphor only)"],
            },
            "intellectual_religious_pillars": [
                "Pan-Austronesian hepatocentrism (Proto-Austronesian *qatay 'liver' as seat of emotion and character across Insular SE Asia & Oceania, corroborated by ABVD & CLICS⁴)",
                "Classical Malay-Islamic ethical philosophy (adab) and Sufi psychology mapping indigenous 'hati' onto Arabic 'qalb' (Raja Ali Haji, Gurindam Dua Belas, 1847)",
                "Archipelagic / Javanese inner-refinement aesthetics (rasa, batin, panjang usus 'patience')",
                "Clear lexical split between emotional 'hati' (liver) and anatomical 'jantung' (heart, figurative mainly in 'jantung hati' = beloved)",
            ],
            "canonical_primary_texts": [
                {
                    "author": "Raja Ali Haji (1808–c. 1873)",
                    "work": "Gurindam Dua Belas (Pasal IV & Pasal III)",
                    "period": "1847 (Pulau Penyengat, Riau)",
                    "verbatim_quote": "Hati kerajaan di dalam tubuh, jikalau zalim segala anggota pun roboh.",
                    "english_gloss": "The liver (hati) is the sovereign kingdom within the body; if it is tyrannical, every limb collapses.",
                    "significance": "Canonical Malay-Islamic synthesis elevating indigenous Austronesian 'hati' (anatomical liver) into the supreme moral, spiritual, and emotional ruler of the person (while Pasal III cautions on 'perut' / belly and Pasal IV links 'akal' / reason to 'kepala' / head).",
                    "source_url": "https://id.wikisource.org/wiki/Gurindam_Dua_Belas",
                }
            ],
            "diachronic_shift_summary": "Proto-Austronesian *qatay (liver) provided the ancient regional template for liver-centered personhood. Classical Malay-Islamic scholarship fused *hati* with Islamic moral conscience (*hati nurani*), while modern Indonesian reserves *kepala*/*otak* for analytical cognition and keeps *lambung*, *ginjal*, and *limpa* strictly anatomical.",
            "tcm_boundary_statement": "Completely independent of Traditional Chinese Medicine. Indonesian 'hati' is a Pan-Austronesian hepatocentric model enriched by Malay-Islamic ethics—not TCM Liver-Wood pathology. Calling Indonesian 'sakit hati' or 'hati nurani' TCM-influenced is a textbook Level-2/Level-3 conflation error.",
            "related_curated_record_ids": by_lang.get("Indonesian", []),
        },
    ]
    return profiles


def plot_fig17_cultural_matrix(profiles: list[dict]) -> Path:
    """Standalone 300-DPI cross-cultural organ-seat matrix (6 cultures × 6 domains)."""
    langs = [p["language"] for p in profiles]
    domain_keys = [
        ("emotion_affect", "Emotion &\nAffect"),
        ("cognition_intellect", "Cognition &\nIntellect"),
        ("morality_conscience", "Morality &\nConscience"),
        ("courage_will", "Courage &\nWill"),
        ("grief_suffering", "Grief &\nSuffering"),
        ("anger_temper", "Anger / Temper /\nDisgust"),
    ]

    # Map primary organ family to clean categorical color for visual scanning
    organ_palette = {
        "HEART": "#dc2626",       # crimson red
        "LIVER": "#0f766e",       # deep teal
        "HEAD/BRAIN": "#2563eb",  # royal blue
        "GALLBLADDER": "#d97706", # amber
        "INTESTINES": "#7c3aed",  # violet
        "SPLEEN": "#be185d",      # purple
    }

    short_labels = {
        ("Vietnamese", "emotion_affect"): ("HEART", "HEART / CAVITY\n(lòng)"),
        ("Vietnamese", "cognition_intellect"): ("HEAD/BRAIN", "HEAD + STOMACH\n(đầu óc / sáng dạ)"),
        ("Vietnamese", "morality_conscience"): ("HEART", "HEART + BELLY\n(tâm / tốt bụng)"),
        ("Vietnamese", "courage_will"): ("LIVER", "LIVER\n(gan dạ / to gan)"),
        ("Vietnamese", "grief_suffering"): ("INTESTINES", "INTESTINES + HEART\n(đứt ruột / đau lòng)"),
        ("Vietnamese", "anger_temper"): ("LIVER", "LIVER\n(sôi gan / nóng gan)"),

        ("Mandarin", "emotion_affect"): ("HEART", "HEART-MIND\n(心 xīn)"),
        ("Mandarin", "cognition_intellect"): ("HEART", "HEART + BRAIN\n(心 / 頭腦)"),
        ("Mandarin", "morality_conscience"): ("HEART", "HEART-MIND\n(心 / 良心)"),
        ("Mandarin", "courage_will"): ("GALLBLADDER", "GALLBLADDER\n(膽量 dǎnliàng)"),
        ("Mandarin", "grief_suffering"): ("INTESTINES", "INTESTINES\n(斷腸 / 肝腸寸斷)"),
        ("Mandarin", "anger_temper"): ("LIVER", "LIVER / BELLY / SPLEEN\n(肝火 / 肚子 / 脾氣)"),

        ("English", "emotion_affect"): ("HEART", "HEART\n(warm-hearted)"),
        ("English", "cognition_intellect"): ("HEAD/BRAIN", "HEAD / BRAIN\n(cool head / brain)"),
        ("English", "morality_conscience"): ("HEART", "HEART\n(heart of gold)"),
        ("English", "courage_will"): ("INTESTINES", "GUTS / BELLY\n(have the guts)"),
        ("English", "grief_suffering"): ("HEART", "HEART / GUTS\n(broken heart)"),
        ("English", "anger_temper"): ("SPLEEN", "SPLEEN / GALL\n(vent spleen / gall)"),

        ("French", "emotion_affect"): ("HEART", "HEART\n(cœur)"),
        ("French", "cognition_intellect"): ("HEAD/BRAIN", "HEAD / BRAIN\n(tête / cervelle)"),
        ("French", "morality_conscience"): ("HEART", "HEART\n(bon cœur)"),
        ("French", "courage_will"): ("INTESTINES", "TRIPES / VENTRE\n(+ reins / estomac)"),
        ("French", "grief_suffering"): ("HEART", "HEART / TRIPES\n(cœur gros)"),
        ("French", "anger_temper"): ("GALLBLADDER", "BILE (GALL)\n(cracher sa bile)"),

        ("Turkish", "emotion_affect"): ("HEART", "HEART (Tripartite)\n(gönül / kalp)"),
        ("Turkish", "cognition_intellect"): ("HEAD/BRAIN", "HEAD / BRAIN\n(kafa / beyin)"),
        ("Turkish", "morality_conscience"): ("HEART", "SPIRITUAL HEART\n(gönül — Sufi)"),
        ("Turkish", "courage_will"): ("HEART", "NATIVE HEART\n(yürekli)"),
        ("Turkish", "grief_suffering"): ("LIVER", "LIVER + HEART\n(ciğeri / yüreği yanmak)"),
        ("Turkish", "anger_temper"): ("GALLBLADDER", "GALL / STOMACH\n(ödü patlamak / mide)"),

        ("Indonesian", "emotion_affect"): ("LIVER", "LIVER\n(hati)"),
        ("Indonesian", "cognition_intellect"): ("HEAD/BRAIN", "HEAD / BRAIN\n(kepala / otak)"),
        ("Indonesian", "morality_conscience"): ("LIVER", "LIVER\n(hati nurani)"),
        ("Indonesian", "courage_will"): ("LIVER", "LIVER / INTESTINES\n(besar hati / usus)"),
        ("Indonesian", "grief_suffering"): ("LIVER", "LIVER\n(patah / sakit hati)"),
        ("Indonesian", "anger_temper"): ("LIVER", "LIVER / HEAD\n(panas hati / kepala)"),
    }

    fig, ax = plt.subplots(figsize=(13.2, 6.8), dpi=300)
    n_rows, n_cols = len(langs), len(domain_keys)

    for i, lg in enumerate(langs):
        for j, (dk, _) in enumerate(domain_keys):
            cat, lbl = short_labels[(lg, dk)]
            color = organ_palette[cat]
            rect = mpatches.FancyBboxPatch(
                (j + 0.04, i + 0.08), 0.92, 0.84,
                boxstyle="round,pad=0.02,rounding_size=0.08",
                facecolor=color, edgecolor="white", linewidth=1.8, alpha=0.88,
            )
            ax.add_patch(rect)
            cjk_fp = font_manager.FontProperties(fname="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", size=8.6, weight="bold")
            if lg == "Mandarin":
                ax.text(
                    j + 0.5, i + 0.5, lbl,
                    ha="center", va="center", color="white",
                    fontproperties=cjk_fp, linespacing=1.25,
                )
            else:
                ax.text(
                    j + 0.5, i + 0.5, lbl,
                    ha="center", va="center", color="white",
                    fontsize=12.1, fontweight="bold", linespacing=1.25,
                )

    ax.set_xlim(0, n_cols)
    ax.set_ylim(0, n_rows)
    ax.invert_yaxis()
    ax.set_xticks([j + 0.5 for j in range(n_cols)])
    ax.set_xticklabels([d[1] for d in domain_keys], fontsize=14.5, fontweight="bold", color="#0f172a")
    ax.xaxis.tick_top()

    tradition_short = {
        "Vietnamese": "Vietnamese\n(SE Asian + Tam Giáo)",
        "Mandarin": "Mandarin\n(Confucian–Daoist–Chan)",
        "English": "English\n(Galenic → Cartesian)",
        "French": "French\n(Galenic + Pascal/Descartes)",
        "Turkish": "Turkish\n(Turkic + Sufi Gönül)",
        "Indonesian": "Indonesian\n(Austronesian + Malay-Islamic)",
    }
    ax.set_yticks([i + 0.5 for i in range(n_rows)])
    ax.set_yticklabels([tradition_short[lg] for lg in langs], fontsize=13.5, fontweight="bold", color="#0f172a")
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)

    legend_handles = [
        mpatches.Patch(color=organ_palette[k], label=k.title())
        for k in ["HEART", "LIVER", "HEAD/BRAIN", "GALLBLADDER", "INTESTINES", "SPLEEN"]
    ]
    ax.legend(
        handles=legend_handles, loc="upper center", bbox_to_anchor=(0.5, -0.02),
        ncol=6, frameon=True, facecolor="#f8fafc", edgecolor="#cbd5e1",
        fontsize=12.7, title="Primary Anatomical Seat Category", title_fontsize=13.1,
    )

    fig.suptitle(
        "SOMINGUA Level-2 Cultural–Philosophical Organ-Seat Matrix Across 6 Traditions",
        fontsize=16.5, fontweight="bold", color="#0f172a", y=0.98,
    )
    fig.text(
        0.5, 0.012,
        "Grounded in primary literary & philosophical texts (Truyện Kiều, Mengzi 6A:15, Shakespeare, Pascal/Descartes, Yunus Emre, Gurindam Dua Belas) — kept strictly distinct from clinical TCM (Level 3).",
        ha="center", fontsize=12.1, color="#475569", style="italic",
    )

    plt.tight_layout(rect=[0, 0.08, 1, 0.94])
    out = FIG_DIR / "fig17_cultural_organ_seat_matrix.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def main() -> None:
    profiles = build_cultural_profiles()
    json_path = DATA_DIR / "cultural_traditions_reference.json"
    csv_path = DATA_DIR / "cultural_traditions_reference.csv"

    json_path.write_text(json.dumps(profiles, ensure_ascii=False, indent=2), encoding="utf-8")

    with csv_path.open("w", encoding="utf-8", newline="") as f:
        fieldnames = [
            "culture_id", "language", "language_family", "cultural_region",
            "tradition_name", "core_conceptual_paradigm",
            "emotion_seat", "cognition_seat", "morality_seat", "courage_seat",
            "grief_seat", "anger_seat", "canonical_text", "verbatim_quote",
            "tcm_boundary_statement",
        ]
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for p in profiles:
            seats = p["primary_organ_seats"]
            ct = p["canonical_primary_texts"][0]
            w.writerow({
                "culture_id": p["culture_id"],
                "language": p["language"],
                "language_family": p["language_family"],
                "cultural_region": p["cultural_region"],
                "tradition_name": p["tradition_name"],
                "core_conceptual_paradigm": p["core_conceptual_paradigm"],
                "emotion_seat": seats["emotion_affect"],
                "cognition_seat": seats["cognition_intellect"],
                "morality_seat": seats["morality_conscience"],
                "courage_seat": seats["courage_will"],
                "grief_seat": seats["grief_suffering"],
                "anger_seat": seats["anger_temper"],
                "canonical_text": f"{ct['author']} — {ct['work']} ({ct['period']})",
                "verbatim_quote": ct["verbatim_quote"],
                "tcm_boundary_statement": p["tcm_boundary_statement"],
            })

    fig_path = plot_fig17_cultural_matrix(profiles)
    print(f"Saved {json_path.name} ({len(profiles)} cultures), {csv_path.name}, and {fig_path.name}")


if __name__ == "__main__":
    main()
