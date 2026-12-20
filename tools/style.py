#!/usr/bin/env python3
"""Visual system of the catalog figures: design tokens, text measurement and the guarded Canvas. Stdlib only.

Ported from ASRP_ASRP.press_Documents/tools/showcase/figures.py (itself ported from ASRP_Research_Hub
tools/build_hub_figures.py and tools/build_visuals.py): DejaVu advance widths, text_w, wrap, plural_ru, LayoutError and
Canvas (size floor, fit and in-canvas guards abort the build instead of clipping), the hero card and the legend chips.

Token layer. Every colour and font comes from tools/theme/asrp-dark.json (vendored byte for byte from
ASRP_Research_Hub; see tools/theme/README.md); the theme's own `radius` (12) and `grid` (8) are read from it too.
The hub's generators (build_visuals.py, build_hub_figures.py) have no token module: they write the same values as
literals. The block "DESIGN TOKENS" below names each of those values once, with the hub use it mirrors, and the figure
code (tools/build_visuals.py) uses only these names. Change a value here and nowhere else.

    SURFACE  canvas / canvas_end (gradient) / panel / raised / border       <- theme bg, bg2, panel, panel_hi, border
    TEXT     primary / muted / on_accent                                    <- theme text, muted, bg
    ACCENT   cyan / violet / gold / green / grey / red                      <- theme accent, accent2, implemented, ...
    ROLE, GROUP_HUE, GROUP_ACCENT                                           meaning -> accent (status, links, groups)
    TYPE (SIZE per canvas), LEADING, WEIGHT                                 type scale
    SPACE, PAD, CHIP, TAG                                                   spacing scale and component metrics
    RADIUS, STROKE, DASH, OPACITY                                           shape
"""
from __future__ import annotations

import json
import math
from html import escape
from pathlib import Path

THEME = json.loads((Path(__file__).resolve().parent / "theme" / "asrp-dark.json").read_text(encoding="utf-8"))
C, FONTS = THEME["colors"], THEME["fonts"]

# ================================================================== DESIGN TOKENS (change here only)
# ---- canvases. Phone twin: 340 units shown in a ~358 px phone column (scale 1.05), so the 14-unit floor renders at
# >= 14.7 px, the theme's type_scale.small and the research hub's phone hero (typographer, round 2: was 12 u on 380).
DESKTOP_W, PHONE_W = 1000, 340          # desktop figure and phone twin (shown below BREAKPOINT_PX by <picture>)
BREAKPOINT_PX = 600                     # hub mobile_pictures.MEDIA: the phone twin replaces the figure at <= 600 px
PHONE_MEDIA = f"(max-width: {BREAKPOINT_PX}px)"

# ---- colour: surfaces, text, accents (names -> theme colours; no hex literal anywhere else)
SURFACE = {
    "canvas": C["bg"],          # #0B1220 figure background, chip and tag fill, halo outline behind labels
    "canvas_end": C["bg2"],     # #0F1A2E end stop of the hero-card gradient (hub hero: bg -> bg2, top-left to bottom-right)
    "panel": C["panel"],        # #121E34 cards: group card, related-course lane, icon tile, group halo disc
    "raised": C["panel_hi"],    # #18284A raised block: matrix group block
    "border": C["border"],      # #2A3B5E card outline, rules, row guides, source tags
}
TEXT = {"primary": C["text"], "muted": C["muted"], "on_accent": C["bg"]}   # on_accent: number inside a violet disc
ACCENT = {
    "cyan": C["accent"],        # #38BDF8 on sale, shared concept, public item, kicker; group accent engineering / AI / maths
    "violet": C["accent2"],     # #818CF8 course-to-course links; ASRP memory (private); group accent consciousness / UAP
    "gold": C["implemented"],   # #FBBF24 "read with care": caveat frame (esoteric / health); group accent body and health
    "green": C["verified"],     # #34D399 icon detail only (hub "families" / "ecosystem" icons)
    "grey": C["planned"],       # #94A3B8 in development, not on sale
    "red": C["blocked"],        # #F87171 unused in the catalog; kept for 1:1 parity with the theme
}
_HUE_KEY = {"cyan": "accent", "violet": "accent2", "gold": "implemented", "green": "verified", "grey": "planned",
            "red": "blocked"}

