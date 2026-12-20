#!/usr/bin/env python3
"""Visual system of the catalog figures: theme tokens, text measurement and the guarded Canvas. Stdlib only.

Ported from ASRP_ASRP.press_Documents/tools/showcase/figures.py (itself ported from ASRP_Research_Hub
tools/build_hub_figures.py and tools/build_visuals.py): DejaVu advance widths, text_w, wrap, plural_ru, LayoutError and
Canvas (size floor, fit and in-canvas guards abort the build instead of clipping), the hero card (rx 18, bg gradient)
and the 30-unit legend chips.

Every colour and font comes from tools/theme/asrp-dark.json (vendored byte for byte from ASRP_Research_Hub; see
tools/theme/README.md). Design parameters that a reviewer may want to change (canvas widths, size floor, type sizes,
which theme token encodes which meaning) are collected in the block "DESIGN TOKENS" below and nowhere else.
"""
from __future__ import annotations

import json
import math
from html import escape
from pathlib import Path

THEME = json.loads((Path(__file__).resolve().parent / "theme" / "asrp-dark.json").read_text(encoding="utf-8"))
C, FONTS = THEME["colors"], THEME["fonts"]

# ================================================================== DESIGN TOKENS (change here only)
# Phone twin: 340 units shown in a ~358 px phone column (scale 1.05), so the 14-unit floor renders at >= 14.7 px,
# the theme's type_scale.small and the research hub's phone hero (typographer, round 2: was 12 u on 380 = 11.3 px).
DESKTOP_W, PHONE_W = 1000, 340          # desktop figure and phone twin (<= 600 px; shown below 600 px by <picture>)
FLOOR = {DESKTOP_W: 13, PHONE_W: 14}    # smallest font size allowed on each canvas (LayoutError below it)
PAD = {DESKTOP_W: 28, PHONE_W: 18}
SIZE = {                                 # type scale per canvas
    DESKTOP_W: dict(kicker=13, title=26, hero=44, sub=15, body=14, label=13, small=13, chip=14),
    PHONE_W: dict(kicker=14, title=20, hero=32, sub=15, body=15, label=14, small=14, chip=14),
}
# meaning -> theme colour token. Colour is never the only signal: every status also has a shape and a word.
ROLE = {
    "on-sale": "accent",          # filled cyan dot: on sale on the school website
    "in-development": "planned",  # dashed grey ring: in development, not on sale
    "kicker": "accent",
    "shared": "accent",           # concept shared with another course
    "own": "muted",               # concept of this course only
    "link": "accent2",            # course-to-course link via shared concepts
    "group": "accent2",
    # gold = the family header's caveat line (hub/press header(note=...)): the frame marker of esoteric and
    # health courses ("practice and tradition", "not medical advice"); always with the ◆ shape and the words
    "caveat": "implemented",
}
CAVEAT_MARK = "◆"
# per-group accent (theme tokens only), shown with the group name in a badge, so colour is never the only signal:
# engineering, AI, mathematics = cyan; consciousness practice and UAP studies = violet; body and health = gold
GROUP_ACCENT = {"engineering-stack": "accent", "ai": "accent", "mathematics-physics": "accent",
                "consciousness-practice": "accent2", "uap": "accent2", "body-health": "implemented"}


def gcol(group_id: str) -> str:
    return C[GROUP_ACCENT.get(group_id, "accent2")]


def text_y(top: float, height: float, size: float) -> float:
    """Baseline that centres mixed-case text optically in a box (between the cap-height and x-height centres)."""
    return top + height / 2 + size * 0.45


# course-to-course lines (>= .62 keeps accent2 over bg at >= 3:1, WCAG 1.4.11 non-text contrast); group halo discs;
# stroke of "own" concept boxes (secondary to the cyan shared concepts, still >= 3:1 over bg)
OPACITY = {"link": ".62", "halo": ".7", "own": ".55"}


def col(role: str) -> str:
    return C[ROLE.get(role, role)]


