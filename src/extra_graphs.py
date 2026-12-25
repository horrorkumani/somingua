#!/usr/bin/env python3
"""
Dedicated Modular Interactive Visualizations for SOMINGUA (索明語):
1. build_node_edge_kg_html: Robust 42-node, 110+ edge Multi-Layer Interactive Knowledge Graph
   with 3 concentric rings (Languages/Philosophies -> Organs -> TCM Suwen, Domains & Authors)
   and a slidable inspector sidebar.
2. build_intra_nation_graph_html: Separate Interactive Node-Edge Graph for Intra-National
   Comparisons (India, Vietnam, Taiwan -> Families -> Varieties from CLICS4 & MoEDict).
3. build_intra_family_graph_html: Separate Interactive Node-Edge Graph for Intra-Family
   Comparisons (Austronesian Formosan vs. ID/Malay from ABVD, Indo-European EN vs. FR,
   and Sinosphere Mandarin vs. Vietnamese).
4. build_detailed_anatomy_html: Medical-school editorial watercolor anatomical plate with
   millimeter-accurate clickable organ pins, original scripts across all 6 languages,
   4-script Chinese (Traditional/Simplified/Pinyin/Zhuyin), and TCM Suwen doctrine.
"""

from __future__ import annotations

import base64
import csv
import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

from src.zh_orthography import (
    ANATOMY_IPA_LEXICON,
    ORIG_SCRIPTS_BY_ORGAN,
    ZH_LOOKUP_BY_ORGAN,
    trace_primary_source,
)

FONT_SANS = '"Noto Sans", "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
FONT_SERIF = '"Noto Serif", "Noto Serif TC", "Songti TC", Georgia, "Times New Roman", serif'

# Gemstone-Inspired TCM Five-Element (五行) + Signature Themes
THEMES: dict[str, dict[str, str]] = {
    "signature": {
        "name": "Minh Huong Signature (紫晶琥珀 · Amethyst & Carnelian)",
        "bg": "#F6F2FA",
        "card": "#FCF9FF",
        "surface": "#FFFFFF",
        "ink": "#21162B",
        "muted": "#5E516B",
        "border": "#DDD0EA",
        "moc": "#5B2C6F",
        "hoa": "#C85A17",
        "gold": "#1F6B4B",
        "slate": "#4B3B60",
        "head_bg": "#ECE4F5",
    },
    "moc": {
        "name": "Mộc (木 · Emerald & Jade / 祖母綠・翡翠)",
        "bg": "#F1F7F4",
        "card": "#F9FDFA",
        "surface": "#FFFFFF",
        "ink": "#15261E",
        "muted": "#4B6357",
        "border": "#CBE0D5",
        "moc": "#1F6B4B",
        "hoa": "#3D8B68",
        "gold": "#B5892E",
        "slate": "#355E4D",
        "head_bg": "#E4F0EA",
    },
    "hoa": {
        "name": "Hỏa (火 · Ruby & Carnelian / 紅寶石・紅玉髓)",
        "bg": "#FBF4F1",
        "card": "#FFFBF8",
        "surface": "#FFFFFF",
        "ink": "#2A161A",
        "muted": "#6E5055",
        "border": "#E8CFCB",
        "moc": "#9B2C3E",
        "hoa": "#C95B2B",
        "gold": "#C48B28",
        "slate": "#6D466B",
        "head_bg": "#F4E5E1",
    },
    "tho": {
        "name": "Thổ (土 · Citrine & Amber / 黃水晶・琥珀)",
        "bg": "#F9F3E6",
        "card": "#FFFDF7",
        "surface": "#FFFFFF",
        "ink": "#2B2012",
        "muted": "#6B5A43",
        "border": "#E3D4B5",
        "moc": "#9E5E14",
        "hoa": "#C27A22",
        "gold": "#B8860B",
        "slate": "#5B5849",
        "head_bg": "#F1E6CE",
    },
    "kim": {
        "name": "Kim (金 · Moonstone & Pearl / 月光石・白水晶)",
        "bg": "#F7F9FC",
        "card": "#FFFFFF",
        "surface": "#FFFFFF",
        "ink": "#131C2B",
        "muted": "#4C5A6E",
        "border": "#CFD9E6",
        "moc": "#3D4E60",
        "hoa": "#9E7524",
        "gold": "#B48228",
        "slate": "#475569",
        "head_bg": "#ECF1F7",
    },
    "thuy": {
        "name": "Thủy (水 · Sapphire & Obsidian / 藍寶石・黑曜石)",
        "bg": "#121821",
        "card": "#1A2330",
        "surface": "#212D3D",
        "ink": "#F1F4F9",
        "muted": "#A9B8CC",
        "border": "#2F4054",
        "moc": "#4BA3B8",
        "hoa": "#E08A5A",
        "gold": "#D4AF37",
        "slate": "#8BA4C4",
        "head_bg": "#161E29",
    },
}
# Backward-compatible aliases
THEMES["hoa_moc"] = dict(THEMES["moc"])
THEMES["parchment"] = dict(THEMES["moc"])
THEMES["ivory"] = dict(THEMES["kim"])
THEMES["dark"] = dict(THEMES["thuy"])


def _safe_hex(val: str, fallback: str) -> str:
    s = str(val or "").strip()
    if len(s) == 7 and s.startswith("#") and all(c in "0123456789abcdefABCDEF" for c in s[1:]):
        return s.upper()
    return fallback


def _hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{max(0, min(255, r)):02X}{max(0, min(255, g)):02X}{max(0, min(255, b)):02X}"


def _mix_hex(h1: str, h2: str, t: float) -> str:
    r1, g1, b1 = _hex_to_rgb(h1)
    r2, g2, b2 = _hex_to_rgb(h2)
    return _rgb_to_hex(
        int(round(r1 + (r2 - r1) * t)),
        int(round(g1 + (g2 - g1) * t)),
        int(round(b1 + (b2 - b1) * t)),
    )