# meaning -> theme colour key. Colour is never the only signal: every status also has a shape and a word.
# Colour semantics (colorist, round 3), the same in the hero, catalog map, course cards and knowledge map:
#   cyan   = a concept or item you can see: on-sale course (filled dot), shared concept (chip), public item (filled mark)
#   violet = a relation between courses: link line, numbered pair disc, related-course lane; and the private ASRP memory
#            concept (dashed square), which is never drawn as a link
#   gold   = read with care: the ◆ frame line of esoteric and health courses and the body & health group, all of whose
#            courses carry the health frame. Gold is not used for "in development" (the theme's gold key is
#            "implemented"; an unfinished course is the theme's grey "planned") nor for decoration.
#   grey   = not yet: in development (dashed ring), hub study not yet published (dashed ring)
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
    "memory": "accent2",          # ASRP memory concept (private): dashed violet square
    "public": "accent",           # public text, hub study or publication: filled cyan mark
    "unpublished": "planned",     # hub study not yet published: dashed grey ring
}
CAVEAT_MARK = "◆"
# per-group accent, shown with the group name in a badge, so colour is never the only signal
GROUP_HUE = {"engineering-stack": "cyan", "ai": "cyan", "mathematics-physics": "cyan",
             "consciousness-practice": "violet", "uap": "violet", "body-health": "gold"}
GROUP_HUE_DEFAULT = "violet"
GROUP_ACCENT = {g: _HUE_KEY[h] for g, h in GROUP_HUE.items()}   # group -> theme colour key (stable public name)

# Group glyphs (infographic designer, round 3). Three accents serve six groups, so the hue alone cannot tell
# engineering, AI and maths apart: every group also has a shape. One drawing per group on a 24-unit grid centred on
# (0, 0), line art at STROKE["line"], drawn in the group accent wherever the group appears: course-card band badge,
# "at a glance" strip, hero constellation labels, catalog-map group headings and the phone group cards.
#   engineering-stack  chip with pins          ai                   four-point spark
#   mathematics-physics axes and a curve       consciousness-practice eye
#   body-health        standing figure         uap                  disc with dome
GLYPH = {
    "engineering-stack": ('<rect x="-6" y="-6" width="12" height="12" rx="2"/><rect x="-2" y="-2" width="4" height="4" '
                          'rx="0.5" fill="{c}" stroke="none"/><path d="M-3 -6 V-10 M3 -6 V-10 M-3 6 V10 M3 6 V10 '
                          'M-6 -3 H-10 M-6 3 H-10 M6 -3 H10 M6 3 H10"/>'),
    "ai": ('<path d="M-1 -10 C0 -4 2 -2 8 -1 C2 0 0 2 -1 8 C-2 2 -4 0 -10 -1 C-4 -2 -2 -4 -1 -10 Z" fill="{c}" '
           'stroke="none"/><circle cx="7.5" cy="-7.5" r="2"/><circle cx="7.5" cy="7.5" r="1.4" fill="{c}" stroke="none"/>'),
    "mathematics-physics": '<path d="M-9 -10 V9 H10"/><path d="M-9 6 C-3 6 -1 -7 9 -7"/><circle cx="9" cy="-7" r="1.8" fill="{c}" stroke="none"/>',
    "consciousness-practice": '<path d="M-10.5 0 Q0 -9.5 10.5 0 Q0 9.5 -10.5 0 Z"/><circle cx="0" cy="0" r="3.4" fill="{c}" stroke="none"/>',
    "body-health": ('<circle cx="0" cy="-7.5" r="2.8" fill="{c}" stroke="none"/><path d="M-8 -2.5 H8 M0 -2.5 V3.5 '
                    'M0 3.5 L-5 10 M0 3.5 L5 10"/>'),
    "uap": '<ellipse cx="0" cy="2.5" rx="10.5" ry="3.6"/><path d="M-5.5 0.6 Q0 -9.5 5.5 0.6"/><path d="M-4 9 V8 M0 10 V9 M4 9 V8"/>',
}
GLYPH_DEFAULT = '<circle cx="0" cy="0" r="7"/>'