# ================================================================== engine (ported verbatim from the press figures)
# DejaVu Sans advance widths (1/1000 em), regular and bold — the widest common fallback font,
# so a label that fits here also fits in Arial/Helvetica/Liberation. Measured once from DejaVuSans*.ttf.
_CH = ' !"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдежзийклмнопрстуфхцчшщъыьэюяёЁ·—–→←↔…×✓○●◆▲■□◇△“”«»№'
_WR = [318, 401, 460, 838, 636, 950, 780, 275, 390, 390, 500, 838, 318, 361, 318, 337, 636, 636, 636, 636, 636, 636, 636, 636, 636, 636, 337, 337, 838, 838, 838, 531, 1000, 684, 686, 698, 770, 632, 575, 775, 752, 295, 295, 656, 557, 863, 748, 787, 603, 787, 695, 635, 611, 732, 684, 989, 685, 611, 685, 390, 337, 390, 838, 500, 500, 613, 635, 550, 635, 615, 352, 635, 634, 278, 278, 579, 278, 974, 634, 612, 635, 635, 411, 521, 392, 634, 592, 818, 592, 592, 525, 636, 337, 636, 838, 684, 686, 686, 610, 781, 632, 1077, 641, 748, 748, 710, 752, 863, 752, 787, 752, 603, 698, 611, 609, 861, 685, 776, 686, 1069, 1094, 833, 882, 686, 698, 1080, 695, 613, 617, 589, 525, 691, 615, 901, 532, 650, 650, 604, 639, 754, 654, 612, 654, 635, 550, 583, 592, 855, 592, 681, 591, 915, 942, 707, 790, 589, 549, 842, 602, 615, 632, 318, 1000, 500, 838, 838, 838, 1000, 838, 838, 873, 873, 769, 769, 945, 945, 769, 769, 518, 518, 612, 612, 1040]
_WB = [348, 456, 521, 838, 696, 1002, 872, 306, 457, 457, 523, 838, 380, 415, 380, 365, 696, 696, 696, 696, 696, 696, 696, 696, 696, 696, 400, 400, 838, 838, 838, 580, 1000, 774, 762, 734, 830, 683, 683, 821, 837, 372, 372, 775, 637, 995, 837, 850, 733, 850, 770, 720, 682, 812, 774, 1103, 771, 724, 725, 457, 365, 457, 838, 500, 500, 675, 716, 593, 716, 678, 435, 716, 712, 343, 343, 665, 343, 1042, 712, 687, 716, 716, 493, 595, 478, 712, 652, 924, 645, 652, 582, 712, 365, 712, 838, 774, 762, 762, 637, 891, 683, 1224, 710, 837, 837, 817, 831, 995, 837, 850, 837, 733, 734, 682, 771, 992, 771, 928, 808, 1235, 1326, 939, 1036, 762, 734, 1174, 770, 675, 698, 633, 522, 808, 678, 995, 581, 701, 701, 679, 732, 817, 691, 687, 691, 716, 593, 580, 652, 992, 645, 741, 687, 1062, 1105, 751, 904, 632, 593, 972, 642, 678, 683, 380, 1000, 500, 838, 838, 838, 1000, 838, 838, 873, 873, 769, 769, 945, 945, 769, 769, 657, 657, 646, 646, 1203]

_W_REG = dict(zip(_CH, _WR))
_W_BOLD = dict(zip(_CH, _WB))
_W_REG['\u00a0'], _W_BOLD['\u00a0'] = _W_REG[' '], _W_BOLD[' ']



class LayoutError(SystemExit):
    pass


def text_w(s: str, size: float, bold: bool = False, mono: bool = False) -> float:
    if mono:
        return len(s) * 0.602 * size * 1.02
    tab = _W_BOLD if bold else _W_REG
    return sum(tab.get(ch, 1000) for ch in s) * size / 1000 * 1.03  # 3 % safety margin


def wrap(s: str, size: float, maxw: float, bold: bool = False, mono: bool = False) -> list[str]:
    words, lines, cur = [], [], ""
    for w in s.split(" "):  # a word too long for the line may break only after its own hyphen
        if "-" in w[1:-1] and text_w(w, size, bold, mono) > maxw and not mono:
            parts = w.split("-")
            words += [p + "-" for p in parts[:-1]] + [parts[-1]]
            words.append(None)  # marker: glue the hyphen pieces without a space
        else:
            words.append(w)
    words = _glue(words)
    for w in words:
        cand = (cur + w if cur.endswith("-") else f"{cur} {w}") if cur else w
        if text_w(cand, size, bold, mono) <= maxw:
            cur = cand
            continue
        if cur:
            lines.append(cur)
        cur = w
        while not mono and text_w(cur, size, bold) > maxw:   # catalog change: hyphenate a word wider than the line
            k = len(cur) - 1
            while k > 2 and text_w(cur[:k] + "-", size, bold) > maxw:
                k -= 1
            lines.append(cur[:k] + "-")
            cur = cur[k:]
        while text_w(cur, size, bold, mono) > maxw:  # very long mono token (repo name): break by char
            k = len(cur)
            while k > 1 and text_w(cur[:k], size, bold, mono) > maxw:
                k -= 1
            lines.append(cur[:k])
            cur = cur[k:]
    if cur:
        lines.append(cur)
    return lines


