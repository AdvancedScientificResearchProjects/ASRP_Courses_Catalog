"""CRS901 / CRS902 / CRS906 — служебные блоки, маркеры, идемпотентность (§E)."""

from __future__ import annotations

from ..blocks import canonical_blocks, detect_legacy_blocks, normalize
from ..model import in_default_scope
from ..registry import ERROR, WARN, Finding, rule


def _scoped_md(ctx):
    for rel in ctx.course.md_files:
        if in_default_scope(rel):
            yield rel


@rule(
    "CRS901",
    WARN,
    fixable=True,
    title="легаси-разметка служебных блоков вместо канонических маркеров arcanum:*",
)
def crs901(ctx):
    for rel in _scoped_md(ctx):
        text = ctx.course.read_text(rel)
        if not text:
            continue
        for lb in detect_legacy_blocks(text):
            yield Finding(
                code="CRS901",
                path=rel,
                line=lb.start + 1,
                message=(
                    f"служебный блок «{lb.name}» распознан эвристикой "
                    f"({lb.convention}), строки {lb.start + 1}–{lb.end + 1} — "
                    "не размечен каноническими маркерами"
                ),
                suggestion=(
                    f"course fix --rules CRS901 → <!-- arcanum:{lb.name}:start --> … "
                    f"<!-- arcanum:{lb.name}:end -->"
                ),
            )


@rule("CRS902", ERROR, fixable=False, title="маркер без пары, вложенность, неизвестное имя блока")
def crs902(ctx):
    for rel in _scoped_md(ctx):
        text = ctx.course.read_text(rel)
        if "arcanum:" not in text:
            continue
        _blocks, problems = canonical_blocks(text)
        for p in problems:
            line = None
            if p.startswith("строка "):
                try:
                    line = int(p.split()[1].rstrip(":"))
                except (IndexError, ValueError):
                    line = None
            yield Finding(code="CRS902", path=rel, line=line, message=p)


@rule("CRS906", ERROR, fixable=False, title="идемпотентность: normalize(normalize(x)) != normalize(x)")
def crs906(ctx):
    for rel in _scoped_md(ctx):
        text = ctx.course.read_text(rel)
        if not text:
            continue
        try:
            once = normalize(text)
            twice = normalize(once)
        except Exception as exc:  # pragma: no cover — защитный
            yield Finding(
                code="CRS906", path=rel, message=f"нормализация упала: {type(exc).__name__}: {exc}"
            )
            continue
        if once != twice:
            line = _first_diff_line(once, twice)
            yield Finding(
                code="CRS906",
                path=rel,
                line=line,
                message=(
                    "normalize не идемпотентен: второй проход меняет результат "
                    f"(первое расхождение — строка {line}); §E.1 п.4 нарушен"
                ),
            )


def _first_diff_line(a: str, b: str) -> int:
    al, bl = a.split("\n"), b.split("\n")
    for i in range(min(len(al), len(bl))):
        if al[i] != bl[i]:
            return i + 1
    return min(len(al), len(bl)) + 1
