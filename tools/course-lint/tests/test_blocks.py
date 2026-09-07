"""Служебные блоки: три легаси-конвенции, маркеры, идемпотентность (§E)."""

from __future__ import annotations

from courselint.blocks import (
    canonical_blocks,
    detect_legacy_blocks,
    normalize,
    strip_canonical_blocks,
    top_level_blocks,
    wrap_legacy_blocks,
)

EMBEDDED = """# MCU Map / Карта MCU

<!--NAV-TOP-->
📚 [Курс](../../README.md) › [Модуль 01](../README.md) › Урок 01

**На странице / On this page:** [Overview / Обзор](#overview--обзор) · [CPU](#cpu)
<!--/NAV-TOP-->

## Overview / Обзор

Тело урока, которое обязано выжить любую нормализацию. Body text must survive.

<!--NAV-BOT-->
---
[PREV](../01/content.md) · [NEXT](../03/content.md)
<!--/NAV-BOT-->
"""

UAP_LECTURE = """# How to Read Propulsion Patents / Как читать патенты

## Navigation / Навигация

[Lectures](README.md) · [Patent Studio](../knowledge/patent-studio.md) · [Sources](../sources/README.md)

## Visual Scheme / Визуальная схема

Содержательный абзац лекции, который должен остаться на месте после strip.
"""

EXTRASENSORY = """# Третья каста

**Модуль:** 2 — Картина мира · **Юнит:** M2-U4
**Источник материала:** Касты, ч.IV (VIDEO-004)

---

## Навигация

| Ссылка | Куда ведет |
| --- | --- |
| Курс | [README](../../README.md) |
| Предыдущий | [03-reinkarnatsiya](../03-reinkarnatsiya/contents/ru.md) |

## Чему вы научитесь

Содержательный текст урока про третью касту и социальную смерть.

*Первоисточник: `knowledge/transcripts/01_kasty_I.txt`, ~0–20 мин.*
"""

FENCED = """# Заголовок

```markdown
<!--NAV-TOP-->
[fake](x.md) · [nav](y.md)
<!--/NAV-TOP-->
<!-- arcanum:nav:start -->
<!-- arcanum:nav:end -->
```

Настоящий текст документа.
"""


def names(text):
    return sorted({lb.name for lb in detect_legacy_blocks(text)})


def test_block_ranges_come_from_open_token():
    """Многострочный абзац и GFM-таблица должны иметь полный диапазон строк."""
    text = "# H\n\nстрока один\nстрока два\nстрока три\n\n| a | b |\n| --- | --- |\n| 1 | 2 |\n| 3 | 4 |\n"
    blocks = {b.type: (b.start, b.end) for b in top_level_blocks(text)}
    assert blocks["paragraph"] == (2, 5)
    assert blocks["table"][1] - blocks["table"][0] == 4


def test_embedded_convention():
    # inline-оглавление лежит ВНУТРИ <!--NAV-TOP-->, поэтому наружу выходит
    # один блок nav: перекрывающиеся блоки нельзя обернуть маркерами корректно
    assert names(EMBEDDED) == ["footer", "nav"]
    got = {(lb.name, lb.convention) for lb in detect_legacy_blocks(EMBEDDED)}
    assert any("NAV-TOP" in c for n, c in got if n == "nav")
    assert any("NAV-BOT" in c for n, c in got if n == "footer")


def test_standalone_second_toc_is_detected():
    """17 файлов embedded имеют второе оглавление вне NAV-TOP (§0.3)."""
    text = (
        "# Заголовок / Title\n\n**На странице / On this page:** "
        "[Overview](#overview) · [CPU](#cpu)\n\n## Overview\n\nТекст урока здесь.\n"
    )
    got = detect_legacy_blocks(text)
    assert [lb.name for lb in got] == ["toc"]
    assert "На странице" in got[0].convention


def test_uap_conventions():
    assert "nav" in names(UAP_LECTURE)
    labs = "# LAB-05 Audit\n\n[Labs](README.md) · [Wallace](../patents.md)\n\n## Goal\n\nТекст лабы.\n"
    assert "nav" in names(labs)


def test_extrasensory_convention():
    assert names(EXTRASENSORY) == ["footer", "meta", "nav"]
    convs = {lb.name: lb.convention for lb in detect_legacy_blocks(EXTRASENSORY)}
    assert "таблица" in convs["nav"]
    assert "шапка" in convs["meta"]


def test_code_fence_is_not_scanned():
    assert detect_legacy_blocks(FENCED) == []
    assert canonical_blocks(FENCED) == ([], [])


def test_wrap_produces_canonical_markers_and_survives_content():
    wrapped, legacy = wrap_legacy_blocks(EMBEDDED)
    assert legacy
    blocks, problems = canonical_blocks(wrapped)
    assert not problems
    assert sorted(b.name for b in blocks) == ["footer", "nav"]
    assert "<!--NAV-TOP-->" not in wrapped and "<!--/NAV-BOT-->" not in wrapped
    stripped = strip_canonical_blocks(wrapped)
    assert "Тело урока" in stripped
    assert "## Overview" in stripped
    assert "NEXT" not in stripped and "На странице" not in stripped


def test_wrap_is_idempotent():
    once, _ = wrap_legacy_blocks(EXTRASENSORY)
    twice, again = wrap_legacy_blocks(once)
    assert again == []
    assert once == twice


def test_normalize_is_idempotent_on_all_three_conventions():
    """§E.1 п.4 / CRS906: build(build(x)) == build(x)."""
    for text in (EMBEDDED, UAP_LECTURE, EXTRASENSORY, FENCED):
        once = normalize(text)
        assert normalize(once) == once
        assert normalize(normalize(once)) == once


def test_normalize_keeps_author_text():
    out = normalize(EXTRASENSORY)
    assert "третью касту" in out
    assert "Навигация" not in out
    assert "Первоисточник" not in out
    assert "# Третья каста" in out


def test_marker_pairing_problems():
    broken = "# H\n\n<!-- arcanum:nav:start -->\nx\n\n<!-- arcanum:toc:end -->\n"
    _blocks, problems = canonical_blocks(broken)
    assert any("закрывает arcanum:nav" in p for p in problems)
    assert any("не закрыт" in p for p in problems)

    orphan = "# H\n\n<!-- arcanum:toc:end -->\n"
    _b2, problems2 = canonical_blocks(orphan)
    assert any("без парного start" in p for p in problems2)

    nested = (
        "# H\n\n<!-- arcanum:nav:start -->\n<!-- arcanum:nav:start -->\n"
        "<!-- arcanum:nav:end -->\n<!-- arcanum:nav:end -->\n"
    )
    _b, problems = canonical_blocks(nested)
    assert any("вложенный" in p for p in problems)

    unknown = "# H\n\n<!-- arcanum:sidebar:start -->\n<!-- arcanum:sidebar:end -->\n"
    _b, problems = canonical_blocks(unknown)
    assert any("неизвестное имя блока" in p for p in problems)


def test_platform_only_is_unwrapped_not_stripped():
    text = (
        "# H\n\n<!-- arcanum:platform-only:start -->\nтолько для платформы\n"
        "<!-- arcanum:platform-only:end -->\n\n<!-- arcanum:nav:start -->\n"
        "[a](b.md) · [c](d.md)\n<!-- arcanum:nav:end -->\n"
    )
    out = strip_canonical_blocks(text)
    assert "только для платформы" in out
    assert "arcanum:platform-only" not in out
    assert "[a](b.md)" not in out