def glyph(group_id: str, cx: float, cy: float, size: float, colour: str | None = None) -> str:
    """The group's glyph centred at (cx, cy), `size` units across, in the group accent (or `colour`)."""
    c = colour or gcol(group_id)
    s = size / 24
    body = GLYPH.get(group_id, GLYPH_DEFAULT).replace("{c}", c)
    return (f'<g transform="translate({cx:.1f} {cy:.1f}) scale({s:.3f})" fill="none" stroke="{c}" '
            f'stroke-width="{STROKE["line"]}" stroke-linecap="round" stroke-linejoin="round">{body}</g>')

# ---- type. Theme type_scale: title 30, subtitle/section 16, body 15, small/id 14. Phone body/small = theme body/small;
# the desktop canvas is wider than any page column, so it is shown scaled down and uses one step smaller.
FLOOR = {DESKTOP_W: 13, PHONE_W: 14}    # smallest font size allowed on each canvas (LayoutError below it)
SIZE = {                                 # type scale per canvas (TYPE is the same object)
    DESKTOP_W: dict(kicker=13, title=26, hero=44, sub=15, body=14, label=13, small=13, chip=14,
                    section=14, brand=15),
    PHONE_W: dict(kicker=14, title=20, hero=32, sub=15, body=15, label=14, small=14, chip=14,
                  section=15, brand=14),
}
TYPE = SIZE
LEADING = {"tight": 4, "snug": 5, "normal": 6, "section": 20}   # line gap added to the size; section = fixed line
WEIGHT = {"regular": 400, "bold": 700, "bold_from": 600}         # bold_from: measure with the bold width table
TRACKING = {"kicker": 1.2}                                        # hub kicker letter-spacing (desktop hero 1.5 there)