def _glue(words):
    """Hyphen pieces carry a trailing '-' and are joined without a space when they share a line."""
    return [w for w in words if w is not None]


def plural_ru(n: int, one: str, few: str, many: str) -> str:
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many



def fit(s: str, size: float, maxw: float, bold: bool = False) -> str:
    """Shorten a label with an ellipsis to fit maxw (used only where the full text is in the figure's <desc>)."""
    if text_w(s, size, bold) <= maxw:
        return s
    while s and text_w(s + "…", size, bold) > maxw:
        s = s[:-1]
    return s.rstrip() + "…"


class Canvas:
    """press figures.Canvas: every text is measured; too small, too wide or off-canvas text aborts the build."""

    def __init__(self, w: int):
        self.w, self.els, self.floor, self.pad = w, [], FLOOR[w], PAD[w]
        self.S = SIZE[w]
        self.C, self.F = C, FONTS

    @property
    def phone(self) -> bool:
        return self.w == PHONE_W

    def add(self, s: str) -> None:
        self.els.append(s)

    def text(self, x, y, s, size, *, weight=400, fill=None, anchor="start", mono=False,
             maxw=None, spacing=0.0, halo=False) -> float:
        if size < self.floor:
            raise LayoutError(f"font {size}px below floor {self.floor}px: {s!r}")
        w = text_w(s, size, weight >= 600, mono) + spacing * len(s)
        if maxw is not None and w > maxw + 0.01:
            raise LayoutError(f"TEXT DOES NOT FIT ({w:.0f} > {maxw:.0f}px): {s!r}")
        x0 = x if anchor == "start" else x - w / 2 if anchor == "middle" else x - w
        if x0 < 8 or x0 + w > self.w - 8:
            raise LayoutError(f"text leaves canvas ({x0:.0f}..{x0 + w:.0f} of {self.w}): {s!r}")
        fam = self.F["mono"] if mono else self.F["sans"]
        sp = f' letter-spacing="{spacing}"' if spacing else ""
        if halo:   # background-coloured outline so a label stays legible over lines (paint-order: stroke first)
            sp += f' stroke="{C["bg"]}" stroke-width="4" stroke-linejoin="round" paint-order="stroke"'
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{escape(fam)}" font-size="{size}" '
                 f'font-weight="{weight}" fill="{fill or self.C["text"]}" text-anchor="{anchor}"{sp}>'
                 f'{escape(s)}</text>')
        return w

    def para(self, x, y, s, size, maxw, lh, **kw) -> float:
        """Wrapped paragraph; y is the first baseline; returns the baseline after the last line."""
        for ln in wrap(s, size, maxw, kw.get("weight", 400) >= 600, kw.get("mono", False)):
            self.text(x, y, ln, size, maxw=maxw, **kw)
            y += lh
        return y

    def rect(self, x, y, w, h, fill, rx=6, stroke=None, dash=None, sw=1.0, opacity=None):
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        da = f' stroke-dasharray="{dash}"' if dash else ""
        op = f' opacity="{opacity}"' if opacity is not None else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{st}{da}{op}/>')

    def svg(self, h: float, title: str, desc: str, lang: str) -> str:
        h = int(math.ceil(h))
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {h}" width="{self.w}" '
                f'height="{h}" role="img" aria-labelledby="t d" xml:lang="{lang}">{GEN_SVG}<title id="t">{escape(title)}</title>'
                f'<desc id="d">{escape(desc)}</desc><defs><linearGradient id="bgg" x1="0" y1="0" x2="1" '
                f'y2="1"><stop offset="0" stop-color="{C["bg"]}"/><stop offset="1" stop-color="{C["bg2"]}"/>'
                f'</linearGradient></defs>'
                f'<rect width="{self.w}" height="{h}" rx="18" fill="url(#bgg)"/>'
                f'<rect x="0.5" y="0.5" width="{self.w - 1}" height="{h - 1}" rx="18" fill="none" '
                f'stroke="{C["border"]}"/>')
        return head + "".join(self.els) + "</svg>\n"


# ================================================================== shared marks
def status_dot(status: str, x: float, y: float, r: float = 6.0) -> str:
    """On sale: filled cyan dot with halo (the hub's public study). In development: dashed grey ring (hub's private)."""
    if status == "on-sale":
        c = col("on-sale")
        return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 4:.1f}" fill="{c}" opacity=".16"/>'
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{c}"/>')
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r - 0.5:.1f}" fill="{C["bg"]}" stroke="{col("in-development")}" '
            f'stroke-width="1.6" stroke-dasharray="3 2.4"/>')


