"""CRS2xx — ссылки, якоря, ассеты (§D)."""

from __future__ import annotations

import os
import posixpath
import re
from urllib.parse import unquote, urlsplit

from ..anchors import anchors, links
from ..model import in_links_scope
from ..registry import ERROR, WARN, Finding, rule

EXTERNAL_RE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:)?//", re.IGNORECASE)
SCHEME_RE = re.compile(r"^(?:https?|mailto|tel|ftp|data|arcanum):", re.IGNORECASE)
FORBIDDEN_PREFIXES = (".asrp/", ".arcanum/", "dist/", "platform/")


def _scoped_md(ctx):
    for rel in ctx.course.md_files:
        if in_links_scope(rel):
            yield rel


def _file_links(ctx, rel: str):
    return ctx.cached(("links", rel), lambda: links(ctx.course.read_text(rel)))


def _file_anchors(ctx, rel: str):
    return ctx.cached(("anchors", rel), lambda: anchors(ctx.course.read_text(rel)))


def resolve_target(course, src_rel: str, href: str) -> tuple[str | None, str]:
    """(нормализованный путь внутри курса | None, фрагмент)."""
    parts = urlsplit(href)
    frag = unquote(parts.fragment)
    path = unquote(parts.path)
    if not path:
        return src_rel, frag
    if path.startswith("/"):
        target = path.lstrip("/")
    else:
        target = posixpath.normpath(posixpath.join(posixpath.dirname(src_rel), path))
    if target.startswith(".."):
        return None, frag  # выход за пределы курса
    if href.endswith("/") or (course.abs(target).is_dir()):
        target = posixpath.join(target, "README.md")
    return target, frag


@rule("CRS201", ERROR, fixable=True, title="относительная ссылка не разрешается в файл/каталог")
def crs201(ctx):
    course = ctx.course
    basename_index: dict[str, list[str]] = {}
    for rel in course.md_files:
        basename_index.setdefault(os.path.basename(rel), []).append(rel)

    for rel in _scoped_md(ctx):
        for ln in _file_links(ctx, rel):
            href = ln.href.strip()
            if not href or href.startswith("#") or SCHEME_RE.match(href) or EXTERNAL_RE.match(href):
                continue
            target, _frag = resolve_target(course, rel, href)
            if target is None:
                yield Finding(
                    code="CRS201",
                    path=rel,
                    line=ln.line,
                    message=f"ссылка «{href}» ведёт за пределы курса",
                )
                continue
            if course.abs(target).exists():
                continue
            sm = course.is_in_submodule(target)
            if sm:
                continue  # это CRS204
            base = os.path.basename(target)
            cands = basename_index.get(base, [])
            sug = ""
            if len(cands) == 1:
                sug = f"единственный кандидат с тем же именем: {cands[0]}"
            yield Finding(
                code="CRS201",
                path=rel,
                line=ln.line,
                message=f"битая ссылка «{href}» → {target} (файла нет)",
                suggestion=sug,
                fixable=bool(sug),
            )


@rule("CRS202", ERROR, fixable=True, title="якорь не существует (алгоритм слагификации GitHub)")
def crs202(ctx):
    course = ctx.course
    for rel in _scoped_md(ctx):
        own = _file_anchors(ctx, rel)
        for ln in _file_links(ctx, rel):
            href = ln.href.strip()
            if not href or SCHEME_RE.match(href) or EXTERNAL_RE.match(href):
                continue
            parts = urlsplit(href)
            if not parts.fragment:
                continue
            target, frag = resolve_target(course, rel, href)
            if target is None:
                continue
            if target == rel:
                have = own
            else:
                if not course.abs(target).is_file() or not target.endswith(".md"):
                    continue
                if course.is_in_submodule(target):
                    continue
                have = _file_anchors(ctx, target)
            if frag in have:
                continue
            near = _closest(frag, have)
            where = "в этом файле" if target == rel else target
            yield Finding(
                code="CRS202",
                path=rel,
                line=ln.line,
                message=f"якоря «#{frag}» нет {where}",
                suggestion=(f"похожий якорь: #{near}" if near else ""),
                fixable=bool(near),
            )


def _closest(frag: str, have: set[str]) -> str | None:
    """Ближайший якорь: чаще всего отличается только числом дефисов."""
    if not have:
        return None
    squash = re.sub(r"-+", "-", frag)
    for a in have:
        if re.sub(r"-+", "-", a) == squash:
            return a
    import difflib

    m = difflib.get_close_matches(frag, sorted(have), n=1, cutoff=0.85)
    return m[0] if m else None


@rule("CRS204", WARN, fixable=False, title="ссылка внутрь неинициализированного submodule")
def crs204(ctx):
    course = ctx.course
    if not course.submodules:
        return
    counts: dict[tuple[str, str], int] = {}
    lines: dict[tuple[str, str], int] = {}
    for rel in _scoped_md(ctx):
        for ln in _file_links(ctx, rel):
            href = ln.href.strip()
            if not href or href.startswith("#") or SCHEME_RE.match(href) or EXTERNAL_RE.match(href):
                continue
            target, _f = resolve_target(course, rel, href)
            if target is None:
                continue
            sm = course.is_in_submodule(target)
            if not sm or course.submodule_initialized(sm):
                continue
            key = (rel, sm)
            counts[key] = counts.get(key, 0) + 1
            lines.setdefault(key, ln.line)
    level = ERROR if ctx.opts.require_submodules else WARN
    for key, n in sorted(counts.items()):
        rel, sm = key
        yield Finding(
            code="CRS204",
            path=rel,
            line=lines[key],
            level=level,
            message=(
                f"{n} ссылок внутрь submodule «{sm}», который не инициализирован "
                "— проверить цель невозможно"
            ),
            suggestion=f"git submodule update --init {sm}",
        )


@rule("CRS205", WARN, fixable=True, title="абсолютный путь или file:// в ссылке")
def crs205(ctx):
    for rel in _scoped_md(ctx):
        for ln in _file_links(ctx, rel):
            href = ln.href.strip()
            if href.startswith("/") or href.lower().startswith("file://"):
                yield Finding(
                    code="CRS205",
                    path=rel,
                    line=ln.line,
                    message=f"абсолютная ссылка «{href}» — при экспорте не разрешится",
                    suggestion="переписать относительным путём",
                )


@rule("CRS207", ERROR, fixable=False, title="ссылка из modules/** в .asrp/, .arcanum/, dist/")
def crs207(ctx):
    course = ctx.course
    for rel in _scoped_md(ctx):
        if not rel.startswith("modules/"):
            continue
        for ln in _file_links(ctx, rel):
            href = ln.href.strip()
            if not href or SCHEME_RE.match(href) or EXTERNAL_RE.match(href):
                continue
            target, _f = resolve_target(course, rel, href)
            if target and target.startswith(FORBIDDEN_PREFIXES):
                yield Finding(
                    code="CRS207",
                    path=rel,
                    line=ln.line,
                    message=(
                        f"публикуемый контент ссылается в служебный каталог: «{href}» → {target}"
                    ),
                )


@rule("CRS707", WARN, fixable=False, title="картинка без alt-текста")
def crs707(ctx):
    for rel in _scoped_md(ctx):
        for ln in _file_links(ctx, rel):
            if ln.is_image and not ln.text.strip():
                yield Finding(
                    code="CRS707",
                    path=rel,
                    line=ln.line,
                    message=f"картинка без alt-текста: {ln.href}",
                )
