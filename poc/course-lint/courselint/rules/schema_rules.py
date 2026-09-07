"""CRS0xx — схемы и файлы (§D)."""

from __future__ import annotations

import re

from ..model import split_front_matter
from ..registry import ERROR, WARN, Finding, rule
from ..schemas_loader import describe, find_line, validate

PLACEHOLDER_RE = re.compile(r"^(pending|todo|tbd|xxx+|none|null|changeme)", re.IGNORECASE)
CURRENT_SCHEMA_VERSION = 2

_KIND_FOR = {"module": "module", "lesson": "lesson", "homework": "homework"}


def _schema_findings(ctx, kind: str, doc, code: str) -> list[Finding]:
    """Валидация одного YAML-документа схемой; ошибки → findings."""
    out: list[Finding] = []
    if not doc.exists:
        return out
    if doc.error:
        out.append(
            Finding(
                code=code,
                path=doc.rel,
                message=f"YAML не парсится: {doc.error}",
                level=ERROR,
            )
        )
        return out
    text = ctx.course.read_text(doc.rel)
    for err in validate(kind, doc.data):
        pointer = "/".join(str(p) for p in err.absolute_path) or "<root>"
        out.append(
            Finding(
                code=code,
                path=doc.rel,
                line=find_line(text, pointer),
                message=f"{kind}.schema.json: {describe(err)}",
            )
        )
    return out


@rule("CRS001", ERROR, fixable=False, title="course.yaml валиден по схеме v2")
def crs001(ctx):
    doc = ctx.course.course_yaml
    if not doc.exists:
        yield Finding(code="CRS001", path="course.yaml", message="файл отсутствует")
        return
    yield from _schema_findings(ctx, "course", doc, "CRS001")


@rule("CRS002", ERROR, fixable=False, title="arcanum.yaml валиден по схеме v2")
def crs002(ctx):
    doc = ctx.course.arcanum_yaml
    if not doc.exists:
        yield Finding(code="CRS002", path="arcanum.yaml", message="файл отсутствует")
        return
    yield from _schema_findings(ctx, "arcanum", doc, "CRS002")


@rule(
    "CRS003",
    ERROR,
    fixable=True,
    title="module.yaml / lesson.yaml / homework.yaml валидны; порог требований — по status",
)
def crs003(ctx):
    for ent in ctx.course.entities():
        kind = _KIND_FOR[ent.kind]
        if not ent.yaml.exists:
            continue  # это CRS006/CRS301
        yield from _schema_findings(ctx, kind, ent.yaml, "CRS003")


@rule("CRS004", ERROR, fixable=True, title="inline front-matter плоских документов tracks/**")
def crs004(ctx):
    for doc in ctx.course.flat_docs:
        if doc.fm_error:
            yield Finding(
                code="CRS004",
                path=doc.rel,
                line=2,
                message=f"front-matter не парсится: {doc.fm_error}",
            )
            continue
        if doc.front_matter is None:
            lvl = WARN if doc.legacy_location else ERROR
            extra = " (легаси-расположение, канон — tracks/<kind>/)" if doc.legacy_location else ""
            yield Finding(
                code="CRS004",
                path=doc.rel,
                line=1,
                level=lvl,
                message=f"нет inline front-matter (§C.2), type: {doc.kind}{extra}",
                suggestion="course fix --scaffold-yaml (скаффолд из H1 и имени файла)",
            )
            continue
        text = ctx.course.read_text(doc.rel)
        for err in validate("frontmatter", doc.front_matter):
            pointer = "/".join(str(p) for p in err.absolute_path) or "<root>"
            yield Finding(
                code="CRS004",
                path=doc.rel,
                line=find_line(text, pointer),
                level=WARN if doc.legacy_location else ERROR,
                message=f"frontmatter.schema.json: {describe(err)}",
            )


@rule("CRS005", WARN, fixable=True, title="schema_version ниже текущей")
def crs005(ctx):
    for doc in (ctx.course.course_yaml, ctx.course.arcanum_yaml):
        if not doc.exists or doc.error:
            continue
        ver = doc.data.get("schema_version")
        if ver is None:
            yield Finding(
                code="CRS005",
                path=doc.rel,
                line=1,
                message=f"нет schema_version (ожидается {CURRENT_SCHEMA_VERSION})",
                suggestion="course fix --migrate-v2",
            )
        elif isinstance(ver, int) and ver < CURRENT_SCHEMA_VERSION:
            yield Finding(
                code="CRS005",
                path=doc.rel,
                line=find_line(ctx.course.read_text(doc.rel), "schema_version"),
                message=f"schema_version: {ver} < {CURRENT_SCHEMA_VERSION}",
                suggestion="course fix --migrate-v2",
            )


