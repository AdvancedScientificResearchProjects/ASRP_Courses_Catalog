"""CRS1xx — идентичность (§D)."""

from __future__ import annotations

import re
import uuid

from ..registry import ERROR, WARN, Finding, rule

UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.IGNORECASE
)
#: §C.3 — детерминированная миграция легаси-id
NAMESPACE_ASRP = uuid.uuid5(uuid.NAMESPACE_URL, "https://asrp.tech/schemas/course/v2")


def _course_id(ctx) -> str | None:
    doc = ctx.course.course_yaml
    if not doc.exists or doc.error:
        return None
    cid = doc.data.get("id")
    return cid if isinstance(cid, str) else None


@rule("CRS101", ERROR, fixable=False, title="id уникален в курсе")
def crs101(ctx):
    seen: dict[str, list[str]] = {}
    for ent in ctx.course.entities():
        i = ent.data.get("id")
        if isinstance(i, str) and i:
            seen.setdefault(i, []).append(ent.yaml.rel)
    for doc in ctx.course.flat_docs:
        i = (doc.front_matter or {}).get("id")
        if isinstance(i, str) and i:
            seen.setdefault(i, []).append(doc.rel)
    for i, paths in sorted(seen.items()):
        if len(paths) > 1:
            yield Finding(
                code="CRS101",
                path=paths[-1],
                message=f"id {i} встречается {len(paths)} раз",
                related=paths[:-1],
            )


@rule("CRS102", ERROR, fixable=False, title="slug уникален среди сиблингов")
def crs102(ctx):
    groups = [("modules", ctx.course.modules)]
    for m in ctx.course.modules:
        groups.append((m.dir_rel, [l for l in m.children if l.kind == "lesson"]))
    for parent, group in groups:
        seen: dict[str, list] = {}
        for ent in group:
            s = ent.data.get("slug") or ent.dir_slug
            if isinstance(s, str):
                seen.setdefault(s, []).append(ent)
        for s, ents in sorted(seen.items()):
            if len(ents) > 1:
                yield Finding(
                    code="CRS102",
                    path=ents[-1].yaml.rel,
                    message=f"slug «{s}» дублируется среди сиблингов в {parent}",
                    related=[e.dir_rel for e in ents[:-1]],
                )


@rule("CRS104", ERROR, fixable=True, title="module_id / course_id не совпадают с родителем")
def crs104(ctx):
    cid = _course_id(ctx)
    for m in ctx.course.modules:
        declared = m.data.get("course_id")
        if cid and isinstance(declared, str) and declared != cid:
            yield Finding(
                code="CRS104",
                path=m.yaml.rel,
                message=f"course_id {declared} ≠ course.yaml.id {cid}",
                suggestion="course fix --rules CRS104",
            )
        mid = m.data.get("id")
        for l in m.children:
            if l.kind != "lesson":
                continue
            declared = l.data.get("module_id")
            if isinstance(mid, str) and isinstance(declared, str) and declared != mid:
                yield Finding(
                    code="CRS104",
                    path=l.yaml.rel,
                    message=f"module_id {declared} ≠ id родительского модуля {mid}",
                    suggestion="course fix --rules CRS104",
                )


@rule("CRS105", ERROR, fixable=False, title="remote_id встречается дважды")
def crs105(ctx):
    seen: dict[str, list[str]] = {}
    for ent in ctx.course.entities():
        r = ent.data.get("remote_id")
        if isinstance(r, str) and r:
            seen.setdefault(r, []).append(ent.yaml.rel)
    for r, paths in sorted(seen.items()):
        if len(paths) > 1:
            yield Finding(
                code="CRS105",
                path=paths[-1],
                message=(
                    f"remote_id {r} указан у {len(paths)} сущностей — publish перезапишет "
                    "одну другой"
                ),
                related=paths[:-1],
            )


@rule("CRS106", WARN, fixable=True, title="id не UUID (легаси id: 06-qnx-deep-case)")
def crs106(ctx):
    cid = _course_id(ctx)
    for ent in ctx.course.entities():
        i = ent.data.get("id")
        if not isinstance(i, str) or not i or UUID_RE.match(i):
            continue
        slug = ent.data.get("slug") or ent.dir_slug or ent.dir_name
        parts = [cid or ctx.course.slug]
        if ent.kind == "module":
            parts.append(str(slug))
        else:
            parent_slug = ent.parent.data.get("slug") if ent.parent else None
            parts.append(str(parent_slug or (ent.parent.dir_name if ent.parent else "")))
            parts.append(str(slug))
        suggested = uuid.uuid5(NAMESPACE_ASRP, "/".join(parts))
        yield Finding(
            code="CRS106",
            path=ent.yaml.rel,
            message=f"id «{i}» не UUID (легаси-форма)",
            suggestion=f"course ids --assign → uuid5 {suggested}, старое в legacy_id",
        )


@rule("CRS107", ERROR, fixable=True, title="slug в yaml не совпадает со slug каталога")
def crs107(ctx):
    for ent in ctx.course.entities():
        if ent.kind == "homework":
            continue
        yaml_slug = ent.data.get("slug")
        if not isinstance(yaml_slug, str) or not yaml_slug:
            continue
        dir_slug = ent.dir_slug
        if dir_slug is None:
            continue
        if yaml_slug == dir_slug:
            continue
        # частый легаси-вариант: в yaml лежит имя каталога вместе с префиксом
        if yaml_slug == ent.dir_name:
            yield Finding(
                code="CRS107",
                path=ent.yaml.rel,
                message=(
                    f"slug «{yaml_slug}» содержит числовой префикс; §B.3 требует "
                    f"хранить slug без него («{dir_slug}»)"
                ),
                suggestion="course fix --rules CRS107 (yaml ← каталог)",
            )
        else:
            yield Finding(
                code="CRS107",
                path=ent.yaml.rel,
                message=f"slug «{yaml_slug}» ≠ slug каталога «{dir_slug}»",
                suggestion="course fix --rules CRS107 (yaml ← каталог)",
            )


@rule("CRS908", WARN, fixable=False, title="status: published, но remote_id пуст")
def crs908(ctx):
    for ent in ctx.course.entities():
        if ent.status == "published" and not ent.data.get("remote_id"):
            yield Finding(
                code="CRS908",
                path=ent.yaml.rel,
                message="status: published, но remote_id пуст — на платформе сущности нет",
            )
