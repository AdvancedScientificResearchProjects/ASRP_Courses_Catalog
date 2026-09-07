"""Заголовки, якоря по алгоритму GitHub и извлечение ссылок.

Алгоритм якоря GitHub (`github-slugger`), важные детали:

1. текст заголовка берётся **после** снятия markdown-разметки: `**bold**` →
   `bold`, `` `volatile` `` → `volatile`, `[text](url)` → `text`, HTML-теги
   удаляются;
2. приводится к нижнему регистру;
3. удаляется всё, кроме букв/цифр/`_`/`-`/пробелов (пунктуация и эмодзи —
   именно удаляются, а не заменяются на дефис). Юникод сохраняется, поэтому
   кириллица остаётся;
4. **каждый** пробел заменяется на `-`; повторные пробелы НЕ склеиваются;
5. дубликаты получают суффиксы `-1`, `-2`, ….

Пункты 3–4 дают ровно ту разницу, из-за которой в embedded разошлись два
оглавления: «Overview / Обзор» → `overview--обзор` (слэш удалён, остались два
пробела), а не `overview-обзор`.
"""

from __future__ import annotations

import dataclasses
import re
import unicodedata

from markdown_it import MarkdownIt

_MD = MarkdownIt("commonmark").enable("table").enable("strikethrough")

# всё, что не буква/цифра/подчёркивание/дефис/пробел — удаляется
_STRIP_RE = re.compile(r"[^\w\- ]", re.UNICODE)
_HTML_TAG_RE = re.compile(r"<[^>]*>")
_ANCHOR_ATTR_RE = re.compile(
    r"""<a\s[^>]*?(?:name|id)\s*=\s*["']([^"']+)["']""", re.IGNORECASE
)


def slugify(text: str) -> str:
    """Один заголовок → якорь по правилам GitHub (без учёта дубликатов)."""
    s = _HTML_TAG_RE.sub("", text)
    s = unicodedata.normalize("NFC", s)
    s = s.strip().lower()
    s = _STRIP_RE.sub("", s)
    return s.replace(" ", "-")


class Slugger:
    """GitHub-совместимая нумерация дубликатов."""

    def __init__(self) -> None:
        self._seen: dict[str, int] = {}

    def slug(self, text: str) -> str:
        base = slugify(text)
        if base not in self._seen:
            self._seen[base] = 0
            return base
        self._seen[base] += 1
        return f"{base}-{self._seen[base]}"


@dataclasses.dataclass
class Heading:
    level: int
    text: str
    anchor: str
    line: int  # 1-based


@dataclasses.dataclass
class Link:
    href: str
    text: str
    line: int  # 1-based
    is_image: bool = False


def _inline_plain(tok) -> str:
    """Текст inline-токена без разметки: bold/code/link-text разворачиваются."""
    parts: list[str] = []
    for ch in tok.children or []:
        if ch.type in ("text", "code_inline"):
            parts.append(ch.content)
        elif ch.type == "softbreak" or ch.type == "hardbreak":
            parts.append(" ")
        elif ch.type == "html_inline":
            continue
        elif ch.type == "image":
            continue
    return "".join(parts)


def headings(text: str) -> list[Heading]:
    tokens = _MD.parse(text)
    slugger = Slugger()
    out: list[Heading] = []
    pending: tuple[int, int] | None = None  # (level, line)
    for tok in tokens:
        if tok.type == "heading_open":
            level = int(tok.tag[1]) if tok.tag[1:].isdigit() else 1
            pending = (level, (tok.map[0] if tok.map else 0) + 1)
        elif tok.type == "inline" and pending:
            level, line = pending
            plain = _inline_plain(tok)
            out.append(
                Heading(level=level, text=plain.strip(), anchor=slugger.slug(plain), line=line)
            )
            pending = None
    return out


def anchors(text: str) -> set[str]:
    """Все якоря файла: из заголовков + явные `<a name=…>` / `id=…`."""
    out = {h.anchor for h in headings(text)}
    out.update(m.group(1) for m in _ANCHOR_ATTR_RE.finditer(text))
    return out


#: `[x](file://…)` и подобные схемы markdown-it отбрасывает своим
#: validateLink, поэтому в AST такой ссылки нет вообще — добираем регекспом.
_UNSAFE_LINK_RE = re.compile(r"\[[^\]]*\]\(\s*((?:file|javascript|vbscript|data):[^)\s]*)")


def links(text: str) -> list[Link]:
    """Все markdown-ссылки и картинки с номерами строк."""
    lines = text.split("\n")
    out: list[Link] = []

    def locate(tok, href: str) -> int:
        """Номер строки, где реально стоит href (в абзаце их может быть много)."""
        if not tok.map:
            return 1
        start, end = tok.map[0], min(tok.map[1], len(lines))
        needle = href.split("#")[0] or href
        for i in range(start, end):
            if needle and needle in lines[i]:
                return i + 1
        return start + 1

    for tok in _MD.parse(text):
        if tok.type != "inline":
            continue
        stack: list[tuple[str, list[str]]] = []
        for ch in tok.children or []:
            if ch.type == "link_open":
                stack.append((ch.attrGet("href") or "", []))
            elif ch.type == "link_close" and stack:
                href, buf = stack.pop()
                out.append(Link(href=href, text="".join(buf), line=locate(tok, href)))
            elif ch.type == "image":
                src = ch.attrGet("src") or ""
                out.append(
                    Link(
                        href=src,
                        # alt лежит в content: attrGet("alt") заполняется только рендерером
                        text=ch.content or "",
                        line=locate(tok, src),
                        is_image=True,
                    )
                )
            elif ch.type in ("text", "code_inline") and stack:
                stack[-1][1].append(ch.content)

    for m in _UNSAFE_LINK_RE.finditer(text):
        out.append(Link(href=m.group(1), text="", line=text.count("\n", 0, m.start()) + 1))
    return out