@rule("CRS006", ERROR, fixable=False, title="обязательные файлы курса и сущностей")
def crs006(ctx):
    course = ctx.course
    for req in ("course.yaml", "arcanum.yaml", "README.md"):
        if not course.abs(req).is_file():
            yield Finding(code="CRS006", path=req, message="обязательный файл отсутствует")
    if not course.modules:
        yield Finding(
            code="CRS006", path="modules", message="нет ни одного модуля в content_root"
        )
    for m in course.modules:
        if not m.yaml.exists:
            yield Finding(
                code="CRS006", path=f"{m.dir_rel}/module.yaml", message="module.yaml отсутствует"
            )
        if not course.abs(f"{m.dir_rel}/content.md").is_file():
            yield Finding(
                code="CRS006",
                path=f"{m.dir_rel}/content.md",
                message="у модуля нет content.md (единственный source_path по §A.2)",
            )
        for l in m.children:
            if l.kind != "lesson":
                continue
            if not l.yaml.exists:
                yield Finding(
                    code="CRS006",
                    path=f"{l.dir_rel}/lesson.yaml",
                    message="lesson.yaml отсутствует",
                )
            files = course.content_files(l)
            has_single = any(f.endswith("/content.md") for f in files)
            has_split = any("/contents/" in f for f in files)
            if not files:
                yield Finding(
                    code="CRS006",
                    path=l.dir_rel,
                    message="у урока нет ни content.md, ни contents/<lang>.md",
                )
            elif has_single and has_split:
                # xor по §D CRS006 — но это ровно extrasensory, см. CRS903
                yield Finding(
                    code="CRS006",
                    path=l.dir_rel,
                    level=WARN,
                    message=(
                        "у урока одновременно content.md и contents/<lang>.md "
                        "(§D требует xor) — два представления одного урока"
                    ),
                    suggestion="см. CRS903: проверить, не разошлись ли они",
                )


@rule("CRS007", ERROR, fixable=False, title="kind: academic → SYLLABUS.md существует и непустой")
def crs007(ctx):
    doc = ctx.course.course_yaml
    if not doc.exists or doc.error:
        return
    if doc.data.get("kind") != "academic":
        return
    p = ctx.course.abs("SYLLABUS.md")
    if not p.is_file():
        yield Finding(code="CRS007", path="SYLLABUS.md", message="kind: academic, но файла нет")
    elif p.stat().st_size < 200:
        yield Finding(
            code="CRS007", path="SYLLABUS.md", message=f"SYLLABUS.md почти пустой ({p.stat().st_size} Б)"
        )


@rule("CRS010", ERROR, fixable=True, title="course.yaml.id — плейсхолдер вместо null")
def crs010(ctx):
    doc = ctx.course.course_yaml
    if not doc.exists or doc.error:
        return
    cid = doc.data.get("id")
    if isinstance(cid, str) and PLACEHOLDER_RE.match(cid.strip()):
        yield Finding(
            code="CRS010",
            path="course.yaml",
            line=find_line(ctx.course.read_text("course.yaml"), "id"),
            message=f"id: {cid!r} — ad-hoc плейсхолдер; до появления курса на платформе должно быть null",
            suggestion="course fix --migrate-v2 (id → null)",
        )


@rule("CRS011", ERROR, fixable=True, title="content.md сущности не содержит YAML front-matter")
def crs011(ctx):
    for ent in ctx.course.entities():
        for rel in ctx.course.content_files(ent):
            raw, _ = split_front_matter(ctx.course.read_text(rel))
            if raw is not None:
                yield Finding(
                    code="CRS011",
                    path=rel,
                    line=1,
                    message=(
                        "в content-файле сущности есть YAML front-matter; "
                        "метаданные живут только в sidecar (§C.1)"
                    ),
                )


@rule("CRS012", WARN, fixable=False, title="remote_id задан, но course.yaml.id пуст")
def crs012(ctx):
    doc = ctx.course.course_yaml
    if not doc.exists or doc.error:
        return
    cid = doc.data.get("id")
    if cid and not PLACEHOLDER_RE.match(str(cid)):
        return
    for ent in ctx.course.entities():
        if ent.data.get("remote_id"):
            yield Finding(
                code="CRS012",
                path=ent.yaml.rel,
                message=(
                    f"remote_id задан ({ent.data['remote_id']}), но course.yaml.id пуст/плейсхолдер "
                    "— сущность опубликована, а курс формально нет"
                ),
            )
