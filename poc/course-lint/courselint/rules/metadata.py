"""CRS307 / CRS308 / CRS920 — расхождения заявленных метаданных с фактом.

В трёх реальных курсах число модулей и уроков по-разному заявлено в README-
бейджах, в тексте корневых документов, в `SUMMARY.md` и в `module.yaml.lessons[]`
— и ни одно из этих чисел не сверяется ни с чем.
"""

from __future__ import annotations

import re

from ..model import ROOT_DOCS
from ..registry import ERROR, WARN, Finding, rule

BADGE_RE = re.compile(r"img\.shields\.io/badge/([^/)\s]+)")

#: «15 модулей», «52 lessons», «Модулей: 15», «modules: 15», «**15** уроков»
COUNT_PATTERNS = (
    re.compile(
        r"(?<![\w.])(\*{0,2})(\d{1,3})\1\s*[–—-]?\s*"
        r"(модул\w*|уро\w*|lesson\w*|module\w*|лекц\w*|lecture\w*|лаб\w*|lab\w*)",
        re.IGNORECASE,
    ),
    # только «Модулей: 15» / «modules — 15»; НЕ «LAB-01» (это идентификатор,
    # а не заявленное количество), поэтому одиночный дефис здесь не разделитель
    re.compile(
        r"(модул\w*|уро\w*|lesson\w*|module\w*|лекц\w*|lecture\w*|лаб\w*|lab\w*)"
        r"\s*(?::|—|–)\s*(\*{0,2})(\d{1,3})\2(?![\w.])",
        re.IGNORECASE,
    ),
)

#: «2 lectures per week» — это темп, а не заявленное количество
RATE_RE = re.compile(
    r"(?:per|each)\s+(?:week|day|module|модул|lesson|уро)|/\s*(?:week|модул|module)"
    r"|в неделю|каждую неделю|на модуль|в модуле|weekly",
    re.IGNORECASE,
)

MODULE_WORDS = ("модул", "module")
LESSON_WORDS = ("уро", "lesson")
LECTURE_WORDS = ("лекц", "lecture")
LAB_WORDS = ("лаб", "lab")


def _kind_of(word: str) -> str | None:
    w = word.lower()
    for pref in MODULE_WORDS:
        if w.startswith(pref):
            return "modules"
    for pref in LESSON_WORDS:
        if w.startswith(pref):
            return "lessons"
    for pref in LECTURE_WORDS:
        if w.startswith(pref):
            return "lectures"
    for pref in LAB_WORDS:
        if w.startswith(pref):
            return "labs"
    return None


#: §C.3 — плоские документы называются NN-slug.md / LAB-NN-slug.md и т.п.
_CONFORMING_RE = re.compile(r"^(?:(?:LAB|A|EXAM|P|R)-)?\d{2,3}-", re.IGNORECASE)


def _conforming(course, kind: str) -> int:
    """Считаем только документы, названные по конвенции: `article-…​.md` в
    `labs/` — не лаба, и в счёт «16 Labs» попадать не должен."""
    return sum(
        1
        for d in course.flat_docs
        if d.kind == kind and _CONFORMING_RE.match(d.rel.rsplit("/", 1)[1])
    )


def _actual(course) -> dict[str, int]:
    return {
        "modules": len(course.modules),
        "lessons": len(course.lessons()),
        "lectures": _conforming(course, "lecture"),
        "labs": _conforming(course, "lab"),
    }


