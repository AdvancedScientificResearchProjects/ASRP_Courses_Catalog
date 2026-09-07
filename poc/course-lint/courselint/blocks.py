"""Служебные блоки: канонические маркеры §E.2 и три легаси-конвенции §0.3.

Разбор идёт по блочным токенам CommonMark+GFM (`markdown-it-py`), а не по
строкам: иначе «навигация» находилась бы внутри code-fence и mermaid-блоков,
а вырезание могло бы «откусить» половину абзаца (§E.1 п.5).

Канон (§E.2):

    <!-- arcanum:<block>:start [key=value ...] -->
    ...
    <!-- arcanum:<block>:end -->
    <!-- arcanum:<directive> [key=value ...] -->

Легаси-конвенции, которые обязан переваривать линтер:

    embedded       <!--NAV-TOP-->…<!--/NAV-TOP-->, <!--NAV-BOT-->…<!--/NAV-BOT-->,
                   строка «**На странице / On this page:** …» (второе оглавление)
    uap            «## Navigation / Навигация» + строка ссылок (лекции);
                   строка ссылок сразу под H1 без заголовка (лабы)
    extrasensory   шапка «**Модуль:** … **Источник материала:** …»;
                   «## Навигация» + markdown-таблица; курсивный футер-провенанс
"""

from __future__ import annotations

import dataclasses
import re

from markdown_it import MarkdownIt

KNOWN_BLOCKS = ("nav", "toc", "footer", "badges", "meta", "repo-only", "platform-only")
KNOWN_DIRECTIVES = ("include", "todo", "badges")

MARKER_RE = re.compile(
    r"<!--\s*arcanum:([a-z][a-z0-9-]*)(?::(start|end))?((?:\s+[a-z_]+=[^\s>]+)*)\s*-->"
)

LEGACY_NAV_TOP = re.compile(r"<!--\s*/?NAV-TOP\s*-->")
LEGACY_NAV_BOT = re.compile(r"<!--\s*/?NAV-BOT\s*-->")
LEGACY_OPEN = {"NAV-TOP": "nav", "NAV-BOT": "footer"}

NAV_HEADING_RE = re.compile(r"^\s*(navigation|навигация)\b", re.IGNORECASE)
TOC_HEADING_RE = re.compile(
    r"^\s*(on this page|на (этой )?странице|contents|содержание|оглавление)\b", re.IGNORECASE
)
TOC_INLINE_RE = re.compile(
    r"^\*\*\s*(на странице|on this page)[^*]*\*\*", re.IGNORECASE
)
META_HEAD_RE = re.compile(
    r"^\*\*\s*(module|модуль|source material|источник материала|context pack|контекст-пак|unit|юнит)\b",
    re.IGNORECASE,
)
PROVENANCE_RE = re.compile(
    r"(первоисточник|источник|провенанс|транскрипт|transcripts?|provenance|source"
    r"|knowledge/|\bмин\.|\bmin\b)",
    re.IGNORECASE,
)
LINK_RE = re.compile(r"\[[^\]]*\]\([^)]*\)")
IMG_LINK_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)")


def _md() -> MarkdownIt:
    return MarkdownIt("commonmark").enable("table").enable("strikethrough")


@dataclasses.dataclass
class Blk:
    """Блок верхнего уровня документа с картой строк (0-based, [start, end))."""

    type: str  # heading | paragraph | table | fence | html | list | quote | hr | other
    start: int
    end: int
    level: int = 0  # для heading
    text: str = ""


@dataclasses.dataclass
class Marker:
    name: str
    kind: str  # start | end | single
    attrs: dict
    line: int  # 0-based
    raw: str


@dataclasses.dataclass
class CanonBlock:
    name: str
    start_line: int  # строка маркера start
    end_line: int  # строка маркера end
    attrs: dict


@dataclasses.dataclass
class LegacyBlock:
    """Распознанный эвристикой служебный блок без канонических маркеров."""

    name: str  # nav | toc | footer | meta
    convention: str  # человекочитаемое имя легаси-конвенции
    start: int  # 0-based строка начала (включительно)
    end: int  # 0-based строка конца (включительно)


# --------------------------------------------------------------------------
# разбор