# ---- spacing (theme grid 8, half step 4). Component gaps below are named where they sit off this scale.
GRID = THEME["grid"]
SPACE = {"2xs": GRID // 2, "xs": GRID, "sm": GRID + 4, "md": 2 * GRID, "lg": 3 * GRID}   # 4, 8, 12, 16, 24
PAD = {DESKTOP_W: 28, PHONE_W: 18}      # canvas inner margin (hub desktop figures: 28)
# legend / concept chip = hub build_visuals.legend_chips(): 30 high, rx 15, label 14 bold; gap 10 across, 8 down
CHIP = {"h": 30, "gap_x": 10, "gap_y": SPACE["xs"], "pad": 14, "pad_mark": 30, "extra": 28, "extra_mark": 44,
        "dot_x": 17, "dot_r": 5}
TAG = {"h": 22, "pad": 16}               # source kind tag (muted pill)

# ---- shape
RADIUS = {
    "canvas": 18,                # hero card (hub build_visuals / build_hub_figures: rx 18)
    "box": 14,                   # concept box, capped at half its height (hub panel rx 14)
    "icon": THEME["radius"],     # 64x64 icon tile (hub _icon: rx 12 = theme radius)
    "panel": 10,                 # group card, related-course lane (hub build_hub_figures: rx 10)
    "block": 6,                  # matrix group block, default rect (hub build_hub_figures: rx 6)
    "tile": 2,                   # small rectangles inside icons
    "bar": 1.5,                  # bar marks inside icons (hub rx 1.5)
}
STROKE = {
    "hairline": 1,      # card borders, halo discs, rules (hub 1)
    "outline": 1.4,     # chip and concept-box outline, own-concept ring, matrix diagonal (hub legend chip 1.4)
    "ring": 1.6,        # in-development dashed ring (hub private study 1.6)
    "mark": 1.8,        # dashed ring inside an icon (hub 1.8)
    "line": 2,          # lines inside icons (hub 2)
    "icon": 2.6,        # icon line art
    "frame": 3,         # icon tile frame (hub _icon 3)
    "emphasis": 3.4,    # exclamation bar of the disclaimer icon
    "halo": 4,          # background-coloured outline behind labels over lines
}
BAND = {"h": 6}                # course-card accent band along the top edge, in the group accent (clipped to the card)
BADGE = {"h": 34, "glyph": 18, "pad": 12, "gap": 8}   # group badge: tinted pill, glyph + group name
DASH = {"ring": "3 2.4", "lane": "4 3", "icon_ring": "2.5 2", "icon_bar": "3 2"}
# WCAG 1.4.11 (non-text >= 3:1), measured by compositing the accent at this opacity over the darkest and the lightest
# surface it sits on (bg .. panel_hi; colorist round 3): link .7 -> violet 3.67 over bg, 3.44 over a halo disc;
# card .7 -> violet 3.15 over panel_hi (was .55: 2.48); own .55 -> muted 3.14; chip .65 -> violet 3.22 over bg2;
# diagonal .6 -> muted 3.46 over panel_hi (was .5: 2.84). "empty" (no shared concept) stays faint on purpose: it marks
# an absence, and the row guide and the column number carry the position.
OPACITY = {
    "link": ".7", "halo": ".7", "own": ".55",
    "chip": ".65",          # chip outline (hub legend chip)
    "dot_halo": ".16",      # glow disc around the on-sale dot (hub public study)
    "card": ".7",           # group card / matrix block outline in the group accent
    "lane": ".7",           # related-course lane outline
    "guide": ".6",          # matrix row guide
    "diagonal": ".6",       # matrix self cell dash
    "empty": ".45",         # matrix empty cell dot
    "icon_line": ".8",      # link lines inside the map icon
    "tint": ".14",          # group badge / emblem tile fill in the group accent (badges sit on the canvas: text on it >= 5.1:1, violet lowest)
    # outer edge of every figure in muted text colour: 3.12:1 against the GitHub dark page #0d1117, where the theme
    # border (#2A3B5E) is 1.70:1 and the card would melt into the page; on a white page the dark card is 18.7:1 anyway
    "edge": ".5",
}


def gcol(group_id: str) -> str:
    return ACCENT[GROUP_HUE.get(group_id, GROUP_HUE_DEFAULT)]


def text_y(top: float, height: float, size: float) -> float:
    """Baseline that centres mixed-case text optically in a box (between the cap-height and x-height centres)."""
    return top + height / 2 + size * 0.45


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
        while text_w(cur, size, bold, mono) > maxw:  # very long mono token (a path): break after a separator
            k = len(cur)
            while k > 1 and text_w(cur[:k], size, bold, mono) > maxw:
                k -= 1
            for sep in "/._-":   # typographer, round 3: never split a file name mid-word ("engineerin|g.yaml")
                j = cur.rfind(sep, 0, k)
                if j >= 3:
                    k = j + 1
                    break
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

    def text(self, x, y, s, size, *, weight=WEIGHT["regular"], fill=None, anchor="start", mono=False,
             maxw=None, spacing=0.0, halo=False) -> float:
        if size < self.floor:
            raise LayoutError(f"font {size}px below floor {self.floor}px: {s!r}")
        w = text_w(s, size, weight >= WEIGHT["bold_from"], mono) + spacing * len(s)
        if maxw is not None and w > maxw + 0.01:
            raise LayoutError(f"TEXT DOES NOT FIT ({w:.0f} > {maxw:.0f}px): {s!r}")
        x0 = x if anchor == "start" else x - w / 2 if anchor == "middle" else x - w
        if x0 < 8 or x0 + w > self.w - 8:
            raise LayoutError(f"text leaves canvas ({x0:.0f}..{x0 + w:.0f} of {self.w}): {s!r}")
        fam = self.F["mono"] if mono else self.F["sans"]
        sp = f' letter-spacing="{spacing}"' if spacing else ""
        if halo:   # background-coloured outline so a label stays legible over lines (paint-order: stroke first)
            sp += (f' stroke="{SURFACE["canvas"]}" stroke-width="{STROKE["halo"]}" stroke-linejoin="round" '
                   'paint-order="stroke"')
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{escape(fam)}" font-size="{size}" '
                 f'font-weight="{weight}" fill="{fill or TEXT["primary"]}" text-anchor="{anchor}"{sp}>'
                 f'{escape(s)}</text>')
        return w

    def para(self, x, y, s, size, maxw, lh, **kw) -> float:
        """Wrapped paragraph; y is the first baseline; returns the baseline after the last line."""
        bold = kw.get("weight", WEIGHT["regular"]) >= WEIGHT["bold_from"]
        for ln in wrap(s, size, maxw, bold, kw.get("mono", False)):
            self.text(x, y, ln, size, maxw=maxw, **kw)
            y += lh
        return y

    def rect(self, x, y, w, h, fill, rx=RADIUS["block"], stroke=None, dash=None, sw=STROKE["hairline"], opacity=None):
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        da = f' stroke-dasharray="{dash}"' if dash else ""
        op = f' opacity="{opacity}"' if opacity is not None else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{st}{da}{op}/>')

    def svg(self, h: float, title: str, desc: str, lang: str, band: str | None = None, style: str = "") -> str:
        h = int(math.ceil(h))
        clip = (f'<clipPath id="cvc"><rect width="{self.w}" height="{h}" rx="{RADIUS["canvas"]}"/></clipPath>'
                if band else "")
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {h}" width="{self.w}" '
                f'height="{h}" role="img" aria-labelledby="t d" xml:lang="{lang}">{GEN_SVG}<title id="t">{escape(title)}</title>'
                f'<desc id="d">{escape(desc)}</desc><defs><linearGradient id="bgg" x1="0" y1="0" x2="1" '
                f'y2="1"><stop offset="0" stop-color="{SURFACE["canvas"]}"/><stop offset="1" stop-color="{SURFACE["canvas_end"]}"/>'
                f'</linearGradient>{clip}</defs>' + (f'<style>{style}</style>' if style else "") +
                f'<rect width="{self.w}" height="{h}" rx="{RADIUS["canvas"]}" fill="url(#bgg)"/>'
                + (f'<rect width="{self.w}" height="{BAND["h"]}" fill="{band}" clip-path="url(#cvc)"/>' if band else "") +
                f'<rect x="0.5" y="0.5" width="{self.w - 1}" height="{h - 1}" rx="{RADIUS["canvas"]}" fill="none" '
                f'stroke="{TEXT["muted"]}" stroke-opacity="{OPACITY["edge"]}"/>')
        return head + "".join(self.els) + "</svg>\n"


