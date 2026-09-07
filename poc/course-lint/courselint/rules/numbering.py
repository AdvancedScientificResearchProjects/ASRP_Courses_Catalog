"""CRS5xx — нумерация и порядок (§D)."""

from __future__ import annotations

import re

from ..model import FLAT_DOC_RE
from ..registry import ERROR, WARN, Finding, rule


def _sibling_groups(course):
    """Группы сиблингов: модули курса и уроки каждого модуля."""
    yield "modules", course.modules
    for m in course.modules:
        lessons = [l for l in m.children if l.kind == "lesson"]
        if lessons:
            yield m.dir_rel, lessons


@rule("CRS501", ERROR, fixable=True, title="префикс NN каталога не совпадает с index")
def crs501(ctx):
    for ent in ctx.course.entities():
        if ent.kind == "homework":
            continue
        if ent.prefix is None:
            yield Finding(
                code="CRS501",
                path=ent.dir_rel,
                message=f"каталог «{ent.dir_name}» без числового префикса NN- (§C.3)",
                suggestion="course fix --renumber",
            )
            continue
        if ent.index is None:
            continue
        if ent.prefix != ent.index:
            yield Finding(
                code="CRS501",
                path=ent.yaml.rel,
                message=(
                    f"префикс каталога {ent.prefix:02d} ≠ index {ent.index} "
                    f"(«{ent.dir_name}»)"
                ),
                suggestion="course fix --renumber",
            )


@rule("CRS502", ERROR, fixable=True, title="дубликат префикса NN среди сиблингов")
def crs502(ctx):
    for parent, group in _sibling_groups(ctx.course):
        by_prefix: dict[int, list] = {}
        for ent in group:
            if ent.prefix is not None:
                by_prefix.setdefault(ent.prefix, []).append(ent)
        for prefix, ents in sorted(by_prefix.items()):
            if len(ents) < 2:
                continue
            desc = ", ".join(
                f"{e.dir_name} (index {e.index})" for e in sorted(ents, key=lambda x: x.dir_name)
            )
            yield Finding(
                code="CRS502",
                path=ents[-1].yaml.rel,
                message=f"дубликат префикса {prefix:02d} среди сиблингов: {desc}",
                suggestion=f"course fix --renumber {parent}",
                related=[e.dir_rel for e in ents[:-1]],
            )


@rule("CRS503", WARN, fixable=True, title="дыра в нумерации сиблингов")
def crs503(ctx):
    for parent, group in _sibling_groups(ctx.course):
        nums = sorted({e.prefix for e in group if e.prefix is not None})
        if len(nums) < 2:
            continue
        missing = [n for n in range(nums[0], nums[-1] + 1) if n not in nums]
        if missing:
            yield Finding(
                code="CRS503",
                path=parent,
                message=(
                    f"дыра в нумерации: нет {', '.join(f'{n:02d}' for n in missing)} "
                    f"(есть {nums[0]:02d}–{nums[-1]:02d})"
                ),
                suggestion="course fix --renumber",
            )


@rule("CRS504", ERROR, fixable=True, title="нумерация начинается не с 01")
def crs504(ctx):
    for parent, group in _sibling_groups(ctx.course):
        nums = sorted({e.prefix for e in group if e.prefix is not None})
        if not nums or nums[0] == 1:
            continue
        first = [e for e in group if e.prefix == nums[0]]
        yield Finding(
            code="CRS504",
            path=first[0].dir_rel,
            message=(
                f"нумерация начинается с {nums[0]:02d}, а не с 01 "
                f"(«{first[0].dir_name}», index {first[0].index})"
            ),
            suggestion="course fix --renumber",
        )


@rule("CRS505", WARN, fixable=True, title="order во front-matter не совпадает с NN в имени файла")
def crs505(ctx):
    for doc in ctx.course.flat_docs:
        name = doc.rel.rsplit("/", 1)[1]
        m = FLAT_DOC_RE.match(name)
        if not m:
            continue
        nn = int(m.group(2))
        fm = doc.front_matter or {}
        order = fm.get("order")
        if isinstance(order, int) and order != nn:
            yield Finding(
                code="CRS505",
                path=doc.rel,
                message=f"front-matter order: {order} ≠ NN в имени файла ({nn:02d})",
                suggestion="course fix --rules CRS505 (yaml ← имя файла)",
            )


@rule("CRS530", WARN, fixable=False, title="имя плоского документа не по конвенции §C.3")
def crs530(ctx):
    expect = {
        "lecture": "NN-<slug>.md",
        "lab": "LAB-NN-<slug>.md",
        "assignment": "A-NN-<slug>.md",
        "exam": "EXAM-NN-<slug>.md",
        "project": "P-NN-<slug>.md",
        "reading": "README.md",
    }
    prefix_for = {
        "lecture": None,
        "lab": "LAB",
        "assignment": "A",
        "exam": "EXAM",
        "project": "P",
        "reading": "R",
    }
    for doc in ctx.course.flat_docs:
        name = doc.rel.rsplit("/", 1)[1]
        m = FLAT_DOC_RE.match(name)
        want = prefix_for.get(doc.kind)
        ok = bool(m) and ((m.group(1) or "").upper() or None) == (want.upper() if want else None)
        if ok:
            continue
        yield Finding(
            code="CRS530",
            path=doc.rel,
            message=(
                f"имя «{name}» не по конвенции для {doc.kind}: ожидается "
                f"{expect.get(doc.kind, 'NN-<slug>.md')}"
            ),
        )