def top_level_blocks(text: str) -> list[Blk]:
    lines = text.split("\n")
    tokens = _md().parse(text)
    blocks: list[Blk] = []
    depth = 0
    open_stack: list[tuple[str, int, int, int]] = []
    for tok in tokens:
        if tok.type.endswith("_open"):
            kind = tok.type[:-5]
            if depth == 0:
                start = tok.map[0] if tok.map else 0
                # ВАЖНО: полный диапазон блока лежит на *_open; у *_close map=None.
                open_end = tok.map[1] if tok.map else start + 1
                lvl = int(tok.tag[1]) if kind == "heading" and tok.tag[1:].isdigit() else 0
                open_stack.append((kind, start, lvl, open_end))
            depth += 1
            continue
        if tok.type.endswith("_close"):
            depth -= 1
            if depth == 0 and open_stack:
                kind, start, lvl, open_end = open_stack.pop()
                end = max(open_end, tok.map[1] if tok.map else 0, start + 1)
                blocks.append(
                    Blk(
                        type=kind,
                        start=start,
                        end=end,
                        level=lvl,
                        text="\n".join(lines[start:end]),
                    )
                )
            continue
        if depth == 0 and tok.map:
            kind = {"fence": "fence", "html_block": "html", "hr": "hr", "code_block": "fence"}.get(
                tok.type, "other"
            )
            blocks.append(
                Blk(
                    type=kind,
                    start=tok.map[0],
                    end=tok.map[1],
                    text="\n".join(lines[tok.map[0] : tok.map[1]]),
                )
            )
    blocks.sort(key=lambda b: b.start)
    return blocks


def _in_fence(blocks: list[Blk], line: int) -> bool:
    return any(b.type == "fence" and b.start <= line < b.end for b in blocks)


def parse_markers(text: str) -> list[Marker]:
    """Все канонические маркеры вне code-fence."""
    blocks = top_level_blocks(text)
    out: list[Marker] = []
    for m in MARKER_RE.finditer(text):
        line = text.count("\n", 0, m.start())
        if _in_fence(blocks, line):
            continue
        name, kind, attr_raw = m.group(1), m.group(2), m.group(3) or ""
        attrs = {}
        for part in attr_raw.split():
            k, _, v = part.partition("=")
            attrs[k] = v
        out.append(
            Marker(name=name, kind=kind or "single", attrs=attrs, line=line, raw=m.group(0))
        )
    return out


def canonical_blocks(text: str) -> tuple[list[CanonBlock], list[str]]:
    """Парные канонические блоки + список проблем парности (CRS902)."""
    problems: list[str] = []
    stack: list[Marker] = []
    out: list[CanonBlock] = []
    for mk in parse_markers(text):
        if mk.kind == "single":
            if mk.name not in KNOWN_DIRECTIVES:
                problems.append(
                    f"строка {mk.line + 1}: неизвестная директива arcanum:{mk.name}"
                )
            continue
        if mk.name not in KNOWN_BLOCKS:
            problems.append(f"строка {mk.line + 1}: неизвестное имя блока arcanum:{mk.name}")
            continue
        if mk.kind == "start":
            if any(s.name == mk.name for s in stack):
                problems.append(
                    f"строка {mk.line + 1}: вложенный одноимённый блок arcanum:{mk.name}"
                )
            stack.append(mk)
        else:
            if not stack:
                problems.append(
                    f"строка {mk.line + 1}: arcanum:{mk.name}:end без парного start"
                )
                continue
            open_mk = stack.pop()
            if open_mk.name != mk.name:
                problems.append(
                    f"строка {mk.line + 1}: arcanum:{mk.name}:end закрывает "
                    f"arcanum:{open_mk.name} (строка {open_mk.line + 1})"
                )
                # открытый блок не считаем закрытым — иначе потеряем
                # сообщение о том, что он так и не закрыт
                stack.append(open_mk)
                continue
            out.append(
                CanonBlock(
                    name=mk.name,
                    start_line=open_mk.line,
                    end_line=mk.line,
                    attrs=open_mk.attrs,
                )
            )
    for mk in stack:
        problems.append(f"строка {mk.line + 1}: arcanum:{mk.name}:start не закрыт")
    out.sort(key=lambda b: b.start_line)
    return out, problems


def _covered_by_canonical(canon: list[CanonBlock], start: int, end: int) -> bool:
    return any(c.start_line <= start and end <= c.end_line for c in canon)


