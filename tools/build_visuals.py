#!/usr/bin/env python3
"""Figures of the catalog, drawn by code from the data (EN + RU, desktop + phone twin). Stdlib + PyYAML.

    docs/assets/visuals/hero-banner.<lang>.svg            landing banner: course groups, courses, shared-concept links
    docs/assets/visuals/catalog-map.<lang>.svg            every course by group; lines = shared concepts
    docs/assets/visuals/course-<slug>.<lang>.svg          one concept map per course
    docs/assets/visuals/glance-<slug>.<lang>.svg          "at a glance" strip at the top of each course card
    docs/assets/visuals/NAME-mobile.<lang>.svg            phone twin of each (340 wide; pages show it up to 900 px, style.BREAKPOINT_PX)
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
import itertools
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog  # noqa: E402
from catalog import short  # noqa: E402
from style import (ACCENT, BADGE, CAVEAT_MARK, DASH, DESKTOP_W, LEADING, MOTION_CSS, OPACITY, PHONE_W,  # noqa: E402
                   RADIUS, SPACE, STROKE, SURFACE, TAG, TEXT, TRACKING, WEIGHT, Canvas, LayoutError, badge_w, chips,
                   col, dev_pulse, footer, gcol, glyph, group_badge, header, icon, plural_ru, status_dot, text_w,
                   text_w_wide, text_y, wrap)

B = WEIGHT["bold"]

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
        map_s="Each row is one course. A numbered disc where a row meets a column: those two courses share that many "
              "concepts. Shaded blocks hold the pairs inside one course group.",
        map_s_ph="One card per course group: its courses (dots), linked pairs inside, links to other groups.",
        pairs_in_ph=lambda k: f"{k} {'pair' if k == 1 else 'pairs'} inside",
        pairs_in=lambda n, k: f"{n_courses(n, 'en')} · {k} linked {'pair' if k == 1 else 'pairs'} inside",
        pairs_x=lambda g, k: f"↔ {g}: {k} {'pair' if k == 1 else 'pairs'}",
        caveat_chip="frame: practice / hypotheses / not medical advice",
        shared_h="Concepts shared by two or more courses", top=lambda k, n: f"(the {k} most shared of {n})",
        linked="linked to", none_linked="no shared concepts recorded",
        cm_k="COURSE CONCEPT MAP", cm_name="Course concept map", kicker_sc="Arcanum12th school · ASRP", own_h="Only in this course", sh_h="Shared with other courses", rel_h="Related courses",
        cm_s="Key concepts of the course. Left: concepts found only in this course. Right: each related course with the "
             "concepts it shares (cyan).",
        cm_s_stack="Key concepts of the course. Top: each related course with the concepts it shares (cyan). Below: "
                   "concepts found only in this course.",
        cm_s_ph="Key concepts of the course. Cyan concepts are shared with other courses; the related courses are listed below.",
        cm_s_none="Key concepts of the course. None of them appears in another course of the catalog.",
        key_h="Key concepts", n_sh=lambda n: f"{n} shared",
        also="Also in other catalog courses",
        caveat={"esoteric": "Practice and tradition, not a scientifically confirmed method", "health": "Not medical advice",
                "research": "Research course: claims are hypotheses, not established facts"},
        via="via", no_rel="No related course is recorded for this course.",
        src_ref=lambda n: f"Also drawn: {n} public sources on the topic; the card lists them, with links, under “What it is built on”.",
        sh_ref=lambda xs: (f"Shared with related courses: {xs}. The shared concepts are named, by course, under "
                           "“Related courses” in the card."),
        no_sh="No concept of this course appears in another course of the catalog.",
        drawn="Each course is a dot (filled cyan: on sale on the school website; dashed grey ring: in development, not on sale), "
              "grouped by course group; lines join courses that share concepts",
    ),
    "ru": dict(
        kicker="ШКОЛА ARCANUM12TH · ASRP", title="Каталог курсов",
        sub="Чему учит каждый курс школы, для кого он и на чём построен. Сами курсы продаёт школа; каталог их только "
            "описывает.",
        on_sale=lambda n: f"{n} в продаже", in_dev=lambda n: f"{n} в разработке",
        on_sale_w="в продаже на сайте школы", in_dev_w="в разработке, не продаётся",
        map_k="КАРТА КАТАЛОГА", map_t=lambda m: f"{n_courses(len(m['courses']), 'ru')} в {len(m['groups'])} {plural_ru(len(m['groups']), 'группе', 'группах', 'группах')}, связанных общими понятиями",
        map_s="Каждая строка — один курс. Диск с числом на пересечении строки и столбца: у этих двух курсов столько "
              "общих понятий. Затенённые блоки — пары внутри одной группы курсов.",
        map_s_ph="Карточка — группа курсов: её курсы (точки), связанные пары внутри, связи с другими группами.",
        pairs_in_ph=lambda k: f"пар внутри: {k}",
        pairs_in=lambda n, k: f"{n_courses(n, 'ru')} · связанных пар внутри: {k}",
        pairs_x=lambda g, k: f"↔ {g}: {k} {plural_ru(k, 'пара', 'пары', 'пар')}",
        caveat_chip="рамка: практика / гипотезы / не медицина",
        shared_h="Понятия, общие для двух и более курсов", top=lambda k, n: f"({k} самых частых из {n})",
        linked="связан с", none_linked="общих понятий не записано",
        cm_k="КАРТА ПОНЯТИЙ КУРСА", cm_name="Карта понятий курса", kicker_sc="Школа Arcanum12th · ASRP", own_h="Только в этом курсе", sh_h="Общие с другими курсами", rel_h="Связанные курсы",
        cm_s="Ключевые понятия курса. Слева — понятия только этого курса. Справа — каждый связанный курс и общие с ним "
             "понятия (голубые).",
        cm_s_stack="Ключевые понятия курса. Сверху — каждый связанный курс и общие с ним понятия (голубые). Ниже — "
                   "понятия только этого курса.",
        cm_s_ph="Ключевые понятия курса. Голубые понятия есть и в других курсах; связанные курсы перечислены ниже.",
        cm_s_none="Ключевые понятия курса. Ни одно из них не встречается в других курсах каталога.",
        key_h="Ключевые понятия", n_sh=lambda n: f"общих: {n}",
        also="Есть и в других курсах каталога",
        caveat={"esoteric": "Практика и традиция, не научно подтверждённый метод", "health": "Не медицинская рекомендация",
                "research": "Исследовательский курс: утверждения — гипотезы, не установленные факты"},
        via="через", no_rel="Связанные курсы для этого курса не записаны.",
        src_ref=lambda n: f"Также на рисунке — публичные источники по теме ({n}); карточка перечисляет их со ссылками в разделе «На чём построен».",
        sh_ref=lambda xs: (f"Общие со связанными курсами: {xs}. Общие понятия по курсам названы в разделе "
                           "«Связанные курсы» карточки."),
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
    items.append((n_groups(len(m["groups"]), lang), col("group"), "group"))
    if m["shared"]:
        items.append((n_concepts(len(m["shared"]), lang), col("link"), "link"))
    return items


T["en"].update(links_x="Links between course groups", see_map="Course-by-course links are listed with the catalog map.",
               in_dev_mark="in development, not on sale")
T["ru"].update(links_x="Связи между группами курсов", see_map="Связи курс за курсом перечислены у карты каталога.",
               in_dev_mark="в разработке, не продаётся")


T["en"].update(src_h="Sources on the topic; listing them does not confirm the course's claims",
               kinds={"book": "book", "paper": "paper", "standard": "standard", "archive": "archive", "web": "web"})
T["ru"].update(src_h="Источники по теме; их перечень не подтверждает утверждения курса",
               kinds={"book": "книга", "paper": "статья", "standard": "стандарт", "archive": "архив", "web": "веб"})


def source_line(x, lang) -> str:
    yr = str(x.get("year") or "")
    return x["citation"] + (f" ({yr})" if yr and yr not in x["citation"] else "")


def sources_block(cv: Canvas, c, lang, x, top, bw) -> float:
    """Heading + one row per public source: a kind tag (muted pill) and the wrapped citation. Returns bottom y."""
    t, S = T[lang], cv.S
    y = cv.para(x, top + 14, t["src_h"], S["section"], bw, LEADING["section"], weight=B, fill=gcol(c["group"])) - 6
    kinds = [t["kinds"].get(src.get("kind"), src.get("kind") or "") for src in c["sources"]]
    kw = max((text_w(k, S["small"]) for k in kinds), default=0) + TAG["pad"]     # one tag width: citations align
    for src, kind in zip(c["sources"], kinds):
        th = TAG["h"]
        cv.rect(x, y, kw, th, SURFACE["canvas"], rx=th // 2, stroke=SURFACE["border"])
        cv.text(x + kw / 2, text_y(y, th, S["small"]), kind, S["small"], fill=TEXT["muted"], anchor="middle")
        y = cv.para(x + kw + 10, text_y(y, th, S["label"]), source_line(src, lang), S["label"], bw - kw - 10,
                    S["label"] + LEADING["snug"]) + 6
    return y


def lines(*parts) -> str:
    """Figure <desc>: a summary sentence, then one line per item (pages fold it as a bullet list)."""
    return "\n".join(p for p in parts if p)


def caveat_of(c, lang) -> str:
    """Gold frame marker for esoteric / health / research courses ('' for technical ones)."""
    cav = T[lang]["caveat"]
    return " · ".join(cav[f] for f in ("esoteric", "health", "research") if f in c["frames"])


# ------------------------------------------------------------------ group order (linked groups side by side)
def group_links(m) -> dict:
    """{(i, j): linked course pairs} between groups i < j (indices into m['groups'])."""
    gi = {c["slug"]: i for i, g in enumerate(m["groups"]) for c in g["courses"]}
    out = {}
    for a, b in m["pairs"]:
        i, j = sorted((gi[a], gi[b]))
        if i != j:
            out[(i, j)] = out.get((i, j), 0) + 1
    return out


def grid_order(m, cols: int) -> list:
    """Groups on a cols-wide grid with linked groups adjacent, so no link line crosses another cluster
    (infographic rule: order nodes to minimise long links). Exhaustive up to 8 groups; ties keep metadata order."""
    n, links = len(m["groups"]), group_links(m)
    if n > 8 or not links:
        return list(m["groups"])

    def cost(perm):
        at = {g: divmod(k, cols) for k, g in enumerate(perm)}
        return sum(v * (abs(at[i][0] - at[j][0]) + abs(at[i][1] - at[j][1])) for (i, j), v in links.items())

    best = min(itertools.permutations(range(n)), key=lambda q: (cost(q), q))
    return [m["groups"][k] for k in best]


# ------------------------------------------------------------------ constellation (hero)
def _label_boxes(lb, cx, ly, size) -> list:
    """Boxes (x0, y0, x1, y1) of a centred group label (glyph in front of line 0), padded by 4 units."""
    gw, step, out = size + 5, size + LEADING["tight"], []
    for k, line in enumerate(lb):
        lw = text_w(line, size, True) + (gw if k == 0 else 0)
        base = ly + size + k * step
        out.append((cx - lw / 2 - 4, base - size * 0.8 - 4, cx + lw / 2 + 4, base + size * 0.25 + 4))
    return out


def _crosses(seg, box) -> bool:
    """Does segment ((xa, ya), (xb, yb)) pass through the box? (Sampled; boxes are >= 20 units, steps <= 2.)"""
    (xa, ya), (xb, yb) = seg
    n = max(2, int(math.hypot(xb - xa, yb - ya) / 2))
    return any(box[0] <= xa + (xb - xa) * i / n <= box[2] and box[1] <= ya + (yb - ya) * i / n <= box[3]
               for i in range(n + 1))


def _constellation_layout(cv: Canvas, m, lang, groups, x0, y0, x1, cols, below) -> tuple:
    """Positions for one choice of label placement: below[r] puts row r's group labels under its clusters."""
    n, size = len(groups), cv.S["label"]
    rows, cw = -(-n // cols), (x1 - x0) / cols
    pos, cells, y = {}, [], y0
    for r in range(rows):
        row = groups[r * cols:(r + 1) * cols]
        rad = [0 if len(g["courses"]) == 1 else 10 + 5 * len(g["courses"]) for g in row]
        labels = [wrap(gname(g, lang), size, cw - 12 - (size + 5), True) for g in row]   # room for the glyph
        lab_h = max(len(lb) for lb in labels) * (size + LEADING["tight"])
        hmax = max(rad) + 18
        cy = y + hmax if below[r] else y + lab_h + 8 + hmax
        ly = cy + hmax + 4 if below[r] else y
        for i, (g, rr, lb) in enumerate(zip(row, rad, labels)):
            cx = x0 + cw * (i + 0.5) + (cw * 0.5 / max(len(row), 1) if len(row) < cols else 0) * (cols - len(row))
            cells.append((g, cx, cy, rr, lb, ly))
            for k, c in enumerate(g["courses"]):
                th = -math.pi / 2 + 2 * math.pi * k / len(g["courses"])
                pos[c["slug"]] = (cx + rr * math.cos(th), cy + rr * math.sin(th))
        y = (ly + lab_h if below[r] else cy + hmax) + 16
    boxes = [bx for g, cx, cy, rr, lb, ly in cells for bx in _label_boxes(lb, cx, ly, size)]
    hits = sum(_crosses((pos[a], pos[b]), bx) for (a, b) in m["pairs"] for bx in boxes)
    return hits, pos, cells, y


def constellation(cv: Canvas, m, lang, x0, y0, x1, cols, motion=False) -> float:
    """Course groups as clusters (hub hero pattern); lines join courses that share concepts. Returns bottom y.

    Labels sit above their clusters; a row whose label a link line would cross puts its labels below its clusters
    instead (creative direction r5: a link never runs through a group name; a knockout halo is not enough). Of all
    above/below choices the one with the fewest crossings wins, then the one with the fewest rows changed."""
    n = len(m["groups"])
    cols = max(1, min(cols, n))
    groups = grid_order(m, cols)
    rows = -(-n // cols)
    size = cv.S["label"]
    best = min(((_constellation_layout(cv, m, lang, groups, x0, y0, x1, cols, bl), bl)
                for bl in itertools.product((False, True), repeat=rows)),
               key=lambda t: (t[0][0], sum(t[1]), t[1]))
    _, pos, cells, y = best[0]
    for g, cx, cy, rr, lb, ly in cells:
        cv.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr + 18}" fill="{SURFACE["panel"]}" opacity="{OPACITY["halo"]}" '
               f'stroke="{SURFACE["border"]}" stroke-width="{STROKE["hairline"]}"/>')
    for (a, b), via in m["pairs"].items():
        (xa, ya), (xb, yb) = pos[a], pos[b]
        w = STROKE["hairline"] + 0.5 * min(len(via), 4)      # thicker = more shared concepts
        cv.add(f'<line x1="{xa:.1f}" y1="{ya:.1f}" x2="{xb:.1f}" y2="{yb:.1f}" stroke="{col("link")}" '
               f'stroke-width="{w:.1f}" opacity="{OPACITY["link"]}"/>')
    for g, cx, cy, rr, lb, ly in cells:
        gw = size + 5                                   # group glyph in front of the first label line
        x_start = cx - (gw + text_w(lb[0], size, True)) / 2
        cv.add(glyph(g["id"], x_start + (size + 2) / 2, ly + size * 0.62, size + 2))
        for k, line in enumerate(lb):
            cv.text(cx + (gw / 2 if k == 0 else 0), ly + size + k * (size + LEADING["tight"]), line, size, weight=B,
                    fill=gcol(g["id"]), anchor="middle", halo=True)
        for c in g["courses"]:
            if motion and c["status"] != "on-sale":
                cv.add(dev_pulse(*pos[c["slug"]], 6.5))
            cv.add(status_dot(c["status"], *pos[c["slug"]], 6.5))
    return y


