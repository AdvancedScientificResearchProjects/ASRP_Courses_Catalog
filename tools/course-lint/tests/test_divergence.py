"""CRS910: два представления одного урока разошлись (реальный кейс extrasensory)."""

from __future__ import annotations

from courselint.divergence import compare, content_units
from courselint.engine import Options, run

LESSON_DIR = "modules/01-intro/lessons/01-first"

BILINGUAL = """# Lesson 1 / Урок 1 — Third Caste / Третья каста

**Module / Модуль:** 2 — Картина мира · **Source Material / Источник материала:** VIDEO-004

## Navigation / Навигация

| Link / Ссылка | Target / Куда ведет |
| --- | --- |
| Course / Курс | [README](../../../../README.md) |

## What You Will Learn / Чему вы научитесь

Узнавать третью касту по её главному признаку — лидерству и готовности брать
ответственность за других людей в своей группе.

Понимать переход со второй касты в третью как социальную смерть: слом старой
личности и полный разрыв прежних социальных связей.

## Правка по внешнему ревью

Эта формулировка добавлена по внешнему ревью и живёт только в легаси-файле
content.md, в публикуемый contents/ru.md она не попала.
"""

PUBLISHED_RU = """# Третья каста

**Модуль:** 2 — Картина мира · **Источник материала:** VIDEO-004

## Навигация

| Ссылка | Куда ведет |
| --- | --- |
| Курс | [README](../../../../../README.md) |

## Чему вы научитесь

Узнавать третью касту по её главному признаку — лидерству и готовности брать
ответственность за других людей в своей группе.

Понимать переход со второй касты в третью как социальную смерть: слом старой
личности и полный разрыв прежних социальных связей.
"""


def write_two_representations(course, ru_text):
    d = course / LESSON_DIR
    (d / "content.md").write_text(BILINGUAL, encoding="utf-8")
    (d / "contents").mkdir(exist_ok=True)
    (d / "contents" / "ru.md").write_text(ru_text, encoding="utf-8")


def test_units_ignore_service_blocks_and_bilingual_pairing():
    """Единицы двуязычного и моноязычного файла должны совпадать по RU-смыслу."""
    a = content_units(BILINGUAL, "ru")
    b = content_units(PUBLISHED_RU, "ru")
    assert a and b
    # навигационная таблица и шапка не должны попасть в единицы
    assert not any("куда ведет" in k for k in a)
    assert not any("readme" in k for k in a)
    shared = set(a) & set(b)
    assert len(shared) >= 2, (list(a), list(b))


def test_identical_content_is_not_a_divergence(minimal):
    write_two_representations(minimal, PUBLISHED_RU)
    div = compare(BILINGUAL, PUBLISHED_RU, "ru")
    assert div.shared >= 2
    # расхождение есть ровно одно — правка, оставшаяся в легаси-файле
    assert len(div.only_left) == 1
    assert "внешнему ревью" in div.only_left[0]
    assert div.only_right == []


def test_crs910_fires_when_edit_stays_in_legacy_file(minimal):
    write_two_representations(minimal, PUBLISHED_RU)
    res = run(minimal, Options(select=["CRS910"]))
    hits = [rf for rf in res.findings if rf.code == "CRS910"]
    assert len(hits) == 1
    hit = hits[0]
    assert hit.level == "error"
    assert hit.finding.path.endswith("contents/ru.md")
    assert "только в content.md 1" in hit.finding.message
    assert any("внешнему ревью" in r for r in hit.finding.related)
    assert res.exit_code() == 1


def test_crs910_silent_when_representations_agree(minimal):
    in_sync = PUBLISHED_RU + (
        "\n## Правка по внешнему ревью\n\nЭта формулировка добавлена по внешнему ревью и живёт "
        "только в легаси-файле content.md, в публикуемый contents/ru.md она не попала.\n"
    )
    write_two_representations(minimal, in_sync)
    res = run(minimal, Options(select=["CRS910"]))
    assert [rf.finding.message for rf in res.findings] == []


def test_crs910_needs_two_representations(minimal):
    """Один content.md — сравнивать нечего, правило молчит."""
    res = run(minimal, Options(select=["CRS910"]))
    assert not res.findings