def _is_link_line(s: str) -> bool:
    """Абзац-«строка ссылок»: почти целиком из ссылок и разделителей."""
    s = s.strip()
    if not s or "\n" in s.strip():
        pass
    links = LINK_RE.findall(s)
    if not links:
        return False
    rest = LINK_RE.sub("", s)
    rest = re.sub(r"[\s·•·|>›»—–\-*_📚🏠⟵⟶◀▶✳]+", "", rest)
    rest = re.sub(r"(?i)\b(course|курс|module|модуль|lesson|урок|prev|next|далее|назад|start|начало)\b", "", rest)
    return len(links) >= 2 and len(rest) <= 12


def detect_legacy_blocks(text: str) -> list[LegacyBlock]:
    """Служебные блоки, размеченные легаси-способом (источник CRS901)."""
    blocks = top_level_blocks(text)
    canon, _ = canonical_blocks(text)
    lines = text.split("\n")
    found: list[LegacyBlock] = []

    # --- embedded: <!--NAV-TOP-->…<!--/NAV-TOP--> и <!--NAV-BOT-->…<!--/NAV-BOT-->
    for tag, name in LEGACY_OPEN.items():
        open_re = re.compile(rf"<!--\s*{tag}\s*-->")
        close_re = re.compile(rf"<!--\s*/{tag}\s*-->")
        starts = [i for i, l in enumerate(lines) if open_re.search(l) and not _in_fence(blocks, i)]
        ends = [i for i, l in enumerate(lines) if close_re.search(l) and not _in_fence(blocks, i)]
        for s in starts:
            e = next((x for x in ends if x > s), None)
            if e is None:
                continue
            if not _covered_by_canonical(canon, s, e):
                found.append(
                    LegacyBlock(name=name, convention=f"embedded <!--{tag}-->", start=s, end=e)
                )

    heads = [b for b in blocks if b.type == "heading"]

    def next_block_after(line: int) -> Blk | None:
        cands = [b for b in blocks if b.start >= line]
        return min(cands, key=lambda b: b.start) if cands else None

    def section_end(h: Blk) -> int:
        """Последняя строка секции заголовка h (до следующего заголовка того же/высшего уровня)."""
        nxt = [x for x in heads if x.start > h.start and x.level <= h.level]
        if nxt:
            return min(x.start for x in nxt) - 1
        return len(lines) - 1

    for h in heads:
        htext = _heading_text(h.text)
        if NAV_HEADING_RE.match(htext):
            end = section_end(h)
            # секция навигации: заголовок + строка ссылок или таблица
            body = [b for b in blocks if h.end <= b.start <= end]
            conv = "## Navigation + таблица" if any(
                b.type == "table" for b in body
            ) else "## Navigation + строка ссылок"
            while end > h.end - 1 and not lines[end].strip():
                end -= 1
            if not _covered_by_canonical(canon, h.start, end):
                found.append(
                    LegacyBlock(name="nav", convention=conv, start=h.start, end=end)
                )
        elif TOC_HEADING_RE.match(htext):
            end = section_end(h)
            while end > h.end - 1 and not lines[end].strip():
                end -= 1
            if not _covered_by_canonical(canon, h.start, end):
                found.append(
                    LegacyBlock(
                        name="toc", convention="заголовок оглавления + список", start=h.start, end=end
                    )
                )

    for b in blocks:
        if b.type != "paragraph":
            continue
        first = b.text.strip().split("\n", 1)[0]
        if _covered_by_canonical(canon, b.start, b.end - 1):
            continue
        if TOC_INLINE_RE.match(first):
            found.append(
                LegacyBlock(
                    name="toc",
                    convention="embedded «**На странице / On this page:**» (второе оглавление)",
                    start=b.start,
                    end=b.end - 1,
                )
            )
        elif META_HEAD_RE.match(first):
            found.append(
                LegacyBlock(
                    name="meta",
                    convention="extrasensory шапка «**Модуль:** … **Источник материала:** …»",
                    start=b.start,
                    end=b.end - 1,
                )
            )
        elif _is_link_line(b.text):
            # Позиция намеренно НЕ учитывается: если требовать «сразу под H1»,
            # то после вырезания первой навигации следующая крошка становится
            # «первой» и вылезает на втором проходе — normalize перестаёт быть
            # идемпотентным (CRS906). Абзац из одних ссылок — навигация где бы
            # он ни стоял.
            conv = (
                "uap строка ссылок сразу под H1 (labs)"
                if _follows_h1(blocks, b)
                else "абзац из одних ссылок (крошки / prev-next)"
            )
            found.append(
                LegacyBlock(name="nav", convention=conv, start=b.start, end=b.end - 1)
            )

    # --- extrasensory: курсивный футер-провенанс последним абзацем.
    # Требования узкие намеренно: только одинарный курсив (не **bold**),
    # только последний блок документа и только с признаком провенанса.
    # Иначе эвристика съедала бы «**Mnemonics / Мнемоники:**» и подзаголовок
    # README, а после вырезания последнего абзаца следующий становился бы
    # «последним» — normalize перестал бы быть идемпотентным (CRS906).
    if blocks:
        last = max(blocks, key=lambda b: b.start)
        body = last.text.strip()
        if (
            last.type == "paragraph"
            and 40 < len(body) < 600
            and re.fullmatch(r"[*_](?![*_]).+(?<![*_])[*_]", body, re.DOTALL)
            and PROVENANCE_RE.search(body)
            and not _covered_by_canonical(canon, last.start, last.end - 1)
            and not any(f.start <= last.start <= f.end for f in found)
        ):
            found.append(
                LegacyBlock(
                    name="footer",
                    convention="extrasensory курсивный футер-провенанс",
                    start=last.start,
                    end=last.end - 1,
                )
            )

    found.sort(key=lambda f: (f.start, f.name))
    # убираем вложенные дубли (например inline-оглавление внутри NAV-TOP)
    out: list[LegacyBlock] = []
    for f in found:
        if any(o is not f and o.start <= f.start and f.end <= o.end for o in found if o.start != f.start or o.end != f.end):
            continue
        out.append(f)
    return out