# ================================================================== shared marks
def status_dot(status: str, x: float, y: float, r: float = 6.0) -> str:
    """On sale: filled cyan dot with halo (the hub's public study). In development: dashed grey ring (hub's private)."""
    if status == "on-sale":
        c = col("on-sale")
        return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 4:.1f}" fill="{c}" opacity="{OPACITY["dot_halo"]}"/>'
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{c}"/>')
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r - 0.5:.1f}" fill="{SURFACE["canvas"]}" '
            f'stroke="{col("in-development")}" stroke-width="{STROKE["ring"]}" stroke-dasharray="{DASH["ring"]}"/>')


# Motion (motion designer, round 3): at most one effect, desktop hero only, as the hub's hero (its phone figures are
# still). CSS only (no JS, no SMIL), inside prefers-reduced-motion: no-preference. The animated ring's own attributes
# are opacity 0, so a renderer without CSS animation (rsvg, cairosvg, GitHub mobile) and a reader who asked for reduced
# motion see exactly the still figure; the motion only adds a slow breath around the in-development course.
MOTION = {"period": "4.8s", "peak": ".55", "scale": "1.8"}   # ring r 9 -> 16, inside the 18-unit group halo
MOTION_CSS = ("@media (prefers-reduced-motion:no-preference){.devpulse{transform-box:fill-box;transform-origin:center;"
              f"animation:devpulse {MOTION['period']} ease-out infinite}}@keyframes devpulse{{0%{{opacity:{MOTION['peak']};"
              f"transform:scale(1)}}70%,100%{{opacity:0;transform:scale({MOTION['scale']})}}}}}}")