def header(cv: Canvas, kicker: str, title: str, sub: str = "", note: str = "", kcol: str | None = None,
           kmaxw: float | None = None) -> float:
    """press/hub header(): kicker, title, an optional gold line and the muted subtitle. Returns next baseline."""
    pad, maxw, S = cv.pad, cv.w - 2 * cv.pad, cv.S
    cv.text(pad, 40, kicker, S["kicker"], weight=700, fill=kcol or col("kicker"), spacing=1.2, maxw=kmaxw or maxw)
    y = cv.para(pad, 40 + S["title"] + 10, title, S["title"], maxw, S["title"] + 6, weight=700)
    if note:
        y = cv.para(pad, y + 2, note, S["sub"], maxw, S["sub"] + 6, weight=700, fill=col("caveat")) + 4
    if sub:
        y = cv.para(pad, y, sub, S["body"], maxw, S["body"] + 6, fill=C["muted"])
    return y + 4


def footer(cv: Canvas, y: float, src: str, gen: str = "tools/build_visuals.py") -> float:
    pad = cv.pad
    cv.add(f'<line x1="{pad}" y1="{y:.1f}" x2="{cv.w - pad}" y2="{y:.1f}" stroke="{C["border"]}"/>')
    return cv.para(pad, y + 22, f"{src} · {gen}", cv.S["small"], cv.w - 2 * pad, cv.S["small"] + 5, mono=True,
                   fill=C["muted"]) + 4


def chip(cv: Canvas, x: float, y: float, label: str, colour: str, mark: str | None = None) -> float:
    """build_visuals.legend_chips(): a 30-unit pill, rx 15, stroke at .65 opacity, mark inside. Returns its width."""
    size = cv.S["chip"]
    wc = text_w(label, size, True) + (44 if mark else 28)
    cv.add(f'<rect x="{x:.0f}" y="{y:.0f}" width="{wc:.0f}" height="30" rx="15" fill="{C["bg"]}" '
           f'stroke="{colour}" stroke-opacity=".65" stroke-width="1.4"/>')
    if mark:
        cv.add(mark if mark.startswith("<") else status_dot(mark, x + 17, y + 15, 5))
    cv.text(x + (30 if mark else 14), text_y(y, 30, size), label, size, weight=700, fill=colour, maxw=wc - 20)
    return wc


def chips(cv: Canvas, x0: float, y: float, items: list[tuple], maxx: float | None = None) -> float:
    """Flow (label, colour, mark) chips onto lines; returns the y below the last line.

    A label wider than the whole line is never cut: it becomes a full-width pill of wrapped lines (phone canvas)."""
    maxx = maxx or cv.w - cv.pad
    size = cv.S["chip"]
    x, row_h = x0, 30
    for label, colour, mark in items:
        extra = 44 if mark else 28
        wc = text_w(label, size, True) + extra
        if wc > maxx - x0 and not mark:
            if x > x0:
                x, y = x0, y + row_h + 8
            lines = wrap(label, size, maxx - x0 - extra, True)
            h = 30 + (len(lines) - 1) * (size + 5)
            wl = max(text_w(ln, size, True) for ln in lines) + extra
            cv.add(f'<rect x="{x:.0f}" y="{y:.0f}" width="{wl:.0f}" height="{h:.0f}" rx="15" fill="{C["bg"]}" '
                   f'stroke="{colour}" stroke-opacity=".65" stroke-width="1.4"/>')
            for k, ln in enumerate(lines):
                cv.text(x + 14, text_y(y, 30, size) + k * (size + 5), ln, size, weight=700, fill=colour, maxw=wl - 20)
            y, row_h = y + h + 8, 30
            continue
        if x > x0 and x + wc > maxx:
            x, y, row_h = x0, y + row_h + 8, 30
        x += chip(cv, x, y, label, colour, mark) + 10
    return y + (row_h if x > x0 else -8)


GEN_SVG = "<!-- generated by tools/build_visuals.py from metadata.yaml and data/courses/; do not edit by hand -->"


def icon(body: str, stroke: str) -> str:
    """build_visuals._icon(): 64x64 navigation icon, no text inside (shown with alt="")."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64" role="img" aria-hidden="true">{GEN_SVG}'
            f'<rect x="2" y="2" width="60" height="60" rx="12" fill="{C["panel"]}" stroke="{stroke}" stroke-width="3"/>'
            f'{body}</svg>\n')
