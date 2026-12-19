#!/usr/bin/env python3
"""Figures of the catalog, drawn by code from the data (EN + RU, desktop + phone twin). Stdlib + PyYAML.

    docs/assets/visuals/hero-banner.<lang>.svg            landing banner: course groups, courses, shared-concept links
    docs/assets/visuals/catalog-map.<lang>.svg            every course by group; lines = shared concepts
    docs/assets/visuals/course-<slug>.<lang>.svg          one concept map per course
    docs/assets/visuals/NAME-mobile.<lang>.svg            phone twin of each (380 wide; pages show it below 600 px)
    docs/assets/visuals/icons/NAME.svg                    "Start here" icons (64x64, no text, alt="")

Visual system: tools/style.py (engine and design tokens), colours and fonts from tools/theme/asrp-dark.json (vendored
from ASRP_Research_Hub). Self-contained dark canvas, as the hub and the press archive: readable on GitHub's light and
dark page themes alike. No external images, logos, portraits or fonts by URL. Status is never colour-only: on sale is a
filled dot, in development a dashed ring, and both are named in the legend and in the <desc> text equivalent.

    python3 tools/build_visuals.py            # write
    python3 tools/build_visuals.py --check    # exit 1 if any SVG would change (or an orphan SVG is left)
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog  # noqa: E402
from catalog import short  # noqa: E402
from style import (C, DESKTOP_W, PHONE_W, OPACITY, Canvas, chip, chips, col, footer, header, icon,  # noqa: E402
                   plural_ru, status_dot, text_w, wrap)

OUT_REL = Path("docs") / "assets" / "visuals"
HERO_ART_X1, HERO_TEXT_X = 524, 556   # desktop banner: constellation ends / text column starts (canvas units)
LANES_PER_ROW = 3   # catalog map: group lanes per row on the desktop canvas (narrower lanes force hyphenation)
SRC = {"en": "Data: metadata.yaml, data/courses/*.yaml", "ru": "Данные: metadata.yaml, data/courses/*.yaml"}


def n_courses(n, lang):
    return f"{n} {'course' if n == 1 else 'courses'}" if lang == "en" else f"{n} {plural_ru(n, 'курс', 'курса', 'курсов')}"


def n_groups(n, lang):
    return f"{n} {'group' if n == 1 else 'groups'}" if lang == "en" else f"{n} {plural_ru(n, 'группа', 'группы', 'групп')}"


def n_concepts(n, lang):
    return (f"{n} shared {'concept' if n == 1 else 'concepts'}" if lang == "en"
            else f"{n} {plural_ru(n, 'общее понятие', 'общих понятия', 'общих понятий')}")


T = {
    "en": dict(
        kicker="ARCANUM12TH SCHOOL · ASRP", title="Courses Catalog",
        sub="What each course of the school teaches, who it is for and what it is built on. Courses themselves are "
            "sold by the school; this catalog only describes them.",
        on_sale=lambda n: f"{n} on sale", in_dev=lambda n: f"{n} in development",
        on_sale_w="on sale on the school website", in_dev_w="in development, not on sale",
        map_k="CATALOG MAP", map_t=lambda m: f"{n_courses(len(m['courses']), 'en')} in {n_groups(len(m['groups']), 'en')}, linked by shared concepts",
        map_s="Each card is one course. A line joins two courses that share concepts; a thicker line, more shared concepts.",
        shared_h="Concepts shared by two or more courses", top=lambda k, n: f"(the {k} most shared of {n})",
        linked="linked to", none_linked="no shared concepts recorded",
        cm_k="COURSE CONCEPT MAP", own_h="Only in this course", sh_h="Shared with other courses", rel_h="Related courses",
        cm_s="Key concepts of the course. Cyan concepts are shared with other courses of the catalog; lines lead to the related courses.",
        via="via", no_rel="No related course is recorded for this course.",
        no_sh="No concept of this course appears in another course of the catalog.",
        drawn="Each course is a dot (filled cyan: on sale on the school website; dashed grey ring: in development, not on sale), "
              "grouped by course group; lines join courses that share concepts",
    ),
    "ru": dict(
        kicker="ШКОЛА ARCANUM12TH · ASRP", title="Каталог курсов",
        sub="Чему учит каждый курс школы, для кого он и на чём построен. Сами курсы продаёт школа; каталог их только "
            "описывает.",
        on_sale=lambda n: f"в продаже: {n}", in_dev=lambda n: f"в разработке: {n}",
        on_sale_w="в продаже на сайте школы", in_dev_w="в разработке, не продаётся",
        map_k="КАРТА КАТАЛОГА", map_t=lambda m: f"{n_courses(len(m['courses']), 'ru')} в {len(m['groups'])} {plural_ru(len(m['groups']), 'группе', 'группах', 'группах')}, связанных общими понятиями",
        map_s="Каждая карточка — один курс. Линия соединяет два курса с общими понятиями; чем толще линия, тем их больше.",
        shared_h="Понятия, общие для двух и более курсов", top=lambda k, n: f"({k} самых частых из {n})",
        linked="связан с", none_linked="общих понятий не записано",
        cm_k="КАРТА ПОНЯТИЙ КУРСА", own_h="Только в этом курсе", sh_h="Общие с другими курсами", rel_h="Связанные курсы",
        cm_s="Ключевые понятия курса. Голубые понятия есть и в других курсах каталога; линии ведут к связанным курсам.",
        via="через", no_rel="Связанные курсы для этого курса не записаны.",
        no_sh="Ни одно понятие этого курса не встречается в других курсах каталога.",
        drawn="Каждый курс — точка (залитая голубая: в продаже на сайте школы; пунктирное серое кольцо: в разработке, "
              "не продаётся), сгруппированы по группам курсов; линии соединяют курсы с общими понятиями",
    ),
}


def gname(g, lang):
    return g[lang]


def cname(m, slug, lang):
    return short(m["by_slug"][slug], lang)


def counts(m):
    on = sum(c["status"] == "on-sale" for c in m["courses"])
    return on, len(m["courses"]) - on


def legend_items(m, lang, cv):
    t = T[lang]
    on, dev = counts(m)
    items = [(t["on_sale"](on), col("on-sale"), "on-sale")]
    if dev:
        items.append((t["in_dev"](dev), col("in-development"), "in-development"))
    items.append((n_groups(len(m["groups"]), lang), col("group"), None))
    if m["shared"]:
        items.append((n_concepts(len(m["shared"]), lang), col("link"), None))
    return items


# ------------------------------------------------------------------ constellation (hero)
def constellation(cv: Canvas, m, lang, x0, y0, x1, cols) -> float:
    """Course groups as clusters (hub hero pattern); lines join courses that share concepts. Returns bottom y."""
    groups = m["groups"]
    n = len(groups)
    cols = max(1, min(cols, n))
    rows = -(-n // cols)
    cw = (x1 - x0) / cols
    size = cv.S["label"]
    pos, cells = {}, []
    y = y0
    for r in range(rows):
        row = groups[r * cols:(r + 1) * cols]
        rad = [0 if len(g["courses"]) == 1 else 10 + 5 * len(g["courses"]) for g in row]
        labels = [wrap(gname(g, lang), size, cw - 12, True) for g in row]
        lab_h = max(len(lb) for lb in labels) * (size + 4)
        hmax = max(rad) + 18
        cy = y + lab_h + 8 + hmax
        for i, (g, rr, lb) in enumerate(zip(row, rad, labels)):
            cx = x0 + cw * (i + 0.5) + (cw * 0.5 / max(len(row), 1) if len(row) < cols else 0) * (cols - len(row))
            cells.append((g, cx, cy, rr, lb, y))
            for k, c in enumerate(g["courses"]):
                th = -math.pi / 2 + 2 * math.pi * k / len(g["courses"])
                pos[c["slug"]] = (cx + rr * math.cos(th), cy + rr * math.sin(th))
        y = cy + hmax + 16
    for g, cx, cy, rr, lb, ly in cells:
        cv.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr + 18}" fill="{C["panel"]}" opacity="{OPACITY["halo"]}" '
               f'stroke="{C["border"]}" stroke-width="1"/>')
    for (a, b), via in m["pairs"].items():
        (xa, ya), (xb, yb) = pos[a], pos[b]
        w = 1.0 + 0.5 * min(len(via), 4)
        cv.add(f'<line x1="{xa:.1f}" y1="{ya:.1f}" x2="{xb:.1f}" y2="{yb:.1f}" stroke="{col("link")}" '
               f'stroke-width="{w:.1f}" opacity="{OPACITY["link"]}"/>')
    for g, cx, cy, rr, lb, ly in cells:
        for k, line in enumerate(lb):
            cv.text(cx, ly + size + k * (size + 4), line, size, weight=700, fill=C["muted"], anchor="middle", halo=True)
        for c in g["courses"]:
            cv.add(status_dot(c["status"], *pos[c["slug"]], 6.5))
    return y


def hero_desc(m, lang):
    t = T[lang]
    on, dev = counts(m)
    parts = []
    for g in m["groups"]:
        names = ", ".join(f"{short(c, lang)} ({t['on_sale_w'] if c['status'] == 'on-sale' else t['in_dev_w']})" for c in g["courses"])
        parts.append(f"{gname(g, lang)}: {names}")
    links = "; ".join(f"{cname(m, a, lang)} ↔ {cname(m, b, lang)} ({len(v)})" for (a, b), v in m["pairs"].items())
    head = (f"{t['kicker']}. {m['title_' + lang]}. {t['sub']} {n_courses(len(m['courses']), lang)}: "
            f"{t['on_sale'](on)}" + (f", {t['in_dev'](dev)}" if dev else "") + ". ")
    return head + f"{t['drawn']}. " + ". ".join(parts) + (f". {links}." if links else ".")


def hero(m, lang, w):
    t = T[lang]
    cv = Canvas(w)
    S = cv.S
    if not cv.phone:
        gx1, x0 = HERO_ART_X1, HERO_TEXT_X   # title on one line at 44, as the hub / press / school banners
        yb = constellation(cv, m, lang, cv.pad, 22, gx1, -(-len(m["groups"]) // 2) if len(m["groups"]) > 3 else len(m["groups"]))
        maxw = w - x0 - cv.pad
        cv.text(w - cv.pad, 40, "ASRP", 15, weight=700, fill=C["accent"], anchor="end")
        y = cv.para(x0, 70, t["kicker"], S["kicker"], maxw - 50, S["kicker"] + 6, weight=700, fill=C["accent2"], spacing=1.2)
        y = cv.para(x0, y + S["hero"] - 6, t["title"], S["hero"], maxw, S["hero"] + 4, weight=700)
        y = cv.para(x0, y + 4, t["sub"], S["sub"], maxw, S["sub"] + 6, fill=C["muted"])
        y = chips(cv, x0, y + 6, legend_items(m, lang, cv), w - cv.pad)
        h = max(yb, y) + 24
    else:
        cv.text(w - cv.pad, 32, "ASRP", 14, weight=700, fill=C["accent"], anchor="end")
        yb = constellation(cv, m, lang, cv.pad, 40, w - cv.pad, 2)
        y = cv.para(cv.pad, yb + 16, t["kicker"], S["kicker"], w - 2 * cv.pad, S["kicker"] + 6, weight=700,
                    fill=C["accent2"], spacing=1.2)
        y = cv.para(cv.pad, y + S["hero"] - 8, t["title"], S["hero"], w - 2 * cv.pad, S["hero"] + 4, weight=700)
        y = cv.para(cv.pad, y + 2, t["sub"], S["sub"], w - 2 * cv.pad, S["sub"] + 6, fill=C["muted"])
        y = chips(cv, cv.pad, y + 4, legend_items(m, lang, cv))
        h = y + 22
    return cv.svg(h, f"{m['title_' + lang]}", hero_desc(m, lang), lang)


# ------------------------------------------------------------------ catalog map
def partners(m, slug):
    out = []
    for (a, b), via in m["pairs"].items():
        if slug in (a, b):
            out.append((b if a == slug else a, via))
    return out


def catalog_desc(m, lang):
    t = T[lang]
    parts = []
    for g in m["groups"]:
        cs = []
        for c in g["courses"]:
            p = partners(m, c["slug"])
            st = t["on_sale_w"] if c["status"] == "on-sale" else t["in_dev_w"]
            rel = (f"; {t['linked']}: " + ", ".join(f"{cname(m, s, lang)} ({len(v)})" for s, v in p)) if p else f"; {t['none_linked']}"
            cs.append(f"{short(c, lang)} ({st}{rel})")
        parts.append(f"{gname(g, lang)}: " + ", ".join(cs))
    sh = "; ".join(f"{e[lang]} ({len(e['courses'])})" for e in m["shared"])
    return (f"{t['map_t'](m)}. {t['map_s']} " + ". ".join(parts) + "."
            + (f" {t['shared_h']}: {sh}." if sh else ""))


def catalog_map(m, lang, w):
    t = T[lang]
    cv = Canvas(w)
    S = cv.S
    y = header(cv, t["map_k"], t["map_t"](m), t["map_s"])
    y = chips(cv, cv.pad, y + 4, [(t["on_sale_w"], col("on-sale"), "on-sale")]
              + ([(t["in_dev_w"], col("in-development"), "in-development")] if counts(m)[1] else [])) + 18
    lab = S["label"]
    if not cv.phone:
        n = len(m["groups"])
        per = min(n, LANES_PER_ROW)
        gap = 40
        lw = (w - 2 * cv.pad - gap * (per - 1)) / max(per, 1)
        boxes, lane_bottom = {}, y
        for r0 in range(0, n, per):                      # rows of at most LANES_PER_ROW lanes
            row_top = lane_bottom
            for i, g in enumerate(m["groups"][r0:r0 + per]):
                x = cv.pad + i * (lw + gap)
                yy = cv.para(x, row_top + 16, gname(g, lang), 14, lw, 19, weight=700, fill=col("group")) + 2
                for c in g["courses"]:
                    lines = wrap(short(c, lang), lab, lw - 34, True)
                    hgt = 14 + len(lines) * (lab + 4)
                    boxes[c["slug"]] = (x, yy, lw, hgt, lines, c)
                    yy += hgt + 12
                lane_bottom = max(lane_bottom, yy + 10)
        # links first, cards on top
        for (a, b), via in m["pairs"].items():
            xa, ya, wa, ha, _, _ = boxes[a]
            xb, yb, wb, hb, _, _ = boxes[b]
            sw = 1.2 + 0.8 * min(len(via), 4)
            if abs(xa - xb) < 1:
                xr, y1, y2 = xa + wa, ya + ha / 2, yb + hb / 2
                bulge = 8 + 0.14 * abs(y2 - y1)   # farther pairs bulge more, so same-lane arcs nest instead of braiding
                d = f"M{xr:.1f},{y1:.1f} C{xr + bulge:.1f},{y1:.1f} {xr + bulge:.1f},{y2:.1f} {xr:.1f},{y2:.1f}"
            else:
                if xa > xb:
                    xa, ya, wa, ha, xb, yb, wb, hb = xb, yb, wb, hb, xa, ya, wa, ha
                x1, y1, x2, y2 = xa + wa, ya + ha / 2, xb, yb + hb / 2
                d = f"M{x1:.1f},{y1:.1f} C{x1 + 40:.1f},{y1:.1f} {x2 - 40:.1f},{y2:.1f} {x2:.1f},{y2:.1f}"
            cv.add(f'<path d="{d}" fill="none" stroke="{col("link")}" stroke-width="{sw:.1f}" opacity="{OPACITY['link']}"/>')
        for x, yy, bw, hgt, lines, c in boxes.values():
            dev = c["status"] != "on-sale"
            cv.rect(x, yy, bw, hgt, C["panel"], rx=8, stroke=C["border"] if not dev else col("in-development"),
                    dash="4 3" if dev else None)
            cv.add(status_dot(c["status"], x + 14, yy + 7 + lab * 0.65, 5))
            for k, ln in enumerate(lines):
                cv.text(x + 26, yy + 7 + lab + k * (lab + 4), ln, lab, weight=700, maxw=bw - 32)
        y = lane_bottom + 12
    else:
        for g in m["groups"]:
            y = cv.para(cv.pad, y + 10, gname(g, lang), 14, w - 2 * cv.pad, 19, weight=700, fill=col("group")) + 2
            for c in g["courses"]:
                cv.add(status_dot(c["status"], cv.pad + 6, y - lab * 0.35, 5))
                y = cv.para(cv.pad + 18, y, short(c, lang), lab, w - 2 * cv.pad - 18, lab + 5, weight=700)
                p = partners(m, c["slug"])
                txt = (f"{t['linked']}: " + ", ".join(f"{cname(m, s, lang)} ({len(v)})" for s, v in p)) if p else t["none_linked"]
                y = cv.para(cv.pad + 18, y, txt, cv.S["small"], w - 2 * cv.pad - 18, cv.S["small"] + 5,
                            fill=col("link") if p else C["muted"]) + 6
    if m["shared"]:
        k = min(len(m["shared"]), 8 if cv.phone else 16)
        y = cv.para(cv.pad, y + 14, t["shared_h"], 14, w - 2 * cv.pad, 19, weight=700)
        if k < len(m["shared"]):
            y = cv.para(cv.pad, y, t["top"](k, len(m["shared"])), cv.S["small"], w - 2 * cv.pad, 18, fill=C["muted"])
        y = chips(cv, cv.pad, y, [(f"{e[lang]} · {len(e['courses'])}", col("link"), None)
                                  for e in m["shared"][:k]]) + 10
    y = footer(cv, y + 8, SRC[lang])
    return cv.svg(y, t["map_t"](m), catalog_desc(m, lang), lang)


# ------------------------------------------------------------------ course concept map
def split_concepts(m, c):
    via = {v for r in c["related"] for v in r["via"]}
    shared, own = [], []
    for k in c["concepts"]:
        others = [s for s in m["concept_index"].get(k["id"], {}).get("courses", []) if s != c["slug"]]
        (shared if (k["id"] in via or others) else own).append(k)
    return shared, own


def course_desc(m, c, lang):
    t = T[lang]
    shared, own = split_concepts(m, c)
    out = [f"{t['cm_k']}: {c['title_' + lang]}.",
           f"{t['sh_h']}: " + (", ".join(k[lang] for k in shared) or "—") + ".",
           f"{t['own_h']}: " + (", ".join(k[lang] for k in own) or "—") + "."]
    if c["related"]:
        rel = []
        names = {k["id"]: k[lang] for k in c["concepts"]}
        for r in c["related"]:
            vias = ", ".join(names.get(v) or m["concept_index"].get(v, {}).get(lang, v) for v in r["via"])
            rel.append(f"{cname(m, r['slug'], lang)}" + (f" ({t['via']}: {vias})" if vias else ""))
        out.append(f"{t['rel_h']}: " + "; ".join(rel) + ".")
    else:
        out.append(t["no_rel"])
    return " ".join(out)


def box(cv, x, y, bw, label, colour, filled) -> float:
    """A fixed-width concept box with wrapped text; returns its height."""
    size = cv.S["label"]
    lines = wrap(label, size, bw - 28, True)
    h = 12 + len(lines) * (size + 4)
    cv.rect(x, y, bw, h, C["bg"], rx=min(14, h / 2), stroke=colour, sw=1.4)
    if not filled:   # own concepts: quieter outline, so the shared (cyan) column leads the eye
        cv.els[-1] = cv.els[-1].replace("/>", f' stroke-opacity="{OPACITY["own"]}"/>')
    if filled:
        cv.add(f'<circle cx="{x + 12:.1f}" cy="{y + 6 + size * 0.65:.1f}" r="4" fill="{colour}"/>')
    else:
        cv.add(f'<circle cx="{x + 12:.1f}" cy="{y + 6 + size * 0.65:.1f}" r="3.4" fill="none" stroke="{colour}" stroke-width="1.4"/>')
    for k, ln in enumerate(lines):
        cv.text(x + 22, y + 6 + size + k * (size + 4) - 2, ln, size, weight=700, fill=C["text"] if filled else C["muted"],
                maxw=bw - 26)
    return h


def course_map(m, c, lang, w):
    t = T[lang]
    cv = Canvas(w)
    S = cv.S
    shared, own = split_concepts(m, c)
    y = header(cv, t["cm_k"], short(c, lang), t["cm_s"])
    if not cv.phone:
        ax, bx, rx = cv.pad, 340, 690
        colw, rw = 290, w - cv.pad - 690
        top = y + 8
        cv.text(ax, top + 14, t["own_h"], 14, weight=700, fill=C["muted"], maxw=colw)
        cv.text(bx, top + 14, t["sh_h"], 14, weight=700, fill=col("shared"), maxw=colw)
        cv.text(rx, top + 14, t["rel_h"], 14, weight=700, fill=col("link"), maxw=rw)
        y0 = top + 28
        ya = y0
        for k in own:
            ya += box(cv, ax, ya, colw, k[lang], col("own"), False) + 8
        anchors, yb = {}, y0
        for k in shared:
            h = box(cv, bx, yb, colw, k[lang], col("shared"), True)
            anchors[k["id"]] = (bx + colw, yb + h / 2)
            yb += h + 8
        yr = y0
        cards = []
        for r in c["related"]:
            rc = m["by_slug"][r["slug"]]
            lines = wrap(short(rc, lang), S["label"], rw - 34, True)
            h = 14 + len(lines) * (S["label"] + 4)
            cards.append((r, rc, yr, h, lines))
            yr += h + 14
        for r, rc, yy, h, lines in cards:
            for v in r["via"]:
                if v in anchors:
                    x1, y1 = anchors[v]
                    y2 = yy + h / 2
                    cv.add(f'<path d="M{x1:.1f},{y1:.1f} C{x1 + 30:.1f},{y1:.1f} {rx - 30:.1f},{y2:.1f} {rx:.1f},{y2:.1f}" '
                           f'fill="none" stroke="{col("link")}" stroke-width="1.6" opacity="{OPACITY['link']}"/>')
        for r, rc, yy, h, lines in cards:
            dev = rc["status"] != "on-sale"
            cv.rect(rx, yy, rw, h, C["panel"], rx=8, stroke=col("link"), dash="4 3" if dev else None)
            cv.add(status_dot(rc["status"], rx + 14, yy + 7 + S["label"] * 0.65, 5))
            for k, ln in enumerate(lines):
                cv.text(rx + 26, yy + 7 + S["label"] + k * (S["label"] + 4), ln, S["label"], weight=700, maxw=rw - 32)
        if not shared:
            yb = cv.para(bx, y0 + 14, t["no_sh"], S["small"], colw, 18, fill=C["muted"])
        if not c["related"]:
            yr = cv.para(rx, y0 + 14, t["no_rel"], S["small"], rw, 18, fill=C["muted"])
        y = max(ya, yb, yr) + 6
    else:
        if shared:
            y = cv.para(cv.pad, y + 12, t["sh_h"], 13, w - 2 * cv.pad, 18, weight=700, fill=col("shared"))
            y = chips(cv, cv.pad, y - 4, [(k[lang], col("shared"), None) for k in shared]) + 6
        if own:
            y = cv.para(cv.pad, y + 26, t["own_h"], 13, w - 2 * cv.pad, 18, weight=700, fill=C["muted"])
            y = chips(cv, cv.pad, y - 4, [(k[lang], col("own"), None) for k in own]) + 6
        y = cv.para(cv.pad, y + 26, t["rel_h"], 13, w - 2 * cv.pad, 18, weight=700, fill=col("link"))
        if not c["related"]:
            y = cv.para(cv.pad, y, t["no_rel"], S["small"], w - 2 * cv.pad, 17, fill=C["muted"])
        names = {k["id"]: k[lang] for k in c["concepts"]}
        for r in c["related"]:
            rc = m["by_slug"][r["slug"]]
            cv.add(status_dot(rc["status"], cv.pad + 6, y - S["label"] * 0.35, 5))
            y = cv.para(cv.pad + 18, y, short(rc, lang), S["label"], w - 2 * cv.pad - 18, S["label"] + 5, weight=700)
            vias = ", ".join(names.get(v) or m["concept_index"].get(v, {}).get(lang, v) for v in r["via"])
            if vias:
                y = cv.para(cv.pad + 18, y, f"{t['via']}: {vias}", S["small"], w - 2 * cv.pad - 18, S["small"] + 5,
                            fill=col("link"))
            y += 6
    y = footer(cv, y + 12, ("Data: " if lang == "en" else "Данные: ") + f"data/courses/{c['slug']}.yaml")
    return cv.svg(y, f"{t['cm_k']}: {short(c, lang)}", course_desc(m, c, lang), lang)


# ------------------------------------------------------------------ icons (hub/press vocabulary + course-specific)
def icons() -> dict[str, str]:
    a, a2, v, im, mu, tx = C["accent"], C["accent2"], C["verified"], C["implemented"], C["muted"], C["text"]
    sw = 'fill="none" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"'
    return {
        "courses": icon(f'<path d="M12 20 Q22 15 32 20 V50 Q22 45 12 50 Z" stroke="{a}" {sw}/>'
                        f'<path d="M52 20 Q42 15 32 20 V50 Q42 45 52 50 Z" stroke="{a}" {sw}/>'
                        f'<path d="M17 27 H26 M17 33 H26 M38 27 H47 M38 33 H47" stroke="{mu}" stroke-width="2" stroke-linecap="round"/>', a),
        "families": icon(f'<path d="M32 22 V30 M32 30 L18 42 M32 30 V42 M32 30 L46 42" stroke="{mu}" {sw}/>'
                         f'<circle cx="32" cy="17" r="6" fill="{a}"/><circle cx="18" cy="46" r="5" fill="{v}"/>'
                         f'<circle cx="32" cy="46" r="5" fill="{im}"/><circle cx="46" cy="46" r="5" fill="{a2}"/>', a),
        "map": icon(f'<path d="M18 20 L32 30 L46 18 M18 20 L22 44 L32 30 L44 46 M46 18 L44 46" stroke="{a2}" stroke-width="2" fill="none" opacity=".8"/>'
                    f'<circle cx="18" cy="20" r="4.5" fill="{a}"/><circle cx="46" cy="18" r="4.5" fill="{a}"/>'
                    f'<circle cx="32" cy="30" r="5.5" fill="{tx}"/><circle cx="22" cy="44" r="4.5" fill="{a}"/>'
                    f'<circle cx="44" cy="46" r="4.5" fill="{C["bg"]}" stroke="{mu}" stroke-width="1.8" stroke-dasharray="2.5 2"/>', a2),
        "disclaimer": icon(f'<path d="M32 13 L52 49 H12 Z" stroke="{im}" {sw}/><path d="M32 26 V38" stroke="{im}" stroke-width="3.4" stroke-linecap="round"/>'
                           f'<circle cx="32" cy="44" r="2.4" fill="{im}"/>', im),
        "structure": icon(f'<path d="M14 18 H25 L28 22 H40 V30 H14 Z" stroke="{im}" {sw}/>'
                          f'<path d="M20 30 V48 M20 38 H30 M20 48 H30" stroke="{mu}" {sw}/>'
                          f'<rect x="31" y="34" width="16" height="8" rx="2" stroke="{a}" {sw}/><rect x="31" y="44" width="16" height="8" rx="2" stroke="{a}" {sw}/>', im),
        "ecosystem": icon(f'<path d="M32 32 L17 19 M32 32 L47 19 M32 32 L17 45 M32 32 L47 45 M17 19 L47 19 M17 45 L47 45" stroke="{mu}" stroke-width="2"/>'
                          f'<circle cx="32" cy="32" r="7" fill="{a}"/><circle cx="17" cy="19" r="4.5" fill="{v}"/><circle cx="47" cy="19" r="4.5" fill="{a2}"/>'
                          f'<circle cx="17" cy="45" r="4.5" fill="{im}"/><circle cx="47" cy="45" r="4.5" fill="{v}"/>', a),
        "overview": icon(f'<circle cx="32" cy="32" r="17" stroke="{a}" {sw}/><path d="M32 18 L36 32 L32 46 L28 32 Z" fill="{im}"/>'
                         f'<circle cx="32" cy="32" r="3" fill="{tx}"/>', a),
        "knowledge": icon(f'<path d="M14 50 H50" stroke="{mu}" {sw}/>'
                          f'<rect x="16" y="38" width="6" height="10" rx="1.5" fill="{mu}"/><rect x="25" y="32" width="6" height="16" rx="1.5" fill="{a2}"/>'
                          f'<rect x="34" y="24" width="6" height="24" rx="1.5" fill="{a}"/><rect x="43" y="16" width="6" height="32" rx="1.5" fill="none" stroke="{v}" stroke-width="2" stroke-dasharray="3 2"/>', a),
    }


# ------------------------------------------------------------------ build
def render(m) -> dict[str, str]:
    out = {}
    for lang in ("en", "ru"):
        for w, suf in ((DESKTOP_W, ""), (PHONE_W, "-mobile")):
            out[f"hero-banner{suf}.{lang}.svg"] = hero(m, lang, w)
            out[f"catalog-map{suf}.{lang}.svg"] = catalog_map(m, lang, w)
            for c in m["courses"]:
                out[f"course-{c['slug']}{suf}.{lang}.svg"] = course_map(m, c, lang, w)
    for name, svg in icons().items():
        out[f"icons/{name}.svg"] = svg
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="exit 1 if any SVG would change")
    ap.add_argument("--root", default=str(catalog.ROOT), help="catalog root (default: this repository)")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    m = catalog.load(root)
    for wmsg in m["warnings"]:
        print("warning:", wmsg, file=sys.stderr)
    files = {root / OUT_REL / k: v for k, v in render(m).items()}
    existing = {p for p in (root / OUT_REL).rglob("*.svg")} if (root / OUT_REL).is_dir() else set()
    orphans = sorted(existing - set(files))
    if a.check:
        stale = [p for p, s in files.items() if not p.exists() or p.read_text(encoding="utf-8") != s]
        for p in stale:
            print("stale:", p.relative_to(root))
        for p in orphans:
            print("orphan:", p.relative_to(root))
        if stale or orphans:
            print("run: python3 tools/build_visuals.py")
            return 1
        print(f"visuals up to date ({len(files)} files)")
        return 0
    for p, s in files.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists() or p.read_text(encoding="utf-8") != s:
            p.write_text(s, encoding="utf-8")
    for p in orphans:
        p.unlink()
        print("removed orphan", p.relative_to(root))
    print(f"wrote visuals ({len(files)} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