def dev_pulse(x: float, y: float, r: float = 6.0) -> str:
    """Invisible (opacity 0) ring around an in-development dot; MOTION_CSS breathes it outward when motion is allowed."""
    return (f'<circle class="devpulse" cx="{x:.1f}" cy="{y:.1f}" r="{r + 2.5:.1f}" fill="none" '
            f'stroke="{col("in-development")}" stroke-width="{STROKE["ring"]}" opacity="0"/>')


def header(cv: Canvas, kicker: str, title: str, sub: str = "", note: str = "", kcol: str | None = None,
           kmaxw: float | None = None) -> float:
    """press/hub header(): kicker, title, an optional gold line and the muted subtitle. Returns next baseline."""
    pad, maxw, S = cv.pad, cv.w - 2 * cv.pad, cv.S
    B, L = WEIGHT["bold"], LEADING["normal"]
    cv.text(pad, 40, kicker, S["kicker"], weight=B, fill=kcol or col("kicker"), spacing=TRACKING["kicker"],
            maxw=kmaxw or maxw)
    y = cv.para(pad, 40 + S["title"] + 10, title, S["title"], maxw, S["title"] + L, weight=B)
    if note:
        y = cv.para(pad, y + 2, note, S["sub"], maxw, S["sub"] + L, weight=B, fill=col("caveat")) + SPACE["2xs"]
    if sub:
        y = cv.para(pad, y, sub, S["body"], maxw, S["body"] + L, fill=TEXT["muted"])
    return y + SPACE["2xs"]


def footer(cv: Canvas, y: float, src: str, gen: str = "tools/build_visuals.py") -> float:
    pad = cv.pad
    cv.add(f'<line x1="{pad}" y1="{y:.1f}" x2="{cv.w - pad}" y2="{y:.1f}" stroke="{SURFACE["border"]}"/>')
    return cv.para(pad, y + 22, f"{src} · {gen}", cv.S["small"], cv.w - 2 * pad, cv.S["small"] + LEADING["snug"],
                   mono=True, fill=TEXT["muted"]) + SPACE["2xs"]


