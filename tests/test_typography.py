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
        # about 2300-2400 px at a 390 px phone width (r6: +12 u between the 15 course blocks, review r5)
        assert h * 390 / 340 <= 2450, (lang, h)


def test_phone_knowledge_map_course_blocks_are_apart(built_root):
    """Visual review r5: the phone course blocks were 3 u apart and read as touching; now >= 12 u."""
    for lang in ("en", "ru"):
        svg = (built_root / "docs" / "assets" / "knowledge-map" / f"knowledge-map-mobile.{lang}.svg").read_text("utf-8")
        blocks = sorted((float(y), float(y) + float(h)) for y, h in re.findall(
            r'<rect x="[\d.]+" y="([\d.]+)" width="[\d.]+" height="([\d.]+)" rx="8" fill="%s"' % style.SURFACE["panel"], svg))
        assert len(blocks) == len(catalog.load(built_root)["courses"]), (lang, len(blocks))
        gaps = [b[0] - a[1] for a, b in zip(blocks, blocks[1:])]
        assert min(gaps) >= 12 - 0.05, (lang, min(gaps))


def test_knowledge_map_legend_study_mark_differs_from_on_sale_dot(built_root):
    """Visual review r5: "hub study, public" and "on sale" were the same filled cyan circle; the study now shows the
    numbered disc of the table ("#"), the on-sale course the small dot with its halo."""
    for name in ("knowledge-map", "knowledge-map-mobile"):
        svg = (built_root / "docs" / "assets" / "knowledge-map" / f"{name}.en.svg").read_text("utf-8")
        assert svg.count('font-weight="700" fill="%s" text-anchor="middle">#</text>' % style.SURFACE["canvas"]) == 2, name


def test_school_name_spelled_as_the_school_does(built_root):
    for p in [built_root / "README.md", built_root / "README.ru.md", built_root / "llms.txt"]:
        if p.exists():
            assert "Arcanum 12th" not in p.read_text(encoding="utf-8"), p.name
    m = catalog.load(built_root)
    assert all("Arcanum 12th" not in str(e) for e in m["ecosystem"])


# ------------------------------------------------------------------ r5: short function words never end a line
HANG_RU = {"и", "в", "во", "на", "не", "Не", "с", "со", "к", "ко", "о", "об", "у", "по", "за", "из", "от", "до", "а", "но",
           "для", "при", "без"}
HANG_EN = {"a", "an", "the", "of", "to", "in", "on", "and", "or", "for", "by", "not", "with", "from", "at", "as"}
_TEXT_EL = re.compile(r'<(text|tspan)\b([^>]*)>([^<]*)</\1>')


def _attr(attrs: str, name: str) -> str:
    m = re.search(rf'\b{name}="([^"]*)"', attrs)
    return m.group(1) if m else ""


def wrapped_line_ends(svg: str):
    """(line, next line) for every <text>/<tspan> continued by the next one: same x, size, weight, fill and anchor,
    next baseline 0..2 sizes lower (how Canvas.para writes a wrapped paragraph)."""
    from html import unescape
    els = [(m.group(2), unescape(m.group(3)).strip()) for m in _TEXT_EL.finditer(svg)]
    keys = ("x", "font-size", "font-weight", "fill", "text-anchor")
    for (a, s), (b, t) in zip(els, els[1:]):
        if s and t and all(_attr(a, k) == _attr(b, k) for k in keys):
            dy = float(_attr(b, "y") or 0) - float(_attr(a, "y") or 0)
            if 0 < dy <= 2 * float(_attr(a, "font-size") or 0):
                yield s, t


def test_wrap_binds_short_words():
    s = "Не является научно подтверждённым методом · Не медицинская рекомендация и не замена врача"
    for maxw in range(60, 500, 7):
        for ln in style.wrap(s, 15, maxw, True):
            assert ln.split()[-1] not in HANG_RU or ln == style.wrap(s, 15, maxw, True)[-1], (maxw, ln)
            assert not ln.startswith("·"), (maxw, ln)
    assert style.GLUE not in "".join(style.wrap("Body and health practice of the school", 14, 90, True))


def test_no_line_ends_in_a_short_function_word(built_root):
    bad = []
    for p in sorted((built_root / "docs" / "assets").rglob("*.svg")):
        svg = p.read_text(encoding="utf-8")
        for line, nxt in wrapped_line_ends(svg):
            if line.split()[-1] in HANG_RU | HANG_EN or nxt.startswith("·"):
                bad.append((p.name, line, nxt))
        for m in _TEXT_EL.finditer(svg):
            if m.group(3).strip().startswith("·"):
                bad.append((p.name, m.group(3), ""))
    assert not bad, bad[:20]


def test_hero_links_never_cross_a_group_label(built_root):
    from html import unescape
    for name in ("hero-banner", "hero-banner-mobile"):
        for lang in ("en", "ru"):
            svg = (built_root / "docs" / "assets" / "visuals" / f"{name}.{lang}.svg").read_text(encoding="utf-8")
            segs = [tuple(map(float, m)) for m in re.findall(
                r'<line x1="([\d.]+)" y1="([\d.]+)" x2="([\d.]+)" y2="([\d.]+)" stroke="%s"' % style.col("link"), svg)]
            assert segs, (name, lang)
            boxes = []
            for m in _TEXT_EL.finditer(svg):
                a, s = m.group(2), unescape(m.group(3))
                if "paint-order" not in a:          # group labels carry the halo; other text is outside the art
                    continue
                size, x, y = float(_attr(a, "font-size")), float(_attr(a, "x")), float(_attr(a, "y"))
                w = style.text_w(s, size, True)
                boxes.append((x - w / 2, y - size * 0.75, x + w / 2, y + size * 0.2))
            for x1, y1, x2, y2 in segs:
                for b in boxes:
                    for i in range(101):
                        px, py = x1 + (x2 - x1) * i / 100, y1 + (y2 - y1) * i / 100
                        assert not (b[0] <= px <= b[2] and b[1] <= py <= b[3]), (name, lang, (x1, y1, x2, y2), b)


def test_card_head_states_status_once_and_no_double_full_stop(built_root):
    for p in sorted((built_root / "docs" / "courses").glob("*.md")):
        if p.stem.startswith("README"):
            continue
        text = p.read_text(encoding="utf-8")
        head = text.split("\n# ", 1)[0]
        assert not re.search(r"<sub>[^<]*(On sale|In development|В продаже|В разработке)", head), p.name
        assert len(re.findall(r"^\*\*(Status|Статус) ", text, re.M)) == 1, p.name
        assert not re.search(r"[^.]\.\.(?:\s|$)", text), p.name


def test_gold_only_on_the_disclaimer_icon(built_root):
    for p in sorted((built_root / "docs" / "assets" / "visuals" / "icons").glob("*.svg")):
        has_gold = style.ACCENT["gold"].lower() in p.read_text(encoding="utf-8").lower()
        assert has_gold == (p.stem == "disclaimer"), p.name


def test_phone_twin_breakpoint_is_the_style_token(built_root):
    readme = (built_root / "README.md").read_text(encoding="utf-8")
    assert style.PHONE_MEDIA == "(max-width: 900px)" and f'media="{style.PHONE_MEDIA}"' in readme
    assert 'media="(max-width: 600px)"' not in readme