def group_link_items(m, lang):
    gl = group_links(m)
    return [T[lang]["pairs_x"](f"{gname(m['groups'][i], lang)} ↔ {gname(m['groups'][j], lang)}", v)[2:]   # drop "↔ "
            for (i, j), v in sorted(gl.items())]


def hero_desc(m, lang):
    t = T[lang]
    on, dev = counts(m)
    head = (f"{t['kicker_sc']}. {m['title_' + lang]}. {t['sub']} {n_courses(len(m['courses']), lang)}: "
            f"{t['on_sale'](on)}" + (f", {t['in_dev'](dev)}" if dev else "") + f". {t['drawn']}.")
    groups = [f"{gname(g, lang)}: " + ", ".join(short(c, lang) + ("" if c["status"] == "on-sale" else f" ({t['in_dev_mark']})")
                                                for c in g["courses"]) for g in m["groups"]]
    gl = group_link_items(m, lang)
    return lines(head, *groups, (f"{t['links_x']}: " + "; ".join(gl) + ".") if gl else "", t["see_map"])


def hero(m, lang, w):
    t = T[lang]
    cv = Canvas(w)
    S = cv.S
    if not cv.phone:
        gx1, x0 = HERO_ART_X1, HERO_TEXT_X   # title on one line at 44, as the hub / press / school banners
        yb = constellation(cv, m, lang, cv.pad, 22, gx1, -(-len(m["groups"]) // 2) if len(m["groups"]) > 3 else len(m["groups"]), motion=True)
        maxw = w - x0 - cv.pad
        cv.text(w - cv.pad, 40, "ASRP", S["brand"], weight=B, fill=ACCENT["cyan"], anchor="end")
        y = cv.para(x0, 70, t["kicker"], S["kicker"], maxw - 50, S["kicker"] + LEADING["normal"], weight=B,
                    fill=ACCENT["violet"], spacing=TRACKING["kicker"])
        y = cv.para(x0, y + S["hero"] - 6, t["title"], S["hero"], maxw, S["hero"] + LEADING["tight"], weight=B)
        y = cv.para(x0, y + SPACE["2xs"], t["sub"], S["sub"], maxw, S["sub"] + LEADING["normal"], fill=TEXT["muted"])
        y = chips(cv, x0, y + 6, legend_items(m, lang, cv), w - cv.pad)
        h = max(yb, y) + 24
    else:
        cv.text(w - cv.pad, 32, "ASRP", S["brand"], weight=B, fill=ACCENT["cyan"], anchor="end")
        yb = constellation(cv, m, lang, cv.pad, 40, w - cv.pad, 2)
        y = cv.para(cv.pad, yb + SPACE["md"], t["kicker"], S["kicker"], w - 2 * cv.pad, S["kicker"] + LEADING["normal"],
                    weight=B, fill=ACCENT["violet"], spacing=TRACKING["kicker"])
        y = cv.para(cv.pad, y + S["hero"] - 8, t["title"], S["hero"], w - 2 * cv.pad, S["hero"] + LEADING["tight"],
                    weight=B)
        y = cv.para(cv.pad, y + 2, t["sub"], S["sub"], w - 2 * cv.pad, S["sub"] + LEADING["normal"], fill=TEXT["muted"])
        y = chips(cv, cv.pad, y + SPACE["2xs"], legend_items(m, lang, cv))
        h = y + 22
    motion = not cv.phone and any(c["status"] != "on-sale" for c in m["courses"])
    return cv.svg(h, f"{m['title_' + lang]}", hero_desc(m, lang), lang, style=MOTION_CSS if motion else "")


# ------------------------------------------------------------------ catalog map
def partners(m, slug):
    out = []
    for (a, b), via in m["pairs"].items():
        if slug in (a, b):
            out.append((b if a == slug else a, via))
    return out


def catalog_desc(m, lang, phone=False):
    t = T[lang]
    if phone:
        gl = group_links(m)
        idx = {g["id"]: i for i, g in enumerate(m["groups"])}
        rows = []
        for g in grid_order(m, 1):
            i = idx[g["id"]]
            inside = sum(1 for a, b in m["pairs"] if a in {c["slug"] for c in g["courses"]} and b in {c["slug"] for c in g["courses"]})
            xs = [t["pairs_x"](gname(m["groups"][j if i == k else k], lang), v)[2:] for (k, j), v in gl.items() if i in (k, j)]
            rows.append(f"{gname(g, lang)}: " + ", ".join(short(c, lang) for c in g["courses"]) + f" — {t['pairs_in'](len(g['courses']), inside)}"
                        + ("; " + "; ".join(xs) if xs else ""))
        return lines(f"{t['map_t'](m)}. {t['map_s_ph']}", *rows)
    rows = []
    for g in m["groups"]:
        for c in g["courses"]:
            p = partners(m, c["slug"])
            st = t["on_sale_w"] if c["status"] == "on-sale" else t["in_dev_w"]
            rel = (f"{t['linked']}: " + ", ".join(f"{cname(m, s, lang)} ({len(v)})" for s, v in p)) if p else t["none_linked"]
            rows.append(f"{short(c, lang)} ({gname(g, lang)}; {st}): {rel}")
    sh = "; ".join(f"{e[lang]} ({len(e['courses'])})" for e in m["shared"])
    return lines(f"{t['map_t'](m)}. {t['map_s']}", *rows, f"{t['shared_h']}: {sh}." if sh else "")


def catalog_matrix(cv: Canvas, m, lang, y) -> float:
    """Desktop: course-by-course matrix (data-viz rule: a matrix instead of crossing lines once a node has many links).
    Rows and numbered columns follow the group order; a disc holds the number of shared concepts of the pair."""
    lab = cv.S["label"]
    order = [c for g in m["groups"] for c in g["courses"]]
    num = {c["slug"]: k + 1 for k, c in enumerate(order)}
    n_sh = {}
    for (a, b), via in m["pairs"].items():
        n_sh[(a, b)] = n_sh[(b, a)] = len(via)
    gap = SPACE["xs"]
    name_x = cv.pad + 42
    lw = max(text_w_wide(short(c, lang), lab, True) + (22 if caveat_of(c, lang) else 0) for c in order) + 42 + 14
    cw = min(36.0, (cv.w - 2 * cv.pad - lw - gap * (len(m["groups"]) - 1)) / len(order))
    if cw < 27:     # a disc of r >= 10.5 still holds a 14-unit number
        raise LayoutError(f"catalog matrix columns too narrow ({cw:.0f})")
    rh = cw
    x_end = cv.w - cv.pad
    colx, x = {}, x_end - (cw * len(order) + gap * (len(m["groups"]) - 1))
    mx0 = x
    for g in m["groups"]:
        for c in g["courses"]:
            colx[c["slug"]] = x + cw / 2
            x += cw
        x += gap
    for c in order:
        cv.text(colx[c["slug"]], y + 14, str(num[c["slug"]]), lab, weight=B, fill=TEXT["muted"], anchor="middle")
    y += 24
    rows, blocks = {}, []
    for g in m["groups"]:
        cv.add(f'<line x1="{cv.pad}" y1="{y + 3:.1f}" x2="{x_end}" y2="{y + 3:.1f}" stroke="{SURFACE["border"]}"/>')
        cv.add(glyph(g["id"], cv.pad + 8, y + 16, 16))
        cv.text(cv.pad + 22, y + 21, gname(g, lang), cv.S["section"], weight=B, fill=gcol(g["id"]),
                maxw=mx0 - cv.pad - 30)
        y += 28
        top = y
        for c in g["courses"]:
            rows[c["slug"]] = y + rh / 2
            y += rh
        blocks.append((g, top, y))
    for g, top, bot in blocks:      # pairs inside one group: shaded diagonal block
        xs = [colx[c["slug"]] for c in g["courses"]]
        cv.rect(min(xs) - cw / 2, top, max(xs) - min(xs) + cw, bot - top, SURFACE["raised"], rx=RADIUS["block"],
                stroke=gcol(g["id"]))
        cv.els[-1] = cv.els[-1].replace("/>", f' stroke-opacity="{OPACITY["card"]}"/>')
    for c in order:                 # faint row guide from the name to the last column
        yy = rows[c["slug"]]
        cv.add(f'<line x1="{mx0 - 6:.1f}" y1="{yy:.1f}" x2="{x_end:.1f}" y2="{yy:.1f}" stroke="{SURFACE["border"]}" '
               f'stroke-opacity="{OPACITY["guide"]}"/>')
    for a in order:
        for b in order:
            cx, cy = colx[b["slug"]], rows[a["slug"]]
            k = n_sh.get((a["slug"], b["slug"]))
            if a is b:
                cv.add(f'<line x1="{cx - 5:.1f}" y1="{cy:.1f}" x2="{cx + 5:.1f}" y2="{cy:.1f}" stroke="{TEXT["muted"]}" '
                       f'stroke-opacity="{OPACITY["diagonal"]}" stroke-width="{STROKE["outline"]}"/>')
            elif k:
                r = min(cw / 2 - 3, 9.5 + 1.0 * (k - 1))
                cv.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{col("link")}"/>')
                cv.text(cx, cy + lab * 0.36, str(k), lab, weight=B, fill=TEXT["on_accent"], anchor="middle")
            else:
                cv.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.6" fill="{TEXT["muted"]}" opacity="{OPACITY["empty"]}"/>')
    for c in order:
        yy = rows[c["slug"]]
        cv.text(cv.pad + 18, yy + lab * 0.36, str(num[c["slug"]]), lab, weight=B, fill=TEXT["muted"], anchor="end")
        cv.add(status_dot(c["status"], cv.pad + 30, yy, 5))
        cv.text(name_x, yy + lab * 0.36, short(c, lang), lab, weight=B, maxw=mx0 - name_x - 30)
        if caveat_of(c, lang):    # one aligned column of gold diamonds, left of the matrix
            cv.text(mx0 - 20, yy + lab * 0.36, CAVEAT_MARK, lab, fill=col("caveat"), anchor="middle")
    return y + SPACE["xs"]


def catalog_groups_phone(cv: Canvas, m, lang, y) -> float:
    """Phone: one card per course group (courses as status dots, pairs inside, links to other groups)."""
    t, S = T[lang], cv.S
    gl = group_links(m)
    idx = {g["id"]: i for i, g in enumerate(m["groups"])}
    x0, bw = cv.pad, cv.w - 2 * cv.pad
    for g in grid_order(m, 1):
        i = idx[g["id"]]
        slugs = {c["slug"] for c in g["courses"]}
        inside = sum(1 for a, b in m["pairs"] if a in slugs and b in slugs)
        at = len(cv.els)
        top = y
        cv.add(glyph(g["id"], x0 + 22, y + 19, 16))
        yy = cv.para(x0 + 36, y + 24, gname(g, lang), S["section"], bw - 50, LEADING["section"], weight=B,
                     fill=gcol(g["id"]))
        for k, c in enumerate(g["courses"]):     # one dot per course, then the pair count on the same line
            cv.add(status_dot(c["status"], x0 + 20 + k * 18, yy - 5, 5))
        xt = x0 + 20 + len(g["courses"]) * 18
        yy = cv.para(xt, yy, t["pairs_in_ph"](inside), S["small"], x0 + bw - 14 - xt, S["small"] + LEADING["normal"],
                     fill=TEXT["muted"])
        for (a, b), v in sorted(gl.items()):
            if i in (a, b):
                other = m["groups"][b if a == i else a]
                yy = cv.para(x0 + 14, yy, t["pairs_x"](gname(other, lang), v), S["small"], bw - 28,
                             S["small"] + LEADING["normal"], weight=B, fill=col("link"))
        h = yy - top - 4
        cv.els.insert(at, f'<rect x="{x0}" y="{top:.1f}" width="{bw}" height="{h:.1f}" rx="{RADIUS["panel"]}" '
                          f'fill="{SURFACE["panel"]}" stroke="{gcol(g["id"])}" stroke-opacity="{OPACITY["card"]}"/>')
        y = top + h + 10
    return y


def catalog_map(m, lang, w):
    t = T[lang]
    cv = Canvas(w)
    y = header(cv, t["map_k"], t["map_t"](m), t["map_s_ph"] if cv.phone else t["map_s"])
    on, dev = counts(m)     # phone: the counted short labels fit one line
    leg = [(t["on_sale"](on) if cv.phone else t["on_sale_w"], col("on-sale"), "on-sale")]
    if dev:
        leg.append((t["in_dev"](dev) if cv.phone else t["in_dev_w"], col("in-development"), "in-development"))
    if any(caveat_of(c, lang) for c in m["courses"]) and not cv.phone:
        leg.append((f"{CAVEAT_MARK} {t['caveat_chip']}", col("caveat"), None))
    y = chips(cv, cv.pad, y + 4, leg) + 14
    y = catalog_groups_phone(cv, m, lang, y) if cv.phone else catalog_matrix(cv, m, lang, y)
    if m["shared"] and not cv.phone:     # phone: the shared concepts are in the list on the page, not in the image
        k = min(len(m["shared"]), 16)
        y = cv.para(cv.pad, y + 14, t["shared_h"], cv.S["section"], w - 2 * cv.pad, LEADING["section"], weight=B)
        if k < len(m["shared"]):
            y = cv.para(cv.pad, y, t["top"](k, len(m["shared"])), cv.S["label"], w - 2 * cv.pad,
                        cv.S["label"] + LEADING["snug"], fill=TEXT["muted"])
        # concepts are cyan wherever they are drawn (course cards too); violet stays for the course pairs above
        y = chips(cv, cv.pad, y, [(f"{e[lang]} · {len(e['courses'])}", col("shared"), None)
                                  for e in m["shared"][:k]]) + 10
    y = footer(cv, y + SPACE["xs"], SRC[lang])
    return cv.svg(y, t["map_t"](m), catalog_desc(m, lang, cv.phone), lang)


# ------------------------------------------------------------------ course concept map
def split_concepts(m, c):
    via = {v for r in c["related"] for v in r["via"]}
    shared, own = [], []
    for k in c["concepts"]:
        others = [s for s in m["concept_index"].get(k["id"], {}).get("courses", []) if s != c["slug"]]
        (shared if (k["id"] in via or others) else own).append(k)
    return shared, own


def lanes(m, c, lang):
    """[(related course or None, [concept names])]: one lane per related course (most shared first), then the
    shared concepts that no related course lists ('also' lane)."""
    names = {k["id"]: k[lang] for k in c["concepts"]}
    shared, _ = split_concepts(m, c)
    rel = sorted(enumerate(c["related"]), key=lambda e: (-len(e[1]["via"]), e[0]))
    out, seen = [], set()
    for _, r in rel:
        seen |= set(r["via"])
        out.append((m["by_slug"][r["slug"]],
                    [names.get(v) or m["concept_index"].get(v, {}).get(lang, v) for v in r["via"]]))
    rest = [k[lang] for k in shared if k["id"] not in seen]
    if rest:
        out.append((None, rest))
    return out


def course_desc(m, c, lang):
    t = T[lang]
    shared, own = split_concepts(m, c)
    title = short(c, lang)     # the full site title is the card's H1 just above: the short name here
    head = f"{t['cm_name']}: {title}" + ("" if title.rstrip().endswith((".", "!", "?", "…")) else ".")   # no "data.."
    if not shared and not c["related"]:
        return lines(head + f" {t['cm_s_none']}", f"{t['key_h']}: " + ", ".join(k[lang] for k in own) + ".",
                     t["src_ref"](len(c["sources"])) if c["sources"] else "")   # the card lists them, with links
    # Each fact once (visual review r5): the card's "Related courses" section already names the shared concepts of
    # every related course, so the description gives only the counts per course and lists the concepts no other
    # text on the card names: those only in this course (and any shared with a course that is not related).
    ls = lanes(m, c, lang)
    rel = ", ".join(f"{short(rc, lang)} ({len(v)})" for rc, v in ls if rc is not None)
    rows = [f"{t['also']} ({t['n_sh'](len(v))}): " + ", ".join(v) + "." for rc, v in ls if rc is None]
    return lines(head, f"{t['own_h']}: " + (", ".join(k[lang] for k in own) or "—") + ".",
                 t["sh_ref"](rel) if rel else "", *rows, "" if c["related"] else t["no_rel"])


def box(cv, x, y, bw, label, colour, filled) -> float:
    """A fixed-width concept box with wrapped text; returns its height."""
    size = cv.S["label"]
    lines_ = wrap(label, size, bw - 30, True)
    lh = size + LEADING["tight"]
    h = 12 + len(lines_) * lh
    cv.rect(x, y, bw, h, SURFACE["canvas"], rx=min(RADIUS["box"], h / 2), stroke=colour, sw=STROKE["outline"])
    if not filled:   # own concepts: quieter outline, so the shared (cyan) concepts lead the eye
        cv.els[-1] = cv.els[-1].replace("/>", f' stroke-opacity="{OPACITY["own"]}"/>')
    b0 = text_y(y, h, size) - (len(lines_) - 1) * lh / 2   # first baseline, block optically centred
    if filled:
        cv.add(f'<circle cx="{x + 12:.1f}" cy="{b0 - size * 0.36:.1f}" r="4" fill="{colour}"/>')
    else:
        cv.add(f'<circle cx="{x + 12:.1f}" cy="{b0 - size * 0.36:.1f}" r="3.4" fill="none" stroke="{colour}" '
               f'stroke-width="{STROKE["outline"]}"/>')
    for k, ln in enumerate(lines_):
        cv.text(x + 22, b0 + k * lh, ln, size, weight=B, fill=TEXT["primary"] if filled else TEXT["muted"],
                maxw=bw - 26)
    return h


def own_columns(cv, own, lang, x, top, width, ncols) -> float:
    """Own-concept boxes in ncols equal columns (filled column by column, balanced); returns the bottom y."""
    gap = SPACE["md"]
    colw = (width - gap * (ncols - 1)) / ncols
    per = -(-len(own) // ncols) if own else 0
    bottom = top
    for k in range(ncols):
        ya = top
        for item in own[k * per:(k + 1) * per]:
            ya += box(cv, x + k * (colw + gap), ya, colw, item[lang], col("own"), False) + SPACE["xs"]
        bottom = max(bottom, ya)
    return bottom


def lanes_block(cv, m, c, lang, rx, rw, yr) -> float:
    """One panel per related course: status dot, name, the count right-aligned, the shared concepts as chips."""
    t, S = T[lang], cv.S
    for rc, vias in lanes(m, c, lang):
        at = len(cv.els)
        if rc is not None:
            cv.add(status_dot(rc["status"], rx + 16, yr + 17, 5))
            # count right-aligned in the lane (one column for every lane, whatever the title's font width)
            tag = t["n_sh"](len(vias))
            tw = text_w_wide(tag, S["label"])
            cv.text(rx + 30, yr + 22, short(rc, lang), S["section"], weight=B, maxw=rw - 44 - tw - 16)
            cv.text(rx + rw - 14, yr + 22, tag, S["label"], fill=TEXT["muted"], anchor="end")
        else:
            cv.text(rx + 14, yr + 22, t["also"], S["section"], weight=B, fill=TEXT["muted"], maxw=rw - 28)
        yb = chips(cv, rx + 14, yr + 34, [(v, col("shared"), None) for v in vias], rx + rw - 12)
        h = yb + SPACE["sm"] - yr
        dev = rc is not None and rc["status"] != "on-sale"
        cv.els.insert(at, f'<rect x="{rx}" y="{yr:.1f}" width="{rw}" height="{h:.1f}" rx="{RADIUS["panel"]}" '
                          f'fill="{SURFACE["panel"]}" stroke="{col("link")}" stroke-opacity="{OPACITY["lane"]}"'
                          + (f' stroke-dasharray="{DASH["lane"]}"' if dev else "") + '/>')
        yr += h + SPACE["sm"]
    return yr


def is_stacked(m, c, lang, own) -> bool:
    """Desktop: stack the map when the lanes would fill under 55 % of the own column's height (infographic r4)."""
    if len(own) < 6:
        return False
    scratch = Canvas(DESKTOP_W)
    ya = own_columns(scratch, own, lang, scratch.pad, 0, 290, 1)
    yr = lanes_block(scratch, m, c, lang, 346, DESKTOP_W - scratch.pad - 346, 0)
    return yr < 0.55 * ya


def course_map(m, c, lang, w):
    t = T[lang]
    cv = Canvas(w)
    S = cv.S
    shared, own = split_concepts(m, c)
    none = not shared and not c["related"]
    stacked = not cv.phone and not none and is_stacked(m, c, lang, own)
    cav = caveat_of(c, lang)
    lede = (t["cm_s_none"] if none else t["cm_s_ph"] if cv.phone else t["cm_s_stack"] if stacked else t["cm_s"])
    gc, gn = gcol(c["group"]), gname(c["group_obj"], lang)
    bw_ = badge_w(cv, gn)
    if not cv.phone:     # group badge (glyph + name, tinted) top right, kicker in the group accent
        group_badge(cv, w - cv.pad - bw_, 20, c["group"], gn)
    y = header(cv, t["cm_k"], short(c, lang), lede, note=f"{CAVEAT_MARK} {cav}" if cav else "", kcol=gc,
               kmaxw=None if cv.phone else w - 2 * cv.pad - bw_ - 16)
    if cv.phone:
        group_badge(cv, cv.pad, y + 2, c["group"], gn)
        y += 2 + BADGE["h"] + 22
    if not cv.phone and none:
        # nothing shared (e.g. Finsler): key concepts on the left, the public sources the course draws on on the right
        top = y + 8
        colw, sx = 400, cv.pad + 432
        sw = w - cv.pad - sx
        cv.text(cv.pad, top + 14, t["key_h"], S["section"], weight=B, fill=TEXT["muted"], maxw=colw)
        ya = top + 28
        for k in own:
            ya += box(cv, cv.pad, ya, colw, k[lang], col("own"), False) + SPACE["xs"]
        ys = sources_block(cv, c, lang, sx, top, sw)
        y = max(ya, ys) + 6
    elif not cv.phone and stacked:
        # one related course and a long own list (e.g. UAP): side by side, more than half the canvas stayed empty.
        # Stacked instead: the related-course lanes across the full width, then the own concepts in three columns.
        top = y + 8
        cv.text(cv.pad, top + 14, t["sh_h"], S["section"], weight=B, fill=col("shared"), maxw=w - 2 * cv.pad)
        yr = lanes_block(cv, m, c, lang, cv.pad, w - 2 * cv.pad, top + 28)
        cv.text(cv.pad, yr + 22, t["own_h"], S["section"], weight=B, fill=TEXT["muted"], maxw=w - 2 * cv.pad)
        y = own_columns(cv, own, lang, cv.pad, yr + 36, w - 2 * cv.pad, 3) + 6
    elif not cv.phone:
        ax, colw, rx = cv.pad, 290, 346
        top = y + 8
        cv.text(ax, top + 14, t["own_h"], S["section"], weight=B, fill=TEXT["muted"], maxw=colw)
        cv.text(rx, top + 14, t["sh_h"], S["section"], weight=B, fill=col("shared"), maxw=w - cv.pad - rx)
        ya = own_columns(cv, own, lang, ax, top + 28, colw, 1)
        yr = lanes_block(cv, m, c, lang, rx, w - cv.pad - rx, top + 28)
        y = max(ya, yr) + 6
    else:
        if shared:
            y = cv.para(cv.pad, y + SPACE["sm"], t["sh_h"], S["section"], w - 2 * cv.pad, LEADING["section"], weight=B,
                        fill=col("shared"))
            y = chips(cv, cv.pad, y - 4, [(k[lang], col("shared"), None) for k in shared]) + 6
        if own:
            y = cv.para(cv.pad, y + 26, t["key_h"] if none else t["own_h"], S["section"], w - 2 * cv.pad,
                        LEADING["section"], weight=B, fill=TEXT["muted"])
            y = chips(cv, cv.pad, y - 4, [(k[lang], col("own"), None) for k in own]) + 6
        if none and c["sources"]:
            y = sources_block(cv, c, lang, cv.pad, y + SPACE["xs"], w - 2 * cv.pad)
        if not none:
            y = cv.para(cv.pad, y + 26, t["rel_h"], S["section"], w - 2 * cv.pad, LEADING["section"], weight=B,
                        fill=col("link"))
            for rc, vias in lanes(m, c, lang):
                if rc is not None:
                    cv.add(status_dot(rc["status"], cv.pad + 6, y - S["label"] * 0.35, 5))
                    y = cv.para(cv.pad + 18, y, short(rc, lang), S["label"], w - 2 * cv.pad - 18,
                                S["label"] + LEADING["normal"], weight=B)
                else:
                    y = cv.para(cv.pad + 18, y, t["also"], S["label"], w - 2 * cv.pad - 18,
                                S["label"] + LEADING["normal"], weight=B, fill=TEXT["muted"])
                y = cv.para(cv.pad + 18, y, f"{t['via']}: " + ", ".join(vias), S["small"], w - 2 * cv.pad - 18,
                            S["small"] + LEADING["normal"], fill=col("shared")) + SPACE["xs"]   # concept names: cyan
    y = footer(cv, y + SPACE["sm"], ("Data: " if lang == "en" else "Данные: ") + f"data/courses/{c['slug']}.yaml")
    return cv.svg(y, f"{t['cm_name']}: {short(c, lang)}", course_desc(m, c, lang), lang, band=gc)


# ------------------------------------------------------------------ "at a glance" strip (top of each course card)
LANG_NAME = {"en": ("English", "английский"), "ru": ("Russian", "русский"), "kk": ("Kazakh", "казахский")}
T["en"].update(
    gl_k="AT A GLANCE", gl_name="At a glance", gl_dev_size="in development", gl_group="GROUP", gl_status="STATUS", gl_frame="FRAME", gl_size="SIZE", gl_lang="LANGUAGES",
    gl_on=("On sale", "on the school website"), gl_dev=("In development", "not on sale"),
    gl_frames={"esoteric": "Practice and tradition", "health": "Not medical advice", "research": "Research course",
               "technical": "Educational course"},
    gl_lessons=lambda n: f"{n} {'lesson' if n == 1 else 'lessons'}", gl_modules=lambda n: f"{n} {'module' if n == 1 else 'modules'}",
    gl_lz="lessons not listed yet", gl_repo="from the course repository", gl_none="not stated",
)
T["ru"].update(
    gl_k="КОРОТКО", gl_name="Коротко", gl_dev_size="в разработке", gl_group="ГРУППА", gl_status="СТАТУС", gl_frame="РАМКА", gl_size="ОБЪЁМ", gl_lang="ЯЗЫКИ",
    gl_on=("В продаже", "на сайте школы"), gl_dev=("В разработке", "не продаётся"),
    gl_frames={"esoteric": "Практика и традиция", "health": "Не медицинская рекомендация", "research": "Исследовательский курс",
               "technical": "Учебный курс"},
    gl_lessons=lambda n: f"{n} {plural_ru(n, 'урок', 'урока', 'уроков')}",
    gl_modules=lambda n: f"{n} {plural_ru(n, 'модуль', 'модуля', 'модулей')}",
    gl_lz="уроки пока не указаны", gl_repo="по репозиторию курса", gl_none="не указано",
)


def glance_cells(c, lang):
    """[(label, [(text, colour, bold, mark)])]: status, frame, size, languages (the group is the emblem). The price
    is not drawn: it stands once, with its date, on the card's Price line."""
    t = T[lang]
    on = c["status"] == "on-sale"
    st_main, st_sub = t["gl_on"] if on else t["gl_dev"]
    status = [(st_main, TEXT["primary"], True, c["status"]), (st_sub, TEXT["muted"], False, None)]
    frame = [(t["gl_frames"].get(f, f), col("caveat") if f != "technical" else TEXT["primary"], True,
              CAVEAT_MARK if f != "technical" else "◇") for f in c["frames"]]
    f = c["format"]
    les, lsrc = f.get("lessons", (None, None))
    mod, msrc = f.get("modules", (None, None))
    size = []
    if not on:      # cautious owner rule: no lesson / module counts for a course in development
        les = mod = None
        size.append((t["gl_dev_size"], TEXT["muted"], False, None))
    if les:
        size.append((t["gl_lessons"](les), TEXT["primary"], True, None))
    if mod:
        size.append((t["gl_modules"](mod), TEXT["primary"], True, None))
    if les == 0:
        size.append((t["gl_lz"], TEXT["muted"], False, None))
    if not size:
        size.append((t["gl_none"], TEXT["muted"], False, None))
    if any(str(x or "").startswith("repo") for x, v in ((lsrc, les), (msrc, mod)) if v):
        size.append((t["gl_repo"], TEXT["muted"], False, None))
    langs = f.get("languages", (None, None))[0]
    langs = langs if isinstance(langs, list) else [langs] if langs else []
    k = 0 if lang == "en" else 1
    names = [LANG_NAME.get(str(x).lower(), (str(x), str(x)))[k] for x in langs]
    if lang == "ru" and names:
        names[0] = names[0][:1].upper() + names[0][1:]
    lg = [(", ".join(names), TEXT["primary"], True, None)] if names else [(t["gl_none"], TEXT["muted"], False, None)]
    return [(t["gl_status"], status), (t["gl_frame"], frame), (t["gl_size"], size), (t["gl_lang"], lg)]


def _cell_value(cv: Canvas, x, y, maxw, items) -> float:
    """Value lines of one strip cell from baseline y; a status dot or a frame diamond leads its line."""
    S = cv.S
    for text, colour, bold, mark in items:
        size = S["sub"] if bold else S["label"]
        xt = x
        if mark in ("on-sale", "in-development"):
            cv.add(status_dot(mark, x + 6, y - size * 0.35, 5))
            xt = x + 18
        elif mark:
            cv.text(x, y, mark, size, fill=colour)
            xt = x + text_w(mark, size) + 6
        y = cv.para(xt, y, text, size, x + maxw - xt, size + LEADING["snug"], weight=B if bold else WEIGHT["regular"],
                    fill=colour)
    return y


def glance_desc(m, c, lang):
    t = T[lang]
    parts = [f"{t['gl_group'].capitalize()}: {gname(c['group_obj'], lang)}"]
    for label, items in glance_cells(c, lang):
        parts.append(f"{label.capitalize()}: " + ", ".join(x[0] for x in items))
    return lines(f"{t['gl_name']}: {short(c, lang)}.", *parts)


def glance(m, c, lang, w):
    """Card head strip: the group emblem (tinted tile + glyph + name) and status, frame, size, languages cells."""
    t = T[lang]
    cv = Canvas(w)
    S = cv.S
    gc, gn, gid = gcol(c["group"]), gname(c["group_obj"], lang), c["group"]
    cells = glance_cells(c, lang)
    lab = S["label"]

    def label(x, y, s):
        cv.text(x, y, s, lab, weight=B, fill=TEXT["muted"], spacing=TRACKING["kicker"])

    if not cv.phone:
        top, tile = 26, 64
        cv.add(f'<rect x="{cv.pad}" y="{top}" width="{tile}" height="{tile}" rx="{RADIUS["icon"]}" fill="{gc}" '
               f'fill-opacity="{OPACITY["tint"]}" stroke="{gc}" stroke-opacity="{OPACITY["card"]}" '
               f'stroke-width="{STROKE["outline"]}"/>')
        cv.add(glyph(gid, cv.pad + tile / 2, top + tile / 2, 36))
        x = cv.pad + tile + 18
        widths = [170, 165, 225, 170]          # group, status, frame, size; languages takes the rest (132)
        widths.append(w - cv.pad - x - sum(widths))
        ys = []
        label(x, top + 14, t["gl_group"])
        ys.append(cv.para(x, top + 38, gn, S["sub"] + 1, widths[0] - 16, S["sub"] + 1 + LEADING["snug"], weight=B,
                          fill=gc))
        x += widths[0]
        for (lb, items), cw in zip(cells, widths[1:]):
            cv.add(f'<line x1="{x - 14:.1f}" y1="{top + 2}" x2="{x - 14:.1f}" y2="{top + tile - 2}" '
                   f'stroke="{SURFACE["border"]}"/>')
            label(x, top + 14, lb)
            ys.append(_cell_value(cv, x, top + 38, cw - 18, items))
            x += cw
        h = max(max(ys) + 6, top + tile + 22)
    else:
        top, tile = 22, 48
        cv.add(f'<rect x="{cv.pad}" y="{top}" width="{tile}" height="{tile}" rx="{RADIUS["icon"]}" fill="{gc}" '
               f'fill-opacity="{OPACITY["tint"]}" stroke="{gc}" stroke-opacity="{OPACITY["card"]}" '
               f'stroke-width="{STROKE["outline"]}"/>')
        cv.add(glyph(gid, cv.pad + tile / 2, top + tile / 2, 28))
        x = cv.pad + tile + 14
        label(x, top + 16, t["gl_group"])
        y = cv.para(x, top + 38, gn, S["sub"], w - cv.pad - x, S["sub"] + LEADING["snug"], weight=B, fill=gc)
        y = max(y, top + tile + 8) + 18
        lw = max(text_w(lb, lab, True) + TRACKING["kicker"] * len(lb) for lb, _ in cells) + 14
        for lb, items in cells:
            cv.add(f'<line x1="{cv.pad}" y1="{y - 20:.1f}" x2="{w - cv.pad}" y2="{y - 20:.1f}" '
                   f'stroke="{SURFACE["border"]}"/>')
            label(cv.pad, y, lb)
            y = _cell_value(cv, cv.pad + lw, y, w - 2 * cv.pad - lw, items) + 14
        h = y - 2
    return cv.svg(h, f"{t['gl_name']}: {short(c, lang)}", glance_desc(m, c, lang), lang, band=gc)


# ------------------------------------------------------------------ icons (hub/press vocabulary + course-specific)
def icons() -> dict[str, str]:
    a, a2, v, im = ACCENT["cyan"], ACCENT["violet"], ACCENT["green"], ACCENT["gold"]
    mu, tx, bg = TEXT["muted"], TEXT["primary"], SURFACE["canvas"]
    sw = f'fill="none" stroke-width="{STROKE["icon"]}" stroke-linecap="round" stroke-linejoin="round"'
    ln = f'stroke-width="{STROKE["line"]}"'           # plain icon line
    rb, rt = RADIUS["bar"], RADIUS["tile"]
    return {
        "courses": icon(f'<path d="M12 20 Q22 15 32 20 V50 Q22 45 12 50 Z" stroke="{a}" {sw}/>'
                        f'<path d="M52 20 Q42 15 32 20 V50 Q42 45 52 50 Z" stroke="{a}" {sw}/>'
                        f'<path d="M17 27 H26 M17 33 H26 M38 27 H47 M38 33 H47" stroke="{mu}" {ln} stroke-linecap="round"/>', a),
        # Icons follow the colour rule of style.py (typographer r5): gold only on "disclaimer" (read with care); the
        # "Course groups" leaves are cyan / violet / cyan (hub's green leaf would read as a 4th group, gold as a caveat)
        "families": icon(f'<path d="M32 22 V30 M32 30 L18 42 M32 30 V42 M32 30 L46 42" stroke="{mu}" {sw}/>'
                         f'<circle cx="32" cy="17" r="6" fill="{a}"/><circle cx="18" cy="46" r="5" fill="{a}"/>'
                         f'<circle cx="32" cy="46" r="5" fill="{a2}"/><circle cx="46" cy="46" r="5" fill="{a}"/>', a),
        "map": icon(f'<path d="M18 20 L32 30 L46 18 M18 20 L22 44 L32 30 L44 46 M46 18 L44 46" stroke="{a2}" {ln} fill="none" opacity="{OPACITY["icon_line"]}"/>'
                    f'<circle cx="18" cy="20" r="4.5" fill="{a}"/><circle cx="46" cy="18" r="4.5" fill="{a}"/>'
                    f'<circle cx="32" cy="30" r="5.5" fill="{tx}"/><circle cx="22" cy="44" r="4.5" fill="{a}"/>'
                    f'<circle cx="44" cy="46" r="4.5" fill="{bg}" stroke="{mu}" stroke-width="{STROKE["mark"]}" stroke-dasharray="{DASH["icon_ring"]}"/>', a2),
        "disclaimer": icon(f'<path d="M32 13 L52 49 H12 Z" stroke="{im}" {sw}/><path d="M32 26 V38" stroke="{im}" stroke-width="{STROKE["emphasis"]}" stroke-linecap="round"/>'
                           f'<circle cx="32" cy="44" r="2.4" fill="{im}"/>', im),
        "structure": icon(f'<path d="M14 18 H25 L28 22 H40 V30 H14 Z" stroke="{a2}" {sw}/>'
                          f'<path d="M20 30 V48 M20 38 H30 M20 48 H30" stroke="{mu}" {sw}/>'
                          f'<rect x="31" y="34" width="16" height="8" rx="{rt}" stroke="{a}" {sw}/><rect x="31" y="44" width="16" height="8" rx="{rt}" stroke="{a}" {sw}/>', a2),
        "ecosystem": icon(f'<path d="M32 32 L17 19 M32 32 L47 19 M32 32 L17 45 M32 32 L47 45 M17 19 L47 19 M17 45 L47 45" stroke="{mu}" {ln}/>'
                          f'<circle cx="32" cy="32" r="7" fill="{a}"/><circle cx="17" cy="19" r="4.5" fill="{v}"/><circle cx="47" cy="19" r="4.5" fill="{a2}"/>'
                          f'<circle cx="17" cy="45" r="4.5" fill="{a}"/><circle cx="47" cy="45" r="4.5" fill="{v}"/>', a),
        "agents": icon(f'<path d="M18 12 H38 L46 20 V52 H18 Z" stroke="{mu}" {sw}/><path d="M38 12 V20 H46" stroke="{mu}" {sw}/>'
                       f'<path d="M24 31 L30 36 L24 41" stroke="{a}" {sw}/><path d="M33 42 H41" stroke="{a}" {sw}/>', a2),
        "knowledge": icon(f'<path d="M14 50 H50" stroke="{mu}" {sw}/>'
                          f'<rect x="16" y="38" width="6" height="10" rx="{rb}" fill="{mu}"/><rect x="25" y="32" width="6" height="16" rx="{rb}" fill="{a2}"/>'
                          f'<rect x="34" y="24" width="6" height="24" rx="{rb}" fill="{a}"/><rect x="43" y="16" width="6" height="32" rx="{rb}" fill="none" stroke="{v}" {ln} stroke-dasharray="{DASH["icon_bar"]}"/>', a),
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
                out[f"glance-{c['slug']}{suf}.{lang}.svg"] = glance(m, c, lang, w)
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