def _heading_text(block_text: str) -> str:
    return re.sub(r"^#+\s*", "", block_text.strip().split("\n", 1)[0]).strip()


def _follows_h1(blocks: list[Blk], para: Blk) -> bool:
    before = [b for b in blocks if b.end <= para.start]
    if not before:
        return False
    prev = max(before, key=lambda b: b.start)
    return prev.type == "heading" and prev.level == 1


# --------------------------------------------------------------------------
# автофикс и нормализация


def wrap_legacy_blocks(text: str, generated: bool = False) -> tuple[str, list[LegacyBlock]]:
    """CRS901 --fix: обернуть легаси-блоки каноническими маркерами §E.2.

    Идемпотентно: уже обёрнутые блоки не распознаются как легаси
    (`_covered_by_canonical`), поэтому повторный вызов ничего не меняет.
    Легаси-маркеры `<!--NAV-TOP-->` заменяются каноническими, остальные
    конвенции обрамляются.
    """
    legacy = detect_legacy_blocks(text)
    if not legacy:
        return text, []
    lines = text.split("\n")
    attrs = " generated=true" if generated else ""
    # обрабатываем с конца, чтобы не сдвигать индексы
    for lb in sorted(legacy, key=lambda x: x.start, reverse=True):
        start_marker = f"<!-- arcanum:{lb.name}:start{attrs} -->"
        end_marker = f"<!-- arcanum:{lb.name}:end -->"
        if LEGACY_NAV_TOP.search(lines[lb.start]) or LEGACY_NAV_BOT.search(lines[lb.start]):
            lines[lb.end] = end_marker
            lines[lb.start] = start_marker
        else:
            lines.insert(lb.end + 1, end_marker)
            lines.insert(lb.start, start_marker)
    return "\n".join(lines), legacy


def strip_canonical_blocks(text: str, names: tuple[str, ...] = KNOWN_BLOCKS) -> str:
    """Удалить канонические блоки целиком (шаг Strip из §E.3)."""
    canon, _ = canonical_blocks(text)
    if not canon:
        return text
    lines = text.split("\n")
    drop: set[int] = set()
    for c in canon:
        if c.name == "platform-only":
            # §E.2: platform-only раскрывается, а не вырезается
            drop.add(c.start_line)
            drop.add(c.end_line)
            continue
        if c.name in names:
            drop.update(range(c.start_line, c.end_line + 1))
    return "\n".join(l for i, l in enumerate(lines) if i not in drop)


def normalize_whitespace(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n").lstrip("﻿")
    text = "\n".join(l.rstrip() for l in text.split("\n"))
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip("\n") + "\n"


def normalize(text: str, strip: tuple[str, ...] = KNOWN_BLOCKS) -> str:
    """`normalize` из §E.1 п.4: обёртка легаси → вырезание блоков → пробелы.

    Инвариант, который проверяет CRS906: normalize(normalize(x)) == normalize(x).
    """
    wrapped, _ = wrap_legacy_blocks(text)
    return normalize_whitespace(strip_canonical_blocks(wrapped, strip))