def _rel_luminance(h: str) -> float:
    def lin(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
    r, g, b = _hex_to_rgb(h)
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def _contrast_ratio(h1: str, h2: str) -> float:
    l1, l2 = _rel_luminance(h1), _rel_luminance(h2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def derive_accessible_palette(base_theme: dict[str, str], custom_colors: dict[str, str] | None = None) -> dict[str, str]:
    """WCAG 2.1 color-theory auto-contrast engine: pairs any custom background with high-contrast text, cards, and borders."""
    th = dict(base_theme)
    if not custom_colors:
        return th
    bg = _safe_hex(custom_colors.get("bg", th["bg"]), th["bg"])
    moc = _safe_hex(custom_colors.get("moc", th["moc"]), th["moc"])
    hoa = _safe_hex(custom_colors.get("hoa", th["hoa"]), th["hoa"])

    lum = _rel_luminance(bg)
    is_dark = lum < 0.28
    if is_dark:
        ink = "#F5F2FA"
        muted = "#BCB7C9"
        card = _mix_hex(bg, "#FFFFFF", 0.08)
        surface = _mix_hex(bg, "#FFFFFF", 0.14)
        border = _mix_hex(bg, "#FFFFFF", 0.24)
        head_bg = _mix_hex(bg, "#FFFFFF", 0.05)
        # Lift dark gemstone accents on dark backgrounds until WCAG AA (>= 4.5:1)
        for _ in range(8):
            if _contrast_ratio(moc, card) >= 4.5:
                break
            moc = _mix_hex(moc, "#FFFFFF", 0.18)
        for _ in range(8):
            if _contrast_ratio(hoa, card) >= 4.5:
                break
            hoa = _mix_hex(hoa, "#FFFFFF", 0.18)
    else:
        ink = "#1C1824"
        muted = "#5A5366"
        card = _mix_hex(bg, "#FFFFFF", 0.55)
        surface = "#FFFFFF"
        border = _mix_hex(bg, "#1C1824", 0.16)
        head_bg = _mix_hex(bg, "#1C1824", 0.06)
        # Deepen overly pale accents on light backgrounds until WCAG AA (>= 4.5:1)
        for _ in range(8):
            if _contrast_ratio(moc, card) >= 4.5:
                break
            moc = _mix_hex(moc, "#1C1824", 0.18)
        for _ in range(8):
            if _contrast_ratio(hoa, card) >= 4.5:
                break
            hoa = _mix_hex(hoa, "#1C1824", 0.18)

    th.update({
        "bg": bg,
        "card": card,
        "surface": surface,
        "ink": ink,
        "muted": muted,
        "border": border,
        "head_bg": head_bg,
        "moc": moc,
        "hoa": hoa,
    })
    return th


def _t(theme: str, custom_colors: dict[str, str] | None = None) -> dict[str, str]:
    base = dict(THEMES.get(theme, THEMES["signature"]))
    return derive_accessible_palette(base, custom_colors)


LANG_COLORS: dict[str, str] = {
    "Vietnamese": "#9B2C3E",
    "Mandarin": "#B87A14",
    "English": "#2E5A88",
    "French": "#5B2C6F",
    "Turkish": "#C85A17",
    "Indonesian": "#1F6B4B",
}


def _render_generic_node_edge_html(
    title: str,
    subtitle: str,
    nodes: list[dict[str, Any]],
    edges: list[dict[str, Any]],
    legend_items: list[tuple[str, str]],
    theme: str = "hoa_moc",
    custom_colors: dict[str, str] | None = None,
    view_w: int = 1160,
    view_h: int = 720,
) -> str:
    """Crisp, force-free interactive SVG Node-Edge Graph with layer filter & slidable sidebar."""
    th = _t(theme, custom_colors)
    payload = json.dumps({"nodes": nodes, "edges": edges}, ensure_ascii=False)
    groups = sorted({n.get("group", "") for n in nodes if n.get("group")})
    grp_opts = '<option value="">All Node Layers</option>' + "".join(
        f'<option value="{g}">{g}</option>' for g in groups
    )
    leg_html = "".join(
        f'<span class="leg"><span class="dot" style="background:{c};"></span>{lbl}</span>'
        for lbl, c in legend_items
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600;700&family=Noto+Sans+TC:wght@400;600;700&family=Noto+Serif:wght@600;700&family=Noto+Serif+TC:wght@600;700&display=swap" rel="stylesheet" />
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; background: {th['bg']}; color: {th['ink']};
    font-family: {FONT_SANS}; overflow: hidden;
  }}
  .app {{ display: flex; flex-direction: column; height: 100vh; min-height: 620px; }}
  .topbar {{
    background: {th['card']}; border-bottom: 1.5px solid {th['border']};
    padding: 10px 16px; display: flex; flex-wrap: wrap; align-items: center;
    justify-content: space-between; gap: 8px;
  }}
  .brand {{ font-family: {FONT_SERIF}; font-size: 15.5px; font-weight: 700; color: {th['moc']}; }}
  .brand small {{ display: block; font-family: {FONT_SANS}; font-size: 11.5px; font-weight: 400; color: {th['muted']}; }}
  .ctrl {{ display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }}
  .ctrl input, .ctrl select {{
    background: {th['surface']}; color: {th['ink']}; border: 1px solid {th['border']};
    border-radius: 6px; padding: 5px 8px; font-size: 12px; font-family: {FONT_SANS};
  }}
  .btn {{
    background: {th['surface']}; color: {th['ink']}; border: 1px solid {th['border']};
    border-radius: 6px; padding: 5px 10px; font-size: 11.5px; font-weight: 600; cursor: pointer;
  }}
  .btn.active {{ background: {th['moc']}; color: #FFF; border-color: {th['moc']}; }}
  .btn.reset {{ background: {th['hoa']}; color: #FFF; border-color: {th['hoa']}; }}
  .leg-bar {{
    background: {th['head_bg']}; padding: 5px 16px; display: flex; flex-wrap: wrap;
    gap: 14px; font-size: 11px; color: {th['muted']}; border-bottom: 1px solid {th['border']};
  }}
  .leg {{ display: inline-flex; align-items: center; gap: 5px; }}
  .dot {{ width: 10px; height: 10px; border-radius: 50%; display: inline-block; }}
  .stage {{ position: relative; flex: 1; overflow: auto; display: flex; justify-content: center; align-items: center; padding: 8px; }}
  svg {{ width: 100%; max-width: {view_w}px; height: auto; user-select: none; }}
  .g-node {{ cursor: pointer; transition: opacity 0.2s ease; }}
  .g-node:hover circle, .g-node:hover rect {{ stroke-width: 3; }}
  .g-edge {{ transition: opacity 0.2s ease, stroke-width 0.2s ease; }}
  .dim {{ opacity: 0.08 !important; }}
  .hide {{ display: none; }}
  .drawer {{
    position: absolute; top: 0; right: 0; width: 400px; max-width: 92vw; height: 100%;
    background: {th['card']}; border-left: 2px solid {th['moc']};
    box-shadow: -8px 0 26px rgba(0,0,0,0.22);
    transform: translateX(102%); transition: transform 0.22s ease;
    display: flex; flex-direction: column; z-index: 30;
  }}
  .drawer.open {{ transform: translateX(0); }}
  .d-head {{ padding: 12px 15px; background: {th['head_bg']}; border-bottom: 1px solid {th['border']}; display: flex; justify-content: space-between; gap: 8px; }}
  .d-title {{ font-family: {FONT_SERIF}; font-size: 15.5px; font-weight: 700; margin: 0; }}
  .d-sub {{ font-size: 11.5px; color: {th['muted']}; margin-top: 2px; }}
  .d-close {{ background: {th['surface']}; color: {th['ink']}; border: 1px solid {th['border']}; border-radius: 6px; width: 28px; height: 28px; font-size: 15px; font-weight: 700; cursor: pointer; }}
  .d-body {{ flex: 1; overflow-y: auto; padding: 13px 15px 24px; font-size: 12.5px; line-height: 1.52; }}
  .sec {{ font-size: 10.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; color: {th['moc']}; margin: 12px 0 5px; border-bottom: 1px solid {th['border']}; padding-bottom: 2px; }}
  .item-card {{ background: {th['surface']}; border: 1px solid {th['border']}; border-left: 3.5px solid {th['hoa']}; border-radius: 6px; padding: 7px 9px; margin-bottom: 6px; font-size: 12px; }}
</style>
</head>
<body>
<div class="app">
  <div class="topbar">
    <div class="brand">{title}<small>{subtitle}</small></div>
    <div class="ctrl">
      <select id="qGroup">{grp_opts}</select>
      <input id="qSearch" type="text" placeholder="Search node..." />
      <button id="btnMode" class="btn">Focus: Fade</button>
      <button id="btnReset" class="btn reset">Reset</button>
    </div>
  </div>
  <div class="leg-bar">{leg_html}<span style="margin-left:auto;">{len(nodes)} nodes · {len(edges)} edges · Click any node to spotlight &amp; open sidebar</span></div>
  <div class="stage">
    <svg id="graphSvg" viewBox="0 0 {view_w} {view_h}"></svg>
    <aside class="drawer" id="drawer">
      <div class="d-head">
        <div><h3 class="d-title" id="dTitle"></h3><div class="d-sub" id="dSub"></div></div>
        <button class="d-close" id="btnClose">&times;</button>
      </div>
      <div class="d-body" id="dBody"></div>
    </aside>
  </div>
</div>
<script>
const G = {payload};
const svgNS = "http://www.w3.org/2000/svg";
function sEl(tag, attrs) {{ const n = document.createElementNS(svgNS, tag); Object.entries(attrs || {{}}).forEach(([k, v]) => n.setAttribute(k, String(v))); return n; }}

let selectedId = null;
let hideMode = false;
let searchTerm = "";
let filterGroup = "";
const nodeMap = {{}};
G.nodes.forEach(n => {{ nodeMap[n.id] = n; }});

function draw() {{
  const svg = document.getElementById("graphSvg");
  svg.innerHTML = "";
  const gE = sEl("g"), gN = sEl("g");
  svg.appendChild(gE); svg.appendChild(gN);

  const conn = new Set();
  if (selectedId) {{
    conn.add(selectedId);
    G.edges.forEach(e => {{
      if (e.from === selectedId) conn.add(e.to);
      if (e.to === selectedId) conn.add(e.from);
    }});
  }}
  const q = searchTerm.trim().toLowerCase();

  G.edges.forEach(e => {{
    const a = nodeMap[e.from], b = nodeMap[e.to];
    if (!a || !b) return;
    const hit = !selectedId || (e.from === selectedId || e.to === selectedId);
    const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2 - 12;
    const p = sEl("path", {{
      d: `M ${{a.x}} ${{a.y}} Q ${{mx}} ${{my}}, ${{b.x}} ${{b.y}}`,
      fill: "none",
      stroke: e.color || "{th['muted']}",
      "stroke-width": hit && selectedId ? (e.width || 2.0) + 0.9 : (e.width || 1.25),
      "stroke-opacity": hit ? (selectedId ? 0.88 : 0.30) : 0.04,
      "stroke-dasharray": e.dashed ? "5,4" : "none",
      class: "g-edge" + (!hit && hideMode ? " hide" : ""),
    }});
    gE.appendChild(p);
  }});

  G.nodes.forEach(n => {{
    const matchSearch = !q || (n.label + " " + (n.sub || "") + " " + (n.group || "")).toLowerCase().includes(q);
    const matchGrp = !filterGroup || n.group === filterGroup;
    const keep = (!selectedId || conn.has(n.id)) && matchSearch && matchGrp;
    const g = sEl("g", {{ class: "g-node" + (!keep ? (hideMode ? " hide" : " dim") : "") }});
    const r = n.r || 20;
    if (n.shape === "pill") {{
      const w = n.w || 126, h = n.h || 30;
      g.appendChild(sEl("rect", {{
        x: n.x - w / 2, y: n.y - h / 2, width: w, height: h, rx: 7,
        fill: "{th['surface']}", stroke: n.color, "stroke-width": n.id === selectedId ? 3 : 1.6
      }}));
      g.appendChild(sEl("rect", {{ x: n.x - w / 2, y: n.y - h / 2, width: 4.5, height: h, rx: 2, fill: n.color }}));
      const t1 = sEl("text", {{ x: n.x + 2, y: n.y + (n.sub ? -1.5 : 3.5), "text-anchor": "middle", fill: "{th['ink']}", "font-size": 10.2, "font-weight": 700 }});
      t1.textContent = n.label;
      g.appendChild(t1);
      if (n.sub) {{
        const t2 = sEl("text", {{ x: n.x + 2, y: n.y + 10, "text-anchor": "middle", fill: "{th['muted']}", "font-size": 8.6 }});
        t2.textContent = n.sub;
        g.appendChild(t2);
      }}
    }} else {{
      g.appendChild(sEl("circle", {{
        cx: n.x, cy: n.y, r: r, fill: n.color,
        stroke: n.id === selectedId ? "{th['ink']}" : "{th['card']}", "stroke-width": n.id === selectedId ? 3.2 : 2
      }}));
      const t1 = sEl("text", {{ x: n.x, y: n.y + 3.5, "text-anchor": "middle", fill: "#FFFFFF", "font-size": r >= 26 ? 11 : 9.5, "font-weight": 700 }});
      t1.textContent = n.short || n.label;
      g.appendChild(t1);
      const t2 = sEl("text", {{ x: n.x, y: n.y + r + 12, "text-anchor": "middle", fill: "{th['ink']}", "font-size": 10, "font-weight": 600 }});
      t2.textContent = n.label;
      g.appendChild(t2);
    }}
    g.addEventListener("click", () => {{
      selectedId = (selectedId === n.id) ? null : n.id;
      if (selectedId) openSidebar(n); else document.getElementById("drawer").classList.remove("open");
      draw();
    }});
    gN.appendChild(g);
  }});
}}

function openSidebar(n) {{
  document.getElementById("dTitle").textContent = n.label;
  document.getElementById("dSub").textContent = (n.group || "") + (n.sub ? " | " + n.sub : "");
  const body = document.getElementById("dBody");
  body.innerHTML = "";
  if (n.summary) {{
    const p = document.createElement("div"); p.textContent = n.summary; body.appendChild(p);
  }}
  (n.sections || []).forEach(sec => {{
    const h = document.createElement("div"); h.className = "sec"; h.textContent = sec.title; body.appendChild(h);
    (sec.items || []).forEach(it => {{
      const c = document.createElement("div"); c.className = "item-card";
      if (typeof it === "string") {{ c.textContent = it; }}
      else {{
        const b = document.createElement("b"); b.textContent = it.head + " ";
        c.appendChild(b);
        c.appendChild(document.createTextNode(it.body || ""));
      }}
      body.appendChild(c);
    }});
  }});
  document.getElementById("drawer").classList.add("open");
}}

document.getElementById("qGroup").addEventListener("change", e => {{ filterGroup = e.target.value; draw(); }});
document.getElementById("qSearch").addEventListener("input", e => {{ searchTerm = e.target.value; draw(); }});
document.getElementById("btnMode").addEventListener("click", () => {{
  hideMode = !hideMode;
  const b = document.getElementById("btnMode");
  b.textContent = hideMode ? "Focus: Hide" : "Focus: Fade";
  b.classList.toggle("active", hideMode);
  draw();
}});
document.getElementById("btnReset").addEventListener("click", () => {{
  selectedId = null; searchTerm = ""; filterGroup = ""; hideMode = false;
  document.getElementById("qSearch").value = "";
  document.getElementById("qGroup").value = "";
  document.getElementById("btnMode").textContent = "Focus: Fade";
  document.getElementById("btnMode").classList.remove("active");
  document.getElementById("drawer").classList.remove("open");
  draw();
}});
document.getElementById("btnClose").addEventListener("click", () => {{
  selectedId = null; document.getElementById("drawer").classList.remove("open"); draw();
}});
draw();
</script>
</body>
</html>
"""


def build_node_edge_kg_html(
    curated_records: list[dict[str, Any]],
    cultural_list: list[dict[str, Any]],
    tcm_list: list[dict[str, Any]],
    theme: str = "hoa_moc",
    custom_colors: dict[str, str] | None = None,
) -> str:
    """
    Robust 42-node, 110+ edge Multi-Layer Interactive Knowledge Graph organized in 3 clear concentric rings:
      Ring 1 (Inner): 6 Languages & Philosophies
      Ring 2 (Middle): 11 Anatomical Organs (with original scripts across all 6 languages)
      Ring 3 (Outer): 11 Clinical TCM Suwen Anchors + 7 Semantic Domains + 7 Canonical Authors
    """
    th = _t(theme, custom_colors)
    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []

    cx, cy = 580, 360
    organs = ["HEART", "LIVER", "HEAD", "BELLY", "STOMACH", "INTESTINES", "GALLBLADDER", "SPLEEN", "LUNG", "KIDNEY", "BRAIN"]
    langs = ["Vietnamese", "Mandarin", "English", "French", "Turkish", "Indonesian"]

    # Ring 1: 6 Languages + Philosophies
    for i, lg in enumerate(langs):
        ang = -math.pi / 2 + i * (2 * math.pi / len(langs))
        x = round(cx + 125 * math.cos(ang), 1)
        y = round(cy + 100 * math.sin(ang), 1)
        recs = [r for r in curated_records if r.get("language") == lg]
        cult = next((c for c in cultural_list if c.get("language") == lg), {})
        nodes.append({
            "id": f"lang:{lg}",
            "label": lg,
            "short": lg[:2].upper(),
            "sub": "",
            "group": "Level 2: Language & Philosophy",
            "color": LANG_COLORS.get(lg, th["moc"]),
            "r": 24,
            "x": x,
            "y": y,
            "summary": cult.get("core_conceptual_paradigm", ""),
            "sections": [
                {"title": "TCM Boundary Statement", "items": [cult.get("tcm_boundary_statement", "")]},
                {
                    "title": f"All Curated {lg} Expressions ({len(recs)})",
                    "items": [
                        {"head": f"[{r.get('body_concept')}] {r.get('lexical_form')}", "body": f"({r.get('literal_gloss')}) -> {r.get('extended_meaning')}"}
                        for r in recs
                    ],
                },
            ],
        })

    # Ring 2: 11 Anatomical Organs
    for i, org in enumerate(organs):
        ang = -math.pi / 2 + i * (2 * math.pi / len(organs))
        x = round(cx + 285 * math.cos(ang), 1)
        y = round(cy + 205 * math.sin(ang), 1)
        recs = [r for r in curated_records if str(r.get("body_concept", "")).upper() == org]
        orig = ORIG_SCRIPTS_BY_ORGAN.get(org, {})
        orig_items = [f"{lg}: {orig[lg]}" for lg in langs if lg in orig]
        nodes.append({
            "id": f"org:{org}",
            "label": org,
            "sub": "",
            "group": "Level 1: Anatomical Organ",
            "color": th["hoa"] if org in ("HEART", "LIVER", "SPLEEN", "INTESTINES") else th["moc"],
            "shape": "pill",
            "w": 116,
            "h": 30,
            "x": x,
            "y": y,
            "summary": f"{org} links {len(recs)} curated cross-linguistic idioms across 6 languages.",
            "sections": [
                {"title": "Original Scripts Across All 6 Languages", "items": orig_items},
                {
                    "title": f"Curated Expressions ({len(recs)})",
                    "items": [
                        {"head": f"[{r.get('language')}] {r.get('lexical_form')}", "body": f"-> {r.get('extended_meaning')} ({trace_primary_source(str(r.get('period_and_source', '')), str(r.get('language', '')))})"}
                        for r in recs
                    ],
                },
            ],
        })
        for lg in langs:
            lg_recs = [r for r in recs if r.get("language") == lg]
            if lg_recs:
                is_trap = (org == "LIVER" and lg in ("Indonesian", "English", "French", "Turkish")) or (org == "SPLEEN" and lg in ("Mandarin", "English", "French")) or (org == "GALLBLADDER" and lg in ("English", "French"))
                edges.append({
                    "from": f"lang:{lg}",
                    "to": f"org:{org}",
                    "color": th["hoa"] if is_trap else LANG_COLORS.get(lg, th["moc"]),
                    "dashed": is_trap,
                    "width": 1.1 + 0.4 * len(lg_recs),
                })

    # Ring 3 (Outer): 11 TCM Suwen Anchors + 7 Semantic Domains + 7 Canonical Authors = 25 outer nodes
    outer_items: list[dict[str, Any]] = []
    for t in tcm_list:
        org = str(t.get("body_concept", "")).upper()
        zh = ZH_LOOKUP_BY_ORGAN.get(org, [])
        zh_line = f"{zh[0]['trad']} | {zh[0]['simp']} | {zh[0]['pinyin']} | {zh[0]['zhuyin']}" if zh else f"{t.get('chinese_term')} ({t.get('pinyin')})"
        outer_items.append({
            "id": f"tcm:{org}",
            "label": f"TCM {t.get('chinese_term')} {org}",
            "sub": str(t.get("pinyin", "")),
            "group": "Level 3: Clinical TCM Suwen",
            "color": th["hoa"],
            "link_to": [f"org:{org}"],
            "summary": f"{t.get('category')}: {', '.join(t.get('associated_functions', []))}. {t.get('tcm_doctrine_note', '')}",
            "sections": [
                {"title": "4-Script Chinese", "items": [zh_line]},
                {"title": "Source Anchor", "items": [str(t.get("source_anchor", ""))]},
            ],
        })

    dom_counts = Counter(str(r.get("semantic_domain", "emotion")) for r in curated_records)
    for dom, cnt in dom_counts.most_common(7):
        d_orgs = sorted({f"org:{str(r.get('body_concept','')).upper()}" for r in curated_records if r.get("semantic_domain") == dom})
        outer_items.append({
            "id": f"dom:{dom}",
            "label": dom.replace("_", " ").title(),
            "sub": "Domain",
            "group": "Semantic Domain Hub",
            "color": th["slate"],
            "link_to": d_orgs[:4],
            "summary": f"Semantic target domain attested in {cnt} curated cross-linguistic idioms.",
            "sections": [{"title": "Connected Organs", "items": [o.replace("org:", "") for o in d_orgs]}],
        })

    canon_authors = [
        ("Mencius (孟子)", "Mandarin", ["HEART", "HEAD"], "Mengzi 6A:15: 心之官則思"),
        ("Nguyễn Du", "Vietnamese", ["HEART", "LIVER", "INTESTINES"], "Truyện Kiều: lòng (122) vs. tim (0)"),
        ("Shakespeare", "English", ["HEART", "LIVER", "SPLEEN"], "Macbeth & King Lear: lily-livered"),
        ("Pascal & Descartes", "French", ["HEART", "HEAD", "GALLBLADDER"], "Pensées: Le cœur a ses raisons"),
        ("Yunus Emre", "Turkish", ["HEART", "LIVER"], "Divan: gönül as spiritual mirror"),
        ("Raja Ali Haji", "Indonesian", ["LIVER", "HEART"], "Gurindam Dua Belas: hati sovereign"),
        ("Huangdi Neijing", "Mandarin", ["HEART", "LIVER", "SPLEEN", "LUNG", "KIDNEY"], "Suwen Ch. 5, 8, 23"),
    ]
    for name, lg, a_orgs, note in canon_authors:
        outer_items.append({
            "id": f"auth:{name}",
            "label": name,
            "sub": lg,
            "group": "Canonical Author",
            "color": "#6B3FA0",
            "link_to": [f"lang:{lg}"] + [f"org:{o}" for o in a_orgs[:2]],
            "summary": note,
            "sections": [{"title": "Focal Organs in Corpus", "items": a_orgs}],
        })

    for idx, item in enumerate(outer_items):
        ang = -math.pi / 2 + idx * (2 * math.pi / len(outer_items))
        x = round(cx + 495 * math.cos(ang), 1)
        y = round(cy + 325 * math.sin(ang), 1)
        nodes.append({
            "id": item["id"],
            "label": item["label"],
            "sub": item["sub"],
            "group": item["group"],
            "color": item["color"],
            "shape": "pill",
            "w": 122,
            "h": 28,
            "x": x,
            "y": y,
            "summary": item["summary"],
            "sections": item["sections"],
        })
        for tgt in item["link_to"]:
            edges.append({"from": item["id"], "to": tgt, "color": item["color"], "width": 1.15})

    return _render_generic_node_edge_html(
        title="SOMINGUA Full Multi-Layer Node-Edge Knowledge Graph",
        subtitle="Robust 3-ring interactive network (6 Languages/Philosophies · 11 Organs · 11 TCM Suwen · 7 Domains · 7 Canonical Authors)",
        nodes=nodes,
        edges=edges,
        legend_items=[
            ("Level 1 Organs", th["moc"]),
            ("Level 2 Languages", th["gold"]),
            ("Level 3 TCM Suwen / Divergences", th["hoa"]),
            ("Semantic Domains", th["slate"]),
            ("Canonical Authors", "#6B3FA0"),
        ],
        theme=theme,
        custom_colors=custom_colors,
        view_w=1160,
        view_h=720,
    )


def build_intra_nation_graph_html(theme: str = "hoa_moc", custom_colors: dict[str, str] | None = None) -> str:
    """Dedicated Interactive Node-Edge Graph for Intra-National Comparisons (India, Vietnam, Taiwan)."""
    data_dir = Path(__file__).resolve().parent.parent / "data"
    clics_p = data_dir / "clics4_anatomical_forms.csv"

    nations = {
        "India": {"lat": (8.0, 35.0), "lon": (68.0, 97.0), "x": 200, "y": 140, "color": "#B85D3B",
                  "desc": "Multi-family subcontinent (Indo-Aryan, Dravidian, Sino-Tibetan, Austroasiatic, Kusunda, Great Andamanese) showing coexisting organ-emotion systems inside one nation."},
        "Vietnam": {"lat": (8.5, 23.5), "lon": (102.0, 109.5), "x": 580, "y": 140, "color": "#8B2635",
                    "desc": "Mainland Southeast Asian convergence zone (Austroasiatic, Sino-Tibetan, Tai-Kadai, Hmong-Mien, Austronesian) where native Vietic lòng (𢚸)/bụng (腹)/ruột (腸) coexists with Sinitic tâm (心)/can (肝)."},
        "Taiwan": {"lat": (21.8, 25.4), "lon": (119.5, 122.2), "x": 960, "y": 140, "color": "#2D5A3D",
                   "desc": "Austronesian homeland (Formosan languages preserving 10-15 cognate sets per organ) alongside Taiwan Mandarin (MoEDict: 86% non-TCM idioms)."},
    }

    fam_counts: dict[str, Counter[str]] = {k: Counter() for k in nations}
    fam_samples: dict[tuple[str, str], list[str]] = {}
    if clics_p.exists():
        with clics_p.open("r", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                try:
                    lat, lon = float(r.get("Latitude") or 999), float(r.get("Longitude") or 999)
                except ValueError:
                    continue
                fam = (r.get("Family") or "Other").strip()
                if fam == "aust1305":
                    fam = "Austronesian"
                elif fam == "taik1256":
                    fam = "Tai-Kadai"
                lname = (r.get("Language_Name") or "").strip()
                concept = (r.get("Concepticon_Gloss") or "").strip()
                form = (r.get("Form") or "").strip()
                for nk, cfg in nations.items():
                    if cfg["lat"][0] <= lat <= cfg["lat"][1] and cfg["lon"][0] <= lon <= cfg["lon"][1]:
                        fam_counts[nk][fam] += 1
                        key = (nk, fam)
                        if len(fam_samples.get(key, [])) < 8 and lname and form:
                            fam_samples.setdefault(key, []).append(f"{lname}: {concept} = '{form}'")

    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []

    for nk, cfg in nations.items():
        tot = sum(fam_counts[nk].values())
        top_fams = fam_counts[nk].most_common(4)
        if nk == "Taiwan":
            top_fams.append(("Mandarin (MoEDict)", 50))
        nodes.append({
            "id": f"nat:{nk}",
            "label": nk,
            "short": nk[:2].upper(),
            "sub": f"{tot} CLICS4 forms",
            "group": "Intra-National Hub",
            "color": cfg["color"],
            "r": 32,
            "x": cfg["x"],
            "y": cfg["y"],
            "summary": cfg["desc"],
            "sections": [{"title": "Constituent Language Families", "items": [f"{f}: {c} forms" for f, c in top_fams]}],
        })
        span = 300
        for idx, (fam, cnt) in enumerate(top_fams):
            fx = cfg["x"] - span / 2 + (idx + 0.5) * (span / max(1, len(top_fams)))
            fy = 350 + (idx % 2) * 85
            fid = f"nf:{nk}:{fam}"
            samples = fam_samples.get((nk, fam), [])
            if fam == "Mandarin (MoEDict)":
                samples = [
                    "發脾氣 / 发脾气 · fā píqì · ㄈㄚ ㄆㄧˊ ㄑㄧˋ (anger, non-TCM)",
                    "心 / 心 · xīn · ㄒㄧㄣ (heart-mind; 86% of 50 idioms non-TCM)",
                ]
            nodes.append({
                "id": fid,
                "label": fam,
                "sub": f"{cnt} forms ({nk})",
                "group": f"Family in {nk}",
                "color": cfg["color"],
                "shape": "pill",
                "w": 150,
                "h": 34,
                "x": round(fx, 1),
                "y": fy,
                "summary": f"{fam} contributes {cnt} anatomical records within {nk}.",
                "sections": [{"title": "Attested Varieties & Forms (CLICS4 / MoEDict)", "items": samples or ["Verified in CLICS4 anatomical corpus."]}],
            })
            edges.append({"from": f"nat:{nk}", "to": fid, "color": cfg["color"], "width": 2.2})

    return _render_generic_node_edge_html(
        title="Intra-National Typology Graph (India vs. Vietnam vs. Taiwan)",
        subtitle="Comparing genealogical diversity & areal convergence within single nation-states (CLICS4 + Taiwan MoEDict)",
        nodes=nodes,
        edges=edges,
        legend_items=[("India (6+ families)", "#B85D3B"), ("Vietnam (5 families)", "#8B2635"), ("Taiwan (Formosan + MoEDict)", "#2D5A3D")],
        theme=theme,
        custom_colors=custom_colors,
        view_w=1160,
        view_h=510,
    )


def build_intra_family_graph_html(theme: str = "hoa_moc", custom_colors: dict[str, str] | None = None) -> str:
    """Dedicated Interactive Node-Edge Graph for Intra-Family Comparisons (ABVD Austronesian, Indo-European, Sinosphere)."""
    nodes = [
        {"id": "fam:AN", "label": "Austronesian Family", "short": "AN", "sub": "Austronesian", "group": "Language Family Hub", "color": "#2D5A3D", "r": 32, "x": 200, "y": 135,
         "summary": "Compares Taiwan Formosan homeland languages (80 varieties, 10-15 cognate sets/organ) against Malayo-Polynesian Indonesian/Malay (1-3 cognate sets/organ).",
         "sections": [{"title": "Key Empirical Finding", "items": ["LIVER: 15 Formosan cognate sets vs. 1 Indonesian/Malay (*qatey -> hati / هاتي).", "INTESTINES/BELLY enriched (OR = 3.502); STOMACH/BELLY depleted (OR = 0.078)."]}]},
        {"id": "fam:IE", "label": "Indo-European Family", "short": "IE", "sub": "Germanic vs Romance", "group": "Language Family Hub", "color": "#355C7D", "r": 32, "x": 580, "y": 135,
         "summary": "Compares English (West Germanic) and French (Romance), both shaped by Greco-Roman Galenic humorism and 17th-c. Cartesian/Pascalian dualism.",
         "sections": [{"title": "Key Empirical Finding", "items": ["Both preserve humoral spleen/bile idioms (vent one's spleen, se faire de la bile) independent of TCM.", "English elevates gut/stomach resilience; French centers on moraliste cœur & tête."]}]},
        {"id": "fam:SINO", "label": "Sinosphere Contact", "short": "SN", "sub": "Sinitic + Vietic", "group": "Areal Contact Hub", "color": "#C48B28", "r": 32, "x": 960, "y": 135,
         "summary": "Compares Mandarin (Sino-Tibetan) with Vietnamese (Austroasiatic) across shared Literary Sinitic vocabulary vs. resilient native organ seats.",
         "sections": [{"title": "Key Empirical Finding", "items": ["Truyện Kiều (2,605 lines): native lòng (𢚸, 122) vs. Sino-VI tâm (心, 16) vs. anatomical tim (0).", "Taiwan MoEDict (50 Mandarin idioms): 86% carry no TCM medical label."]}]},

        {"id": "br:Formosan", "label": "Taiwan Formosan", "sub": "Taiwan Homeland", "group": "Austronesian Homeland", "color": "#2D5A3D", "shape": "pill", "w": 175, "h": 38, "x": 120, "y": 325,
         "summary": "80 Formosan varieties in Taiwan preserve deep primary-branch cognate diversity across HEAD (13), BELLY (15), LIVER (15), INTESTINES (12), THINK (13).",
         "sections": [{"title": "ABVD Cognate Counts", "items": ["LIVER: 15 cognate sets", "BELLY: 15 cognate sets", "HEAD: 13 cognate sets", "THINK: 13 cognate sets"]}]},
        {"id": "br:IDMalay", "label": "Indonesian / Malay", "sub": "hati (هاتي)", "group": "Malayo-Polynesian Dispersal", "color": "#52796F", "shape": "pill", "w": 175, "h": 38, "x": 295, "y": 415,
         "summary": "Rapid Malayo-Polynesian expansion consolidated *qatey (hati / Jawi هاتي, liver) as the pan-archipelagic seat of emotion, conscience (hati nurani), and Malay adab ethics.",
         "sections": [{"title": "Original Script & Expressions", "items": ["sakit hati (Jawi: ساكيت هاتي = hurt feelings)", "hati nurani (conscience)", "buah hati (sweetheart)"]}]},

        {"id": "br:EN", "label": "English (Germanic)", "sub": "West Germanic", "group": "Indo-European Branch", "color": "#355C7D", "shape": "pill", "w": 170, "h": 38, "x": 495, "y": 325,
         "summary": "Early Modern English preserved Galenic four-humor metaphors (lily-livered, vent one's spleen) before shifting toward Cartesian Head/Heart + Gut instinct.",
         "sections": [{"title": "Primary Corpus Highlights", "items": ["Shakespeare (5 plays): HEART 170, HEAD 74, BRAIN 26, GALL 11, LIVER 9, SPLEEN 4."]}]},
        {"id": "br:FR", "label": "French (Romance)", "sub": "Moraliste Cœur & Bile", "group": "Indo-European Branch", "color": "#6D466B", "shape": "pill", "w": 170, "h": 38, "x": 665, "y": 415,
         "summary": "French pairs Pascalian/Cartesian cœur-raison polarity with humoral bile (se faire de la bile) and load-bearing reins (avoir les reins solides).",
         "sections": [{"title": "Primary Corpus Highlights", "items": ["La Fontaine Fables & Victor Hugo: high cœur/tête density; 0 classical liver emotion hits."]}]},

        {"id": "br:ZH", "label": "Mandarin (Sinitic)", "sub": "Sinitic Core", "group": "Sinosphere Core", "color": "#C48B28", "shape": "pill", "w": 175, "h": 38, "x": 875, "y": 325,
         "summary": "Holistic heart-mind (心 / 心 · xīn · ㄒㄧㄣ) rooted in Pre-Qin Confucian-Daoist philosophy; everyday idioms like 發脾氣 (发脾气 · fā píqì · ㄈㄚ ㄆㄧˊ ㄑㄧˋ) diverge from TCM Spleen-Pensiveness.",
         "sections": [{"title": "4-Script Examples", "items": ["心 | 心 | xīn | ㄒㄧㄣ (heart-mind)", "發脾氣 | 发脾气 | fā píqì | ㄈㄚ ㄆㄧˊ ㄑㄧˋ (lose temper ≠ TCM)"]}]},
        {"id": "br:VI", "label": "Vietnamese (Vietic)", "sub": "Vietic · lòng (𢚸)", "group": "Sinosphere Contact", "color": "#8B2635", "shape": "pill", "w": 175, "h": 38, "x": 1040, "y": 415,
         "summary": "Millennium-long contact layered Sino-Vietnamese tâm (心) and can/gan (肝) over an unshakeable native Austroasiatic visceral core (lòng 𢚸, bụng 腹, ruột 腸).",
         "sections": [{"title": "Truyện Kiều Full Parse (2,605 lines)", "items": ["lòng (𢚸): 122 lines", "đầu (頭): 32 lines", "tâm (心): 16 lines", "ruột (腸): 12 lines", "gan (肝): 10 lines", "tim (anatomical heart): 0 lines"]}]},
    ]
    edges = [
        {"from": "fam:AN", "to": "br:Formosan", "color": "#2D5A3D", "width": 2.6},
        {"from": "fam:AN", "to": "br:IDMalay", "color": "#52796F", "width": 2.6},
        {"from": "br:Formosan", "to": "br:IDMalay", "color": "#2D5A3D", "dashed": True, "width": 1.8},
        {"from": "fam:IE", "to": "br:EN", "color": "#355C7D", "width": 2.6},
        {"from": "fam:IE", "to": "br:FR", "color": "#6D466B", "width": 2.6},
        {"from": "br:EN", "to": "br:FR", "color": "#4A5D6A", "dashed": True, "width": 1.8},
        {"from": "fam:SINO", "to": "br:ZH", "color": "#C48B28", "width": 2.6},
        {"from": "fam:SINO", "to": "br:VI", "color": "#8B2635", "width": 2.6},
        {"from": "br:ZH", "to": "br:VI", "color": "#C48B28", "dashed": True, "width": 1.8},
    ]

    return _render_generic_node_edge_html(
        title="Intra-Family & Contact Typology Graph (ABVD, Indo-European & Sinosphere)",
        subtitle="Comparing cognate diversity and semantic divergence within language families and contact zones",
        nodes=nodes,
        edges=edges,
        legend_items=[
            ("Austronesian (ABVD)", "#2D5A3D"),
            ("Indo-European (EN vs FR)", "#355C7D"),
            ("Sinosphere Contact (ZH vs VI)", "#C48B28"),
        ],
        theme=theme,
        custom_colors=custom_colors,
        view_w=1160,
        view_h=510,
    )


def build_detailed_anatomy_html(
    curated_records: list[dict[str, Any]],
    tcm_list: list[dict[str, Any]],
    theme: str = "hoa_moc",
    custom_colors: dict[str, str] | None = None,
) -> str:
    """
    Medical-School Editorial Watercolor Human Anatomy Plate (non-scary, classic Netter style)
    with millimeter-accurate clickable organ pins displaying original scripts across all 6
    languages, 4-script Chinese (Traditional/Simplified/Pinyin/Zhuyin), and TCM Suwen doctrine.
    """
    th = _t(theme, custom_colors)
    img_path = Path(__file__).resolve().parent.parent / "figures" / "somingua_anatomy_plate_web.jpg"
    img_b64 = ""
    if img_path.exists():
        img_b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")

    by_org: dict[str, list[dict[str, str]]] = {}
    for r in curated_records:
        o = str(r.get("body_concept", "")).upper()
        by_org.setdefault(o, []).append({
            "lang": str(r.get("language", "")),
            "form": str(r.get("lexical_form", "")),
            "gloss": str(r.get("literal_gloss", "")),
            "meaning": str(r.get("extended_meaning", "")),
            "level": str(r.get("analytical_level", "")),
        })
    tcm_map = {
        str(t.get("body_concept", "")).upper(): {
            "term": str(t.get("chinese_term", "")),
            "pinyin": str(t.get("pinyin", "")),
            "phase": str(t.get("five_phase", "")),
            "paired": str(t.get("paired_organ", "")),
            "emotion": str(t.get("classical_emotion", "")),
            "fn": ", ".join(t.get("associated_functions", []) or []),
            "note": str(t.get("tcm_doctrine_note", "")),
        }
        for t in tcm_list
    }
    # Link INTESTINES pin to both TCM Fu organs: Small Intestine (小腸, Fire) & Large Intestine (大腸, Metal)
    if "INTESTINES" not in tcm_map:
        sm = tcm_map.get("INTESTINES (SMALL)", {})
        lg = tcm_map.get("INTESTINES (LARGE)", {})
        tcm_map["INTESTINES"] = {
            "term": f"{sm.get('term', '小腸')} / {lg.get('term', '大腸')}",
            "pinyin": f"{sm.get('pinyin', 'xiǎocháng')} / {lg.get('pinyin', 'dàcháng')}",
            "phase": "Fire (火, Small Intestine) & Metal (金, Large Intestine)",
            "paired": "HEART (心) & LUNG (肺)",
            "emotion": "Paired Fǔ organs (Heart: joy 喜 / Lung: grief 憂·悲)",
            "fn": "; ".join(x for x in [sm.get("fn", ""), lg.get("fn", "")] if x),
            "note": " ".join(x for x in [sm.get("note", ""), lg.get("note", "")] if x),
        }
    tcm_map.setdefault("BRAIN", {
        "term": "腦 (髓海)",
        "pinyin": "nǎo (suǐhǎi)",
        "fn": "Extraordinary Fu (奇恆之腑); Sea of Marrow",
        "note": "In classical Huangdi Neijing Suwen, consciousness and thought (神/思) reside in the Heart (心), while Brain (腦) is classified as an Extraordinary Fu ('Sea of Marrow', 髓海).",
    })
    tcm_map.setdefault("HEAD", {
        "term": "頭 (諸陽之會)",
        "pinyin": "tóu",
        "fn": "Meeting place of all Yang meridians (諸陽之會)",
        "note": "Classical TCM views the Head as the convergence of Yang channels rather than the sole cognitive seat; everyday rational-head metaphors reflect cross-linguistic embodied usage.",
    })

    # Exact calibrated % coordinates covering ALL 11 curated anatomical concepts (600x800 plate)
    # Every pin displays both TCM/Chinese character and English name
    pins = [
        ("HEAD", "頭 Head", "頭 · Head (諸陽之會)", 50.0, 7.2, th["slate"]),
        ("BRAIN", "腦 Brain", "腦 · Brain (奇恆之腑 · 髓海 Sea of Marrow)", 50.0, 14.8, "#4A5D6A"),
        ("LUNG", "肺 Lung", "肺 · Lung (五臟 · 金 Metal)", 37.5, 49.5, "#52796F"),
        ("HEART", "心 Heart", "心 · Heart (五臟 · 火 Fire)", 53.0, 54.5, th["hoa"]),
        ("LIVER", "肝 Liver", "肝 · Liver (五臟 · 木 Wood)", 38.5, 64.2, "#A84A32"),
        ("GALLBLADDER", "膽 Gallbladder", "膽 · Gallbladder (六腑 · 木 Wood)", 41.5, 70.3, th["moc"]),
        ("STOMACH", "胃 Stomach", "胃 · Stomach (六腑 · 土 Earth)", 56.5, 68.5, th["gold"]),
        ("SPLEEN", "脾 Spleen", "脾 · Spleen (五臟 · 土 Earth)", 65.5, 67.8, "#6D466B"),
        ("KIDNEY", "腎 Kidney", "腎 · Kidney (五臟 · 水 Water)", 36.5, 76.2, th["slate"]),
        ("INTESTINES", "腸 Intestines", "大腸/小腸 · Intestines (六腑)", 50.5, 82.8, "#B85D3B"),
        ("BELLY", "腹 Belly", "腹 · Belly / Abdomen (中下焦)", 50.0, 90.8, th["moc"]),
    ]
    pin_html = "".join(
        f'<button class="pin" id="pin-{k}" style="left:{x}%;top:{y}%;--c:{col};" '
        f'onclick="selectOrgan(\'{k}\')" title="{title}"><span>{badge}</span></button>'
        for k, badge, title, x, y, col in pins
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600;700&family=Noto+Sans+TC:wght@400;600;700&family=Noto+Serif:wght@600;700&family=Noto+Serif+TC:wght@600;700&display=swap" rel="stylesheet" />
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: {FONT_SANS}; background: {th['bg']}; color: {th['ink']}; }}
  .wrap {{
    display: grid; grid-template-columns: 390px 1fr; gap: 18px;
    background: {th['card']}; border: 1.5px solid {th['border']}; border-radius: 12px; padding: 14px;
  }}
  .plate-box {{
    display: flex; flex-direction: column; align-items: center;
    background: #F6F2EB; border: 1px solid {th['border']}; border-radius: 10px; padding: 10px;
  }}
  .plate-hdr {{
    font-family: {FONT_SERIF}; font-weight: 700; color: #2D5A3D; font-size: 13.5px; margin-bottom: 2px;
  }}
  .plate-sub {{ font-size: 11px; color: #5A645E; margin-bottom: 8px; }}
  .plate-stage {{
    position: relative; width: 350px; aspect-ratio: 3 / 4; border-radius: 8px; overflow: hidden;
    box-shadow: 0 3px 14px rgba(28,36,32,0.12);
  }}
  .plate-stage img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .pin {{
    position: absolute; transform: translate(-50%, -50%);
    background: rgba(255,255,255,0.92); color: #1C2420;
    border: 2px solid var(--c); border-radius: 999px;
    padding: 2px 7px; font-size: 9.5px; font-weight: 700;
    cursor: pointer; box-shadow: 0 2px 6px rgba(0,0,0,0.22);
    transition: transform 0.14s ease, background 0.14s ease, color 0.14s ease;
    white-space: nowrap;
  }}
  .pin:hover, .pin.active {{
    background: var(--c); color: #FFFFFF; transform: translate(-50%, -50%) scale(1.12); z-index: 10;
  }}
  .panel {{ max-height: 525px; overflow-y: auto; padding: 4px 10px; }}
  .panel h3 {{ margin: 0 0 6px; color: {th['moc']}; font-family: {FONT_SERIF}; font-size: 17px; }}
  .tcm {{ background: {th['surface']}; border: 1px solid {th['border']}; border-left: 4px solid {th['hoa']}; padding: 8px 10px; border-radius: 6px; margin-bottom: 9px; font-size: 12.2px; }}
  .script-box {{ background: {th['surface']}; border: 1px solid {th['border']}; border-left: 4px solid {th['gold']}; padding: 8px 10px; border-radius: 6px; margin-bottom: 9px; font-size: 11.8px; line-height: 1.5; }}
  .ecard {{ background: {th['surface']}; border: 1px solid {th['border']}; border-left: 3.5px solid {th['moc']}; border-radius: 6px; padding: 7px 10px; margin-bottom: 6px; font-size: 12.2px; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="plate-box">
    <div class="plate-hdr">TCM Zang-Fu (五臟六腑) &amp; Anatomical Atlas</div>
    <div class="plate-sub">Faceless anterior torso · Click any Zang-Fu organ pin for 6 original scripts, TCM Suwen &amp; idioms</div>
    <div class="plate-stage">
      <img src="data:image/jpeg;base64,{img_b64}" alt="Medical-school anterior human anatomy plate" />
      {pin_html}
    </div>
  </div>
  <div class="panel" id="orgPanel"></div>
</div>
<script>
  const DATA = {json.dumps(by_org, ensure_ascii=False)};
  const TCM = {json.dumps(tcm_map, ensure_ascii=False)};
  const ORIG = {json.dumps(ORIG_SCRIPTS_BY_ORGAN, ensure_ascii=False)};
const IPA = {json.dumps(ANATOMY_IPA_LEXICON, ensure_ascii=False)};
  const ZH = {json.dumps(ZH_LOOKUP_BY_ORGAN, ensure_ascii=False)};

  function selectOrgan(key) {{
    document.querySelectorAll('.pin').forEach(b => b.classList.remove('active'));
    const pBtn = document.getElementById('pin-' + key);
    if (pBtn) pBtn.classList.add('active');

    const items = (key === 'HEAD') ? (DATA['HEAD'] || []).concat(DATA['BRAIN'] || []) : (DATA[key] || []);
    const p = document.getElementById('orgPanel');
    p.innerHTML = '';
    const h = document.createElement('h3');
    h.textContent = key + ' (' + items.length + ' Curated Cross-Linguistic Expressions)';
    p.appendChild(h);

    if (TCM[key]) {{
      const tb = document.createElement('div'); tb.className = 'tcm';
      const b = document.createElement('b'); b.textContent = 'Level 3 TCM Suwen (' + TCM[key].term + ' ' + TCM[key].pinyin + '): ';
      tb.appendChild(b);
      if (TCM[key].phase) {{
        const wx = document.createElement('div');
        wx.style.margin = '4px 0'; wx.style.fontWeight = '600'; wx.style.fontSize = '11.5px';
        wx.textContent = 'Five Phase (五行): ' + TCM[key].phase + (TCM[key].paired ? '  |  Paired Organ: ' + TCM[key].paired : '') + (TCM[key].emotion ? '  |  Classical Emotion (五志): ' + TCM[key].emotion : '');
        tb.appendChild(wx);
      }}
      tb.appendChild(document.createTextNode(TCM[key].fn + '. ' + TCM[key].note));
      p.appendChild(tb);
    }}
    if (ORIG[key]) {{
      const sb = document.createElement('div'); sb.className = 'script-box';
      const b = document.createElement('b'); b.textContent = 'Original Scripts Across All 6 Languages:';
      sb.appendChild(b);
      ['Vietnamese', 'Mandarin', 'English', 'French', 'Turkish', 'Indonesian'].forEach(lg => {{
        if (!ORIG[key][lg]) return;
        const d = document.createElement('div');
        const lb = document.createElement('b'); lb.textContent = lg + ': ';
        d.appendChild(lb);
        d.appendChild(document.createTextNode(ORIG[key][lg]));
        sb.appendChild(d);
      }});
      p.appendChild(sb);
    }}
    items.forEach(it => {{
      const c = document.createElement('div'); c.className = 'ecard';
      const top = document.createElement('div'); top.style.fontWeight = '700';
      top.textContent = '[' + it.lang + '] ' + it.form + ' ("' + it.gloss + '")';
      const mid = document.createElement('div'); mid.textContent = it.meaning;
      const bot = document.createElement('div'); bot.style.fontSize = '11px'; bot.style.opacity = '0.75'; bot.textContent = it.level;
      c.appendChild(top); c.appendChild(mid); c.appendChild(bot);
      p.appendChild(c);
    }});
  }}
  selectOrgan('LIVER');
</script>
</body>
</html>
"""


def build_wuxing_cycle_html(
    tcm_list: list[dict],
    theme: str = "amethyst",
    custom_colors: dict[str, str] | None = None,
) -> str:
    """Interactive clickable SVG Wu Xing (Five Phases) Generating + Controlling cycle diagram."""
    th = _t(theme, custom_colors)
    wuxing_data = [
        {
            "key": "WOOD", "zh": "木", "en": "WOOD", "color": "#2D5A3D", "fill": "#ECFDF5",
            "x": 225, "y": 78,
            "zang": "Liver (肝, TCM_02)", "fu": "Gallbladder (膽, TCM_07)", "short_org": "Liver · Gallbladder", "short_emo": "Anger (怒)",
            "emotion": "Anger (怒, nù); Gallbladder: Decisiveness (決斷)",
            "generates": "Fire (火) — Wood feeds Fire",
            "controls": "Earth (土) — Wood parts Earth",
            "meta": "Spring · East · Eyes · Wind · Sour",
            "suwen": "Huangdi Neijing Suwen, Ch. 5 & Ch. 8",
            "divergence": "Vietnamese (gan dạ) and Indonesian (besar hati) map Liver to courage and broad affect rather than anger alone; Mandarin assigns courage to Gallbladder (膽量)."
        },
        {
            "key": "FIRE", "zh": "火", "en": "FIRE", "color": "#991B1B", "fill": "#FDF2F4",
            "x": 368, "y": 182,
            "zang": "Heart (心, TCM_01)", "fu": "Small Intestine (小腸, TCM_08) & Triple Burner (三焦, TCM_11)", "short_org": "Heart · Sm. Intestine", "short_emo": "Joy (喜)",
            "emotion": "Joy (喜, xǐ); Mental Consciousness (神)",
            "generates": "Earth (土) — Fire creates Ash/Earth",
            "controls": "Metal (金) — Fire melts Metal",
            "meta": "Summer · South · Tongue · Heat · Bitter",
            "suwen": "Huangdi Neijing Suwen, Ch. 5 & Ch. 8",
            "divergence": "Everyday Mandarin (心), English (heart), and French (cœur) treat Heart as a general seat of sorrow, love, and moral conscience rather than joy specifically."
        },
        {
            "key": "EARTH", "zh": "土", "en": "EARTH", "color": "#B45309", "fill": "#FFFBEB",
            "x": 313, "y": 348,
            "zang": "Spleen (脾, TCM_03)", "fu": "Stomach (胃, TCM_06)", "short_org": "Spleen · Stomach", "short_emo": "Pensiveness (思)",
            "emotion": "Pensiveness / Overthinking (思, sī)",
            "generates": "Metal (金) — Earth bears Metal",
            "controls": "Water (水) — Earth dams Water",
            "meta": "Late Summer · Center · Mouth · Dampness · Sweet",
            "suwen": "Huangdi Neijing Suwen, Ch. 5 & Ch. 8",
            "divergence": "Colloquial Mandarin fā píqi (發脾氣) and English vent one's spleen express anger or temper, directly contradicting classical Suwen pensiveness."
        },
        {
            "key": "METAL", "zh": "金", "en": "METAL", "color": "#475569", "fill": "#F1F5F9",
            "x": 137, "y": 348,
            "zang": "Lung (肺, TCM_04)", "fu": "Large Intestine (大腸, TCM_09)", "short_org": "Lung · Lg. Intestine", "short_emo": "Grief (憂·悲)",
            "emotion": "Grief / Sadness (憂·悲, yōu / bēi)",
            "generates": "Water (水) — Metal collects Water",
            "controls": "Wood (木) — Metal chops Wood",
            "meta": "Autumn · West · Nose · Dryness · Pungent",
            "suwen": "Huangdi Neijing Suwen, Ch. 5 & Ch. 8",
            "divergence": "Everyday Mandarin (斷腸) and Vietnamese (đứt ruột) localize acute grief in the intestines or heart (đau lòng); Turkish ciğeri yanmak links grief to liver/lung."
        },
        {
            "key": "WATER", "zh": "水", "en": "WATER", "color": "#1E3A5F", "fill": "#EFF6FF",
            "x": 82, "y": 182,
            "zang": "Kidney (腎, TCM_05)", "fu": "Bladder (膀胱, TCM_10)", "short_org": "Kidney · Bladder", "short_emo": "Fear (恐)",
            "emotion": "Fear / Fright (恐, kǒng); Will (志, zhì)",
            "generates": "Wood (木) — Water nourishes Wood",
            "controls": "Fire (火) — Water quenches Fire",
            "meta": "Winter · North · Ears · Cold · Salty",
            "suwen": "Huangdi Neijing Suwen, Ch. 5 & Ch. 8",
            "divergence": "Kidney remains overwhelmingly anatomical or clinical across all six everyday corpora (zero everyday emotional idioms in Vietnamese, English, French, and Indonesian)."
        },
    ]
    import json as _json
    data_js = _json.dumps(wuxing_data, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: {FONT_SANS}; background: transparent; color: {th['ink']}; }}
  .wx-wrap {{
    display: grid; grid-template-columns: 455px 1fr; gap: 18px; align-items: center;
    background: {th['card']}; border: 1.5px solid {th['border']}; border-radius: 14px; padding: 14px 18px;
  }}
  @media (max-width: 820px) {{ .wx-wrap {{ grid-template-columns: 1fr; }} }}
  .wx-svg-box {{ display: flex; flex-direction: column; align-items: center; }}
  .wx-svg-box svg text {{ font-style: normal; }}
  .wx-node {{ cursor: pointer; transition: transform 0.16s ease; transform-box: fill-box; transform-origin: center; }}
  .wx-node:hover {{ transform: scale(1.06); }}
  .wx-node.active circle.main {{ stroke-width: 4.2; filter: drop-shadow(0 3px 8px rgba(0,0,0,0.18)); }}
  .wx-legend {{ display: flex; gap: 16px; font-size: 11.5px; color: {th['muted']}; margin-top: 2px; flex-wrap: wrap; justify-content: center; }}
  .wx-detail {{
    background: {th['bg']}; border: 1px solid {th['border']}; border-radius: 12px;
    padding: 16px 18px; min-height: 365px; display: flex; flex-direction: column; justify-content: space-between;
  }}
  .wx-badge {{
    display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 11.5px; font-weight: 700;
    color: #fff; margin-bottom: 8px;
  }}
  .wx-title {{ font-family: {FONT_SERIF}; font-size: 20px; font-weight: 700; margin: 0 0 10px 0; }}
  .wx-row {{ margin: 5px 0; font-size: 13px; line-height: 1.48; }}
  .wx-div {{
    margin-top: 12px; padding: 10px 12px; border-radius: 8px; border-left: 4px solid #8B2635;
    background: rgba(139,38,53,0.07); font-size: 12.6px; line-height: 1.5;
  }}
  .wx-hint {{ font-size: 11.5px; color: {th['muted']}; margin-top: 8px; }}
</style>
</head>
<body>
<div class="wx-wrap">
  <div class="wx-svg-box">
    <svg viewBox="0 0 450 430" width="440" height="418" aria-label="Interactive Wu Xing Five Phases Diagram">
      <defs>
        <marker id="arr-gen" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#2D5A3D" />
        </marker>
        <marker id="arr-ctl" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">
          <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#64748B" />
        </marker>
      </defs>
      <circle cx="225" cy="225" r="147" fill="none" stroke="{th['border']}" stroke-width="1.2" opacity="0.65" />
      <text x="225" y="220" text-anchor="middle" font-size="22" font-weight="700" fill="{th['muted']}" opacity="0.55">五行</text>
      <text x="225" y="241" text-anchor="middle" font-size="11" font-weight="600" fill="{th['muted']}" opacity="0.6">Wǔ Xíng</text>

      <!-- Outer Generating Cycle (Xiangsheng) -->
      <path d="M 272 93 Q 332 108 352 135" fill="none" stroke="#2D5A3D" stroke-width="2.5" marker-end="url(#arr-gen)" />
      <path d="M 378 232 Q 372 288 346 312" fill="none" stroke="#991B1B" stroke-width="2.5" marker-end="url(#arr-gen)" />
      <path d="M 263 365 Q 225 382 187 365" fill="none" stroke="#B45309" stroke-width="2.5" marker-end="url(#arr-gen)" />
      <path d="M 104 312 Q 78 288 72 232" fill="none" stroke="#475569" stroke-width="2.5" marker-end="url(#arr-gen)" />
      <path d="M 98 135 Q 118 108 178 93" fill="none" stroke="#1E3A5F" stroke-width="2.5" marker-end="url(#arr-gen)" />

      <!-- Inner Controlling Star (Xiangke) -->
      <line x1="242" y1="126" x2="296" y2="298" stroke="#64748B" stroke-width="1.6" stroke-dasharray="5,4" marker-end="url(#arr-ctl)" />
      <line x1="268" y1="322" x2="128" y2="216" stroke="#64748B" stroke-width="1.6" stroke-dasharray="5,4" marker-end="url(#arr-ctl)" />
      <line x1="134" y1="182" x2="314" y2="182" stroke="#64748B" stroke-width="1.6" stroke-dasharray="5,4" marker-end="url(#arr-ctl)" />
      <line x1="322" y1="216" x2="182" y2="322" stroke="#64748B" stroke-width="1.6" stroke-dasharray="5,4" marker-end="url(#arr-ctl)" />
      <line x1="154" y1="298" x2="208" y2="126" stroke="#64748B" stroke-width="1.6" stroke-dasharray="5,4" marker-end="url(#arr-ctl)" />

      <!-- 5 Clickable Element Nodes -->
      <g id="wx-nodes"></g>
    </svg>
    <div class="wx-legend">
      <span><b style="color:#2D5A3D;">━━▶</b> Generating (相生 Xiāngshēng)</span>
      <span><b style="color:#64748B;">- - ▶</b> Controlling (相克 Xiāngkè)</span>
    </div>
  </div>
  <div class="wx-detail" id="wx-detail"></div>
</div>
<script>
  const WX = {data_js};
  const ns = "http://www.w3.org/2000/svg";
  const gWrap = document.getElementById("wx-nodes");

  function renderDetail(idx) {{
    const d = WX[idx];
    document.querySelectorAll(".wx-node").forEach((el, i) => el.classList.toggle("active", i === idx));
    const box = document.getElementById("wx-detail");
    box.innerHTML = `
      <div>
        <span class="wx-badge" style="background:${{d.color}};">Level 3 · ${{d.suwen}}</span>
        <h3 class="wx-title" style="color:${{d.color}};">${{d.zh}} ${{d.en}} Phase</h3>
        <div class="wx-row"><b>Zàng Organ (五臟):</b> ${{d.zang}}</div>
        <div class="wx-row"><b>Paired Fǔ Organ (六腑):</b> ${{d.fu}}</div>
        <div class="wx-row"><b>Classical Emotion (五志):</b> <span style="color:${{d.color}};font-weight:700;">${{d.emotion}}</span></div>
        <div class="wx-row"><b>Generating (相生):</b> ${{d.generates}}</div>
        <div class="wx-row"><b>Controlling (相克):</b> ${{d.controls}}</div>
        <div class="wx-row"><b>Correspondences:</b> ${{d.meta}}</div>
        <div class="wx-div">
          <b>RQ3 Contrast (Level 1 Everyday Idiom Divergence):</b><br>${{d.divergence}}
        </div>
      </div>
      <div class="wx-hint">Click any of the five phase circles on the left to inspect its Zàng-Fǔ organs, emotion, and cross-linguistic divergence.</div>
    `;
  }}

  WX.forEach((d, idx) => {{
    const g = document.createElementNS(ns, "g");
    g.setAttribute("class", "wx-node");
    g.onclick = () => renderDetail(idx);

    const c = document.createElementNS(ns, "circle");
    c.setAttribute("class", "main");
    c.setAttribute("cx", d.x); c.setAttribute("cy", d.y); c.setAttribute("r", 54);
    c.setAttribute("fill", d.fill); c.setAttribute("stroke", d.color); c.setAttribute("stroke-width", "2.6");
    g.appendChild(c);

    const t1 = document.createElementNS(ns, "text");
    t1.setAttribute("x", d.x); t1.setAttribute("y", d.y - 13); t1.setAttribute("text-anchor", "middle");
    t1.setAttribute("font-size", "14.5"); t1.setAttribute("font-weight", "700"); t1.setAttribute("fill", d.color);
    t1.textContent = d.zh + " " + d.en;
    g.appendChild(t1);

    const t2 = document.createElementNS(ns, "text");
    t2.setAttribute("x", d.x); t2.setAttribute("y", d.y + 7); t2.setAttribute("text-anchor", "middle");
    t2.setAttribute("font-size", "9.2"); t2.setAttribute("font-weight", "600"); t2.setAttribute("fill", "#0F172A");
    t2.textContent = d.short_org;
    g.appendChild(t2);

    const t3 = document.createElementNS(ns, "text");
    t3.setAttribute("x", d.x); t3.setAttribute("y", d.y + 24); t3.setAttribute("text-anchor", "middle");
    t3.setAttribute("font-size", "9.2"); t3.setAttribute("font-weight", "700"); t3.setAttribute("fill", d.color);
    t3.textContent = d.short_emo;
    g.appendChild(t3);

    gWrap.appendChild(g);
  }});

  renderDetail(2); // Start on Earth (Spleen -> Pensiveness vs Mandarin fa piqi anger)
</script>
</body>
</html>"""