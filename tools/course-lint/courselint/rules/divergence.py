"""CRS910 — два представления одной сущности разошлись.

В §D кода для этого нет (CRS903 проверяет только «сгенерированный блок ≠
выходу генератора»). Между тем это ровно та ошибка, которая уже произошла в
extrasensory: правки по внешнему ревью легли в легаси `content.md`, а в
публикуемый `contents/ru.md` не попали, хотя README объявляет `content.md`
неисточником. См. SPEC-NOTES.md.
"""

from __future__ import annotations

from ..divergence import compare, git_last_commit
from ..registry import ERROR, WARN, Finding, rule

MIN_UNITS = 3  # не судим по слишком коротким файлам


@rule(
    "CRS910",
    ERROR,
    fixable=False,
    title="два представления одной сущности (content.md и contents/<lang>.md) разошлись",
)
def crs910(ctx):
    course = ctx.course
    for ent in course.entities():
        files = course.content_files(ent)
        single = [f for f in files if f.endswith("/content.md")]
        split = [f for f in files if "/contents/" in f]
        if not single or not split:
            continue
        legacy_rel = single[0]
        legacy_text = course.read_text(legacy_rel)
        for pub_rel in split:
            lang = pub_rel.rsplit("/", 1)[1][:-3]
            if lang not in ("ru", "en"):
                continue
            pub_text = course.read_text(pub_rel)
            div = compare(legacy_text, pub_text, lang=lang)
            if div.total < MIN_UNITS:
                continue
            if not div.only_left and not div.only_right:
                continue

            drift = (len(div.only_left) + len(div.only_right)) / max(div.total, 1)
            if not div.only_left and drift < 0.2:
                # в публикуемом файле только добавления — это нормальный ход работы
                continue
            d_legacy = git_last_commit(course.root, legacy_rel)
            d_pub = git_last_commit(course.root, pub_rel)
            legacy_newer = bool(d_legacy and d_pub and d_legacy > d_pub)
            newer = ""
            if d_legacy and d_pub:
                mark = " ← правлен позже" if legacy_newer else ""
                newer = (
                    f"; последний коммит: {legacy_rel.rsplit('/', 1)[1]} {d_legacy}{mark}, "
                    f"contents/{lang}.md {d_pub}"
                )
            # error — когда в неисточнике есть то, чего нет в публикуемом файле
            level = ERROR if div.only_left else WARN
            if div.only_left and legacy_newer:
                newer += " — правки, судя по датам, легли в неисточник"
            msg = (
                f"{lang}: представления разошлись — общих смысловых единиц {div.shared}, "
                f"только в {legacy_rel.rsplit('/', 1)[1]} {len(div.only_left)}, "
                f"только в contents/{lang}.md {len(div.only_right)} "
                f"(дрейф {drift:.0%}){newer}"
            )
            examples = [f"только в content.md: {t}" for t in div.only_left[:2]] + [
                f"только в contents/{lang}.md: {t}" for t in div.only_right[:2]
            ]
            yield Finding(
                code="CRS910",
                path=pub_rel,
                level=level,
                message=msg,
                suggestion=(
                    "выбрать единственный источник (§A.2: один content.md на сущность) "
                    "и перенести потерянные правки; до миграции — синхронизировать вручную"
                ),
                related=examples + [legacy_rel],
            )
