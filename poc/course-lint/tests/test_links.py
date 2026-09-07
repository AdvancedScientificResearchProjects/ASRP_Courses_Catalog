"""CRS2xx: ссылки и якоря, включая алгоритм слагификации GitHub."""

from __future__ import annotations

from courselint.anchors import Slugger, anchors, headings, links, slugify
from courselint.engine import Options, run

LESSON = "modules/01-intro/lessons/01-first/content.md"


def by_code(res, code):
    return [rf for rf in res.findings if rf.code == code]


def test_slugify_matches_github_algorithm():
    # слэш и амперсанд удаляются, но пробелы вокруг них остаются -> двойной дефис
    assert slugify("Overview / Обзор") == "overview--обзор"
    assert slugify("CPU core & execution model") == "cpu-core--execution-model"
    # эмодзи удаляется, ведущий пробел превращается в дефис
    assert slugify("🧠 CPU core / Ядро CPU") == "-cpu-core--ядро-cpu"
    # инлайн-код и bold снимаются до слагификации
    assert slugify("Why `volatile` matters") == "why-volatile-matters"
    # подчёркивание и дефис сохраняются, точки и запятые удаляются
    assert slugify("A_b-c, d.e") == "a_b-c-de"


def test_duplicate_headings_get_numeric_suffixes():
    s = Slugger()
    assert [s.slug("Итог"), s.slug("Итог"), s.slug("Итог")] == ["итог", "итог-1", "итог-2"]
    text = "# T\n\n## Итог\n\nx\n\n## Итог\n\ny\n"
    assert anchors(text) == {"t", "итог", "итог-1"}


def test_headings_and_links_extraction():
    text = "# H1\n\n## **Bold** heading / Заголовок\n\nтекст [ссылка](a.md#frag) и ![](img.png)\n"
    hs = headings(text)
    assert [h.level for h in hs] == [1, 2]
    assert hs[1].anchor == "bold-heading--заголовок"
    ls = links(text)
    assert [(l.href, l.text, l.is_image) for l in ls] == [
        ("a.md#frag", "ссылка", False),
        ("img.png", "", True),
    ]


def test_explicit_html_anchor_counts():
    assert "manual" in anchors('# T\n\n<a name="manual"></a>\n\n## Раздел\n')


def test_crs202_catches_the_embedded_anchor_drift(minimal):
    """Ровно кейс §0.3: `#overview-обзор` против настоящего `#overview--обзор`."""
    p = minimal / LESSON
    p.write_text(
        "# Урок / Lesson\n\n**На странице:** [Overview / Обзор](#overview-обзор)\n\n"
        "## Overview / Обзор\n\nДостаточно длинный текст урока для остальных правил.\n",
        encoding="utf-8",
    )
    res = run(minimal, Options(select=["CRS202"]))
    hits = by_code(res, "CRS202")
    assert len(hits) == 1
    assert "#overview-обзор" in hits[0].finding.message
    assert hits[0].finding.suggestion == "похожий якорь: #overview--обзор"
    assert hits[0].fixable


def test_crs202_accepts_correct_anchor(minimal):
    p = minimal / LESSON
    p.write_text(
        "# Урок\n\n[Обзор](#overview--обзор)\n\n## Overview / Обзор\n\nТекст урока подлиннее.\n",
        encoding="utf-8",
    )
    assert not by_code(run(minimal, Options(select=["CRS202"])), "CRS202")


def test_crs201_broken_link_and_single_candidate_hint(minimal):
    p = minimal / LESSON
    p.write_text(
        "# Урок\n\n[нет такого](../../missing/content.md)\n"
        "[не та глубина](../README.md)\n"
        "[внешняя](https://example.com/x)\n"
        "[почта](mailto:info@asrp.tech)\n",
        encoding="utf-8",
    )
    hits = by_code(run(minimal, Options(select=["CRS201"])), "CRS201")
    msgs = " ".join(h.finding.message for h in hits)
    assert "missing/content.md" in msgs
    assert "https://example.com" not in msgs and "mailto" not in msgs


def test_directory_link_resolves_to_readme(minimal):
    (minimal / "modules/01-intro/lessons/01-first/content.md").write_text(
        "# Урок\n\n[курс](../../../../)\n[модуль](../../)\n", encoding="utf-8"
    )
    # README.md есть в корне курса, но нет в modules/01-intro
    hits = by_code(run(minimal, Options(select=["CRS201"])), "CRS201")
    msgs = " ".join(h.finding.message for h in hits)
    assert "modules/01-intro/README.md" in msgs
    assert "course README" not in msgs


def test_crs205_absolute_links(minimal):
    (minimal / LESSON).write_text(
        "# Урок\n\n[абс](/modules/01-intro/content.md)\n[file](file:///tmp/x.md)\n",
        encoding="utf-8",
    )
    assert len(by_code(run(minimal, Options(select=["CRS205"])), "CRS205")) == 2


def test_crs207_link_into_service_dirs(minimal):
    (minimal / ".asrp").mkdir()
    (minimal / ".asrp/notes.md").write_text("# n\n", encoding="utf-8")
    (minimal / LESSON).write_text(
        "# Урок\n\n[заметки агентам](../../../../.asrp/notes.md)\n", encoding="utf-8"
    )
    hits = by_code(run(minimal, Options(select=["CRS207"])), "CRS207")
    assert len(hits) == 1 and ".asrp/notes.md" in hits[0].finding.message


def test_crs204_submodule_awareness(minimal):
    (minimal / ".gitmodules").write_text(
        '[submodule "clis/arcanum12th-cli"]\n\tpath = clis/arcanum12th-cli\n\turl = git@x:y.git\n',
        encoding="utf-8",
    )
    (minimal / "clis/arcanum12th-cli").mkdir(parents=True)  # пустой = не инициализирован
    (minimal / LESSON).write_text(
        "# Урок\n\n[cli](../../../../clis/arcanum12th-cli/README.md)\n"
        "[cli-2](../../../../clis/arcanum12th-cli/docs/x.md)\n",
        encoding="utf-8",
    )
    res = run(minimal, Options(select=["CRS201", "CRS204"]))
    assert not by_code(res, "CRS201"), "ссылки в submodule не должны быть CRS201"
    hits = by_code(res, "CRS204")
    assert len(hits) == 1 and "2 ссылок" in hits[0].finding.message
    assert hits[0].level == "warn"

    strict = run(minimal, Options(select=["CRS204"], require_submodules=True))
    assert by_code(strict, "CRS204")[0].level == "error"


def test_crs707_image_without_alt(minimal):
    (minimal / LESSON).write_text(
        "# Урок\n\n![](assets/a.png)\n![есть alt](assets/b.png)\n", encoding="utf-8"
    )
    hits = by_code(run(minimal, Options(select=["CRS707"])), "CRS707")
    assert len(hits) == 1 and "a.png" in hits[0].finding.message
