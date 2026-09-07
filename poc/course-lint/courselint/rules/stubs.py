"""CRS4xx — заглушки, подозрительно пустые файлы, размер (§D).

Прямая мишень: в uap 14 из 16 лаб — шаблоны с плейсхолдерами.
Объём считается **после снятия служебных блоков**: иначе файл из одной
навигационной таблицы выглядит содержательным.
"""

from __future__ import annotations

import re

from ..blocks import normalize
from ..model import in_default_scope
from ..registry import ERROR, WARN, Finding, rule

STUB_MARKERS = (
    (re.compile(r"\bTODO\b"), "TODO"),
    (re.compile(r"\bTBD\b"), "TBD"),
    (re.compile(r"\bT\.?B\.?A\.?\b"), "TBA"),
    (re.compile(r"\bFIXME\b"), "FIXME"),
    (re.compile(r"\bWIP\b"), "WIP"),
    (re.compile(r"\bLorem ipsum\b", re.IGNORECASE), "Lorem ipsum"),
    (re.compile(r"\bcoming soon\b", re.IGNORECASE), "coming soon"),
    (re.compile(r"\bplaceholder\b", re.IGNORECASE), "placeholder"),
    (re.compile(r"\bstub\b", re.IGNORECASE), "stub"),
    (re.compile(r"в разработке", re.IGNORECASE), "в разработке"),
    (re.compile(r"будет добавлен", re.IGNORECASE), "будет добавлено"),
    (re.compile(r"заглушка", re.IGNORECASE), "заглушка"),
    (re.compile(r"<!--\s*arcanum:todo"), "arcanum:todo"),
    (re.compile(r"\.\.\.\s*$", re.MULTILINE), "многоточие как содержимое"),
    (re.compile(r"^\s*[-*]\s*(?:_{3,}|\.{3,})\s*$", re.MULTILINE), "пустой пункт списка"),
)

REVIEW_STATUSES = ("review", "published")
_WS = re.compile(r"\s+")


def _text_len(course, rel: str) -> tuple[int, str]:
    """Длина «настоящего» текста после снятия служебных блоков."""
    raw = course.read_text(rel)
    body = normalize(raw)
    body = re.sub(r"^#{1,6} .*$", "", body, flags=re.MULTILINE)  # заголовки не текст
    body = re.sub(r"^```.*?^```", "", body, flags=re.MULTILINE | re.DOTALL)
    body = re.sub(r"^\s*\|.*\|\s*$", "", body, flags=re.MULTILINE)
    return len(_WS.sub(" ", body).strip()), raw


def _entity_content_files(ctx):
    for ent in ctx.course.entities():
        for rel in ctx.course.content_files(ent):
            yield ent, rel


@rule("CRS401", ERROR, fixable=False, title="content.md пустой или короче 200 символов текста")
def crs401(ctx):
    for ent, rel in _entity_content_files(ctx):
        n, raw = _text_len(ctx.course, rel)
        if n >= 200:
            continue
        level = ERROR if ent.status in REVIEW_STATUSES else WARN
        what = "пустой" if not raw.strip() else f"{n} символов текста"
        yield Finding(
            code="CRS401",
            path=rel,
            level=level,
            message=(
                f"{ent.kind} {ent.status}: содержимое {what} после снятия служебных блоков"
            ),
        )


@rule("CRS402", WARN, fixable=False, title="заглушка: TODO / TBD / Lorem / «в разработке»")
def crs402(ctx):
    seen: set[str] = set()
    for _ent, rel in _entity_content_files(ctx):
        seen.add(rel)
        yield from _stub_findings(ctx, rel)
    for doc in ctx.course.flat_docs:
        if doc.rel not in seen:
            yield from _stub_findings(ctx, doc.rel)
    for rel in ctx.course.md_files:
        if rel in seen or not in_default_scope(rel) or not rel.endswith("README.md"):
            continue
        yield from _stub_findings(ctx, rel)


def _stub_findings(ctx, rel: str):
    raw = ctx.course.read_text(rel)
    if not raw:
        return
    body = normalize(raw)
    hits: list[str] = []
    for pat, name in STUB_MARKERS:
        m = pat.search(body)
        if m:
            hits.append(name)
    if not hits:
        return
    line = 1
    first = STUB_MARKERS[[n for _p, n in STUB_MARKERS].index(hits[0])][0].search(body)
    if first:
        line = body.count("\n", 0, first.start()) + 1
    yield Finding(
        code="CRS402",
        path=rel,
        line=line,
        message=f"признаки заглушки: {', '.join(sorted(set(hits))[:4])}",
    )