@rule("CRS307", WARN, fixable=True, title="в module.yaml остался lessons[]")
def crs307(ctx):
    for m in ctx.course.modules:
        lessons = m.data.get("lessons")
        if not isinstance(lessons, list):
            continue
        actual = [l for l in m.children if l.kind == "lesson"]
        extra = ""
        if len(lessons) != len(actual):
            extra = f"; заявлено {len(lessons)}, на диске {len(actual)}"
        else:
            declared_slugs = [str(x.get("slug")) for x in lessons if isinstance(x, dict)]
            disk_slugs = [l.dir_name for l in actual]
            if declared_slugs and sorted(declared_slugs) != sorted(disk_slugs):
                extra = (
                    f"; списки разошлись: только в yaml "
                    f"{sorted(set(declared_slugs) - set(disk_slugs))}, "
                    f"только на диске {sorted(set(disk_slugs) - set(declared_slugs))}"
                )
        yield Finding(
            code="CRS307",
            path=m.yaml.rel,
            level=ERROR if extra else WARN,
            message=(
                f"module.yaml.lessons[] — третье место правды о порядке уроков "
                f"(§A.2 п.3){extra}"
            ),
            suggestion="course fix --rules CRS307 (удалить lessons[])",
        )


@rule("CRS308", WARN, fixable=True, title="бейджи README с захардкоженными числами устарели")
def crs308(ctx):
    actual = _actual(ctx.course)
    for rel in ("README.md",) + tuple(f"{m.dir_rel}/README.md" for m in ctx.course.modules):
        text = ctx.course.read_text(rel)
        if not text:
            continue
        for m in BADGE_RE.finditer(text):
            label = m.group(1)
            parts = label.split("-")
            if len(parts) < 2:
                continue
            name, value = parts[0], parts[1]
            if not value.isdigit():
                continue
            kind = _kind_of(name)
            if kind is None or kind not in actual:
                continue
            if int(value) != actual[kind]:
                yield Finding(
                    code="CRS308",
                    path=rel,
                    line=text.count("\n", 0, m.start()) + 1,
                    message=(
                        f"бейдж «{name}-{value}» не совпадает с фактом: "
                        f"{kind} на диске {actual[kind]}"
                    ),
                    suggestion="course nav (перегенерация блока arcanum:badges)",
                )


@rule(
    "CRS920",
    WARN,
    fixable=False,
    title="заявленное в документах число модулей/уроков не совпадает с фактическим",
)
def crs920(ctx):
    course = ctx.course
    actual = _actual(course)
    docs = list(ROOT_DOCS) + ["modules/README.md"]
    seen: set[tuple[str, str, int]] = set()
    for rel in docs:
        text = course.read_text(rel)
        if not text:
            continue
        for pat in COUNT_PATTERNS:
            for m in pat.finditer(text):
                groups = m.groups()
                if groups[2] and groups[2].isdigit():  # второй шаблон: слово, обёртка, число
                    word, value = groups[0], int(groups[2])
                else:
                    word, value = groups[2], int(groups[1])
                kind = _kind_of(word)
                if kind is None or kind not in actual:
                    continue
                if value == actual[kind] or value == 0:
                    continue
                raw_num = groups[2] if (groups[2] and groups[2].isdigit()) else groups[1]
                if raw_num.startswith("0"):
                    continue  # «01» — нумерация, а не количество
                if RATE_RE.search(text[m.end() : m.end() + 40]):
                    continue
                key = (rel, kind, value)
                if key in seen:
                    continue
                seen.add(key)
                line = text.count("\n", 0, m.start()) + 1
                yield Finding(
                    code="CRS920",
                    path=rel,
                    line=line,
                    message=(
                        f"заявлено «{m.group(0).strip()}», фактически {kind}: {actual[kind]}"
                    ),
                    suggestion="числа должны генерироваться (§E.1 п.3), а не писаться руками",
                )

    # SUMMARY.md (mdBook) — четвёртое место, где живёт число уроков
    summary = course.read_text("SUMMARY.md")
    if summary:
        from ..anchors import links as _links

        refs = {
            l.href.split("#")[0]
            for l in _links(summary)
            if "/lessons/" in l.href and l.href.endswith(".md")
        }
        if refs and len(refs) != actual["lessons"]:
            yield Finding(
                code="CRS920",
                path="SUMMARY.md",
                line=1,
                message=(
                    f"SUMMARY.md перечисляет {len(refs)} уроков, на диске "
                    f"{actual['lessons']}"
                ),
                suggestion="course toc --mdbook (SUMMARY.md — генерируемый файл, §A.3)",
            )