def _pill(x: float, y: float, w: float, h: float, colour: str) -> str:
    """Chip outline (hub legend_chips): canvas fill, accent stroke at OPACITY['chip'], fully rounded ends."""
    return (f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{CHIP["h"] // 2}" '
            f'fill="{SURFACE["canvas"]}" stroke="{colour}" stroke-opacity="{OPACITY["chip"]}" '
            f'stroke-width="{STROKE["outline"]}"/>')


def chip(cv: Canvas, x: float, y: float, label: str, colour: str, mark: str | None = None) -> float:
    """build_visuals.legend_chips(): a CHIP['h'] pill, stroke at OPACITY['chip'], mark inside. Returns its width."""
    size, h = cv.S["chip"], CHIP["h"]
    wc = text_w(label, size, True) + (CHIP["extra_mark"] if mark else CHIP["extra"])
    cv.add(_pill(x, y, wc, h, colour))
    if mark:
        cv.add(mark if mark.startswith("<") else status_dot(mark, x + CHIP["dot_x"], y + h / 2, CHIP["dot_r"]))
    cv.text(x + (CHIP["pad_mark"] if mark else CHIP["pad"]), text_y(y, h, size), label, size, weight=WEIGHT["bold"],
            fill=colour, maxw=wc - 20)
    return wc


def badge_w(cv: Canvas, label: str) -> float:
    return BADGE["pad"] + BADGE["glyph"] + BADGE["gap"] + text_w(label, cv.S["chip"], True) + BADGE["pad"] + 4


def group_badge(cv: Canvas, x: float, y: float, group_id: str, label: str) -> float:
    """Group badge: a pill tinted in the group accent with the group glyph and name (colour + shape + word)."""
    size, h, c = cv.S["chip"], BADGE["h"], gcol(group_id)
    w = badge_w(cv, label)
    cv.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{c}" '
           f'fill-opacity="{OPACITY["tint"]}" stroke="{c}" stroke-opacity="{OPACITY["chip"]}" '
           f'stroke-width="{STROKE["outline"]}"/>')
    cv.add(glyph(group_id, x + BADGE["pad"] + BADGE["glyph"] / 2, y + h / 2, BADGE["glyph"]))
    cv.text(x + BADGE["pad"] + BADGE["glyph"] + BADGE["gap"], text_y(y, h, size), label, size, weight=WEIGHT["bold"],
            fill=c)
    return w


def chips(cv: Canvas, x0: float, y: float, items: list[tuple], maxx: float | None = None) -> float:
    """Flow (label, colour, mark) chips onto lines; returns the y below the last line.

    A label wider than the whole line is never cut: it becomes a full-width pill of wrapped lines (phone canvas)."""
    maxx = maxx or cv.w - cv.pad
    size, ch, gy, lh = cv.S["chip"], CHIP["h"], CHIP["gap_y"], cv.S["chip"] + LEADING["snug"]
    x, row_h = x0, ch
    for label, colour, mark in items:
        extra = CHIP["extra_mark"] if mark else CHIP["extra"]
        wc = text_w(label, size, True) + extra
        if wc > maxx - x0 and not mark:
            if x > x0:
                x, y = x0, y + row_h + gy
            lines = wrap(label, size, maxx - x0 - extra, True)
            h = ch + (len(lines) - 1) * lh
            wl = max(text_w(ln, size, True) for ln in lines) + extra
            cv.add(_pill(x, y, wl, h, colour))
            for k, ln in enumerate(lines):
                cv.text(x + CHIP["pad"], text_y(y, ch, size) + k * lh, ln, size, weight=WEIGHT["bold"], fill=colour,
                        maxw=wl - 20)
            y, row_h = y + h + gy, ch
            continue
        if x > x0 and x + wc > maxx:
            x, y, row_h = x0, y + row_h + gy, ch
        x += chip(cv, x, y, label, colour, mark) + CHIP["gap_x"]
    return y + (row_h if x > x0 else -gy)


GEN_SVG = "<!-- generated by tools/build_visuals.py from metadata.yaml and data/courses/; do not edit by hand -->"


def icon(body: str, stroke: str) -> str:
    """build_visuals._icon(): 64x64 navigation icon, no text inside (shown with alt=""). Decorative: aria-hidden, no
    role="img" (the two contradict each other; audit 2026-12-20 F13)."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64" aria-hidden="true" focusable="false">{GEN_SVG}'
            f'<rect x="2" y="2" width="60" height="60" rx="{RADIUS["icon"]}" fill="{SURFACE["panel"]}" stroke="{stroke}" '
            f'stroke-width="{STROKE["frame"]}"/>'
            f'{body}</svg>\n')