@rule(
    "CRS930",
    WARN,
    fixable=False,
    title="группа документов — заполненный по скелету шаблон, а не написанный материал",
)
def crs930(ctx):
    """Заглушку не всегда помечают словом TODO.

    В uap 14 из 16 лаб — один и тот же скелет разделов на 3–4.5 КБ, при том что
    LAB-01 и LAB-03 написаны на 15–17 КБ. Ни одного маркера-плейсхолдера в них
    нет, поэтому CRS402 их не видит: сигнал здесь — идентичная структура плюс
    обрыв объёма относительно живых документов той же группы.
    """
    from ..anchors import headings

    by_kind: dict[str, list[tuple[str, tuple, int]]] = {}
    for doc in ctx.course.flat_docs:
        text = ctx.course.read_text(doc.rel)
        if not text:
            continue
        skeleton = tuple(
            h.text.strip().lower() for h in headings(text) if h.level >= 2
        )
        if len(skeleton) < 3:
            continue
        n, _raw = _text_len(ctx.course, doc.rel)
        by_kind.setdefault(doc.kind, []).append((doc.rel, skeleton, n))

    for kind, docs in sorted(by_kind.items()):
        if len(docs) < 4:
            continue
        richest = max(n for _r, _s, n in docs)
        clusters: dict[tuple, list[tuple[str, int]]] = {}
        for rel, skeleton, n in docs:
            clusters.setdefault(skeleton, []).append((rel, n))
        for skeleton, members in clusters.items():
            if len(members) < 3:
                continue
            sizes = [n for _r, n in members]
            if max(sizes) >= 0.6 * richest and max(sizes) >= 8000:
                continue  # группа однородна, но написана полноценно
            rels = sorted(r for r, _n in members)
            yield Finding(
                code="CRS930",
                path=rels[0],
                message=(
                    f"{len(members)} из {len(docs)} документов типа {kind} имеют "
                    f"идентичный скелет из {len(skeleton)} разделов и объём "
                    f"{min(sizes)}–{max(sizes)} символов против {richest} у самого "
                    "полного — похоже на незаполненные шаблоны"
                ),
                suggestion="дописать или удалить (§A.3: заглушки удалить, CRS402)",
                related=rels[1:],
            )


@rule("CRS403", WARN, fixable=True, title="description — автозаглушка вида «Урок: <title>»")
def crs403(ctx):
    pat = re.compile(r"^\s*(урок|модуль|lesson|module|домашнее задание|homework)\s*[:—-]\s*(.+)$", re.IGNORECASE)
    for ent in ctx.course.entities():
        desc = ent.data.get("description")
        texts = []
        if isinstance(desc, str):
            texts = [desc]
        elif isinstance(desc, dict):
            texts = [v for v in desc.values() if isinstance(v, str)]
        title = ent.title_text.strip().lower()
        for t in texts:
            m = pat.match(t.strip())
            if not m:
                continue
            tail = m.group(2).strip().lower()
            same = title and (tail == title or tail in title or title in tail)
            yield Finding(
                code="CRS403",
                path=ent.yaml.rel,
                message=(
                    f"description автогенерирован из title: {t[:80]!r}"
                    + ("" if same else " (шаблон «Урок: …»)")
                ),
                suggestion="course fix --rules CRS403 (очистить поле)",
            )
            break


@rule("CRS404", WARN, fixable=False, title="content.md больше limits.*_max_kb")
def crs404(ctx):
    limits = {}
    adoc = ctx.course.arcanum_yaml
    if adoc.exists and not adoc.error and isinstance(adoc.data.get("limits"), dict):
        limits = adoc.data["limits"]
    default = {"lesson": 120, "module": 40, "homework": 60}
    for ent, rel in _entity_content_files(ctx):
        cap = limits.get(f"{ent.kind}_max_kb", default.get(ent.kind, 120))
        size_kb = ctx.course.abs(rel).stat().st_size / 1024
        if size_kb <= cap:
            continue
        level = ERROR if size_kb > 2 * cap else WARN
        yield Finding(
            code="CRS404",
            path=rel,
            level=level,
            message=f"{size_kb:.0f} КБ > лимита {cap} КБ для {ent.kind}",
        )


@rule("CRS405", WARN, fixable=False, title="content.md меньше 3 КБ при status >= review")
def crs405(ctx):
    for ent, rel in _entity_content_files(ctx):
        if ent.status not in REVIEW_STATUSES:
            continue
        size_kb = ctx.course.abs(rel).stat().st_size / 1024
        if size_kb < 3:
            yield Finding(
                code="CRS405",
                path=rel,
                message=f"{size_kb:.1f} КБ при status: {ent.status} — вероятно, не дописано",
            )
