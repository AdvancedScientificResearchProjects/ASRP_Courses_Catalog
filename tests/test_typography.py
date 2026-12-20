"""Typesetting rules of the figures (design round 4): real font metrics, centred pill labels, no mid-word breaks,
orphan control, desktop minimum size, phone knowledge-map height, the school's spelling."""
from __future__ import annotations

import json
import re
from pathlib import Path

import catalog
import style

TOOLS = Path(style.__file__).resolve().parent


def test_width_table_is_generated_and_covers_the_data(built_root):
    data = json.loads((TOOLS / "font_widths.json").read_text(encoding="utf-8"))
    assert "gen_font_widths.py" in data["note"]
    for key in ("render", "wide"):
        for weight in ("regular", "bold"):
            tab = data["metrics"][key][weight]
            for ch in "AZaz09 АЯаяЁё№—«»·":
                assert ch in tab or (key == "render" and ch in data["metrics"]["wide"][weight]), (key, weight, ch)
    text = (built_root / "metadata.yaml").read_text(encoding="utf-8")
    text += "".join(p.read_text(encoding="utf-8") for p in (built_root / "data" / "courses").glob("*.yaml"))
    wide = data["metrics"]["wide"]["regular"]
    missing = sorted({ch for ch in text if ch not in "\n\t\r" and ch not in wide})
    assert not missing, f"characters without a measured width: {missing}"


def test_metrics_are_real():
    # Arial Bold "M" is 833/1000 em, DejaVu Sans Bold "M" 995/1000 em (font files' hmtx), times the 1 % margin
    assert abs(style.text_w("M", 1000, True) - 833 * style.MARGIN) < 0.5
    assert abs(style.text_w_wide("M", 1000, True) - 995 * style.MARGIN) < 0.5


def test_wrap_never_breaks_inside_a_word():
    for s in ("Искусственный интеллект", "Неразрушающий контроль, микроскопия и спектроскопия"):
        for maxw in (60, 90, 120, 200):
            lines = style.wrap(s, 14, maxw, True)
            assert " ".join(lines).split() == s.split()
            assert not any(ln.endswith("-") for ln in lines)


def test_wrap_avoids_orphans_when_it_can():
    s = "Key concepts of the course. Left: concepts found only in this course. Right: each related course (cyan)."
    for maxw in range(300, 900, 37):
        lines = style.wrap(s, 14, maxw)
        if len(lines) > 1:
            assert " " in lines[-1], (maxw, lines)


def _texts(svg: str):
    return re.findall(r'<text x="[\d.]+" y="[\d.]+" font-family="([^"]*)" font-size="([\d.]+)" font-weight="(\d+)"'
                      r'[^>]*?text-anchor="(\w+)"([^>]*)>([^<]*)</text>', svg)


def test_pill_labels_are_centred_and_pinned(built_root):
    svg = (built_root / "docs" / "assets" / "visuals" / f"catalog-map.en.svg").read_text(encoding="utf-8")
    pinned = [t for t in _texts(svg) if "textLength" in t[4]]
    assert pinned and all(t[3] == "middle" for t in pinned)
    for x, size, weight, _, attrs, label in pinned:
        tl = float(re.search(r'textLength="([\d.]+)"', attrs).group(1))
        from html import unescape
        assert abs(tl * style.MARGIN - style.text_w(unescape(label), float(size), int(weight) >= 600)) < 0.2


def test_desktop_text_is_at_least_14_except_footer_and_tags(built_root):
    for p in (built_root / "docs" / "assets").rglob("*.svg"):
        if "mobile" in p.name or "/icons/" in p.as_posix():
            continue
        for family, size, weight, anchor, attrs, label in _texts(p.read_text(encoding="utf-8")):
            if float(size) < 14:    # only the mono footer and the short source-kind tags stay at 13
                assert "Mono" in family or len(label) <= 10, (p.name, size, label)


def test_phone_knowledge_map_height(built_root):
    for lang in ("en", "ru"):
        svg = (built_root / "docs" / "assets" / "knowledge-map" / f"knowledge-map-mobile.{lang}.svg").read_text("utf-8")
        h = int(re.search(r'viewBox="0 0 340 (\d+)"', svg).group(1))
        assert h * 390 / 340 <= 2250, (lang, h)     # about 2200 px at a 390 px phone width


def test_school_name_spelled_as_the_school_does(built_root):
    for p in [built_root / "README.md", built_root / "README.ru.md", built_root / "llms.txt"]:
        if p.exists():
            assert "Arcanum 12th" not in p.read_text(encoding="utf-8"), p.name
    m = catalog.load(built_root)
    assert all("Arcanum 12th" not in str(e) for e in m["ecosystem"])
