# Перепись структурных конвенций контентных курсов

Дата: 2026-09-07. Автор переписи: агент Claude (info@asrp.tech).

Это инвентарь, не критика. Курсы: extrasensory, embedded-systems, uap-reverse-engineering, lucid-dreams, tarot.
Критика — в отдельном документе, не повторяется здесь.

Параллельно другой агент пишет docs/census/scaffold-courses.md (курсы-заготовки) — не пересекаемся.

## Краткий вывод

не проверено — будет заполнено в конце.

## 1. Раскладка каталогов

не проверено

## 2. Полная схема полей YAML (course/module/lesson/arcanum)

не проверено

## 3. Front-matter в content.md

не проверено

## 4. Двуязычные режимы

не проверено

## 5. Служебные блоки (навигация, оглавление, футер, провенанс)

Проверено на уровне `content.md` (уроки и модули) во всех пяти курсах. Важное уточнение к вводным данным задачи: заявленная тройка конвенций («NAV-TOP у embedded, `## Navigation` у uap, таблица у extrasensory») описывает **разные корпуса внутри курсов**, а не пять несовместимых курсовых конвенций как таковых — внутри `modules/` картина другая, см. ниже.

### extrasensory

- Форма навигации в lesson `content.md`: markdown-таблица `| Ссылка | Куда ведет |` под заголовком `## Navigation / Навигация` (двуязычная, EN/RU в одной ячейке). Пример (`extrasensory/modules/01-vstuplenie/lessons/00-predanie-proiskhozhdeniya-magii/content.md:9-16`):
  ```
  ## Navigation / Навигация

  | Link / Ссылка | Target / Куда ведет |
  | --- | --- |
  | Course / Курс | [README](../../../../README.md) |
  ```
  Присутствует в 24 из 85 `content.md` (в основном lesson-уровень; module-уровень часто без неё). HTML-комментарий `<!--NAV-TOP-->` тоже встречается (16 файлов) — то есть **обе** формы сосуществуют внутри одного курса, это не единая конвенция даже локально.
- Оглавление: список уроков в `modules/README.md` (корневой индекс) и в `modules/<N>/README.md` (по модулю), не в `content.md`.
- Футер: не унифицирован, конец урока обычно смысловой (итог/сводка), не служебный блок.
- Провенанс: да — `**Source Material / Источник материала:**` и `**Evidence Frame / Рамка доказательности:**` строки в шапке урока (см. пример выше), ссылки на `knowledge/transcripts/...`.
- **Важная находка**: `modules/README.md` прямо документирует переходное состояние — `extrasensory/modules/README.md:1-9`:
  > «Each module contains `module.yaml`, a module `README.md`, and lesson folders with `lesson.yaml` and authoritative `contents/ru.md` + `contents/en.md` files. A root `content.md` may remain as a legacy audit snapshot only.»
  То есть корневой `content.md` в extrasensory официально объявлен legacy-артефактом, а не рабочим форматом; авторитетны `contents/ru.md` и `contents/en.md`. Оба набора при этом физически присутствуют одновременно (см. §4).

### embedded-systems

- Форма навигации: HTML-комментарий `<!--NAV-TOP-->…<!--/NAV-TOP-->` в 52 из 117 `content.md` (все lesson-уровня), содержит хлебные крошки и мини-TOC на месте. Пример (`embedded-systems/modules/01-mcu-architecture-toolchain/lessons/01-.../content.md:1-3`):
  ```
  <!--NAV-TOP-->
  📚 [Курс / Course](../../../../README.md) › [Модуль 01 / Module 01](../../README.md) › Урок 01 / Lesson 01
  ...
  <!--/NAV-TOP-->
  ```
- Оглавление: мини-TOC вшит в тот же `<!--NAV-TOP-->` блок (список якорей `#anchor` через ` · `), плюс отдельно `modules/<N>/README.md` со списком уроков.
- Футер: не унифицирован явным маркером; таблица навигации (`| Link`) встречается всего в 2 файлах — редкое исключение, не основная конвенция.
- Провенанс: неявный, через блок `## Checkpoint / Тест` и ссылки на источники в тексте, отдельного маркера нет.

### uap-reverse-engineering

- На lesson-уровне (`modules/*/lessons/*/content.md`, 14 файлов) — **та же форма `<!--NAV-TOP-->`, что и в embedded**, а не `## Navigation` как предполагалось в задаче. Пример (`uap-reverse-engineering/modules/01-evidence-safety-frame/lessons/01-.../content.md:1-4`):
  ```
  <!--NAV-TOP-->
  [← Course](../../README.md) · [Module 01](../README.md) · [Lesson 01](./lesson.yaml) · [Next →](.../content.md)

  **Mini-TOC:** What & why · The four layers · ...
  ```
- На module-уровне (`modules/*/content.md`, 6 файлов) — навигации нет вообще, только `## Purpose / Цель` и содержательные разделы.
- Заголовок `## Navigation` в этом курсе реально существует, но **не в `modules/`**, а в `lectures/` — отдельном корпусе вне модульной структуры (`uap-reverse-engineering/lectures/*.md`, 9 файлов, включая `lectures/README.md`). Т.е. расхождение навигационной конвенции — не межкурсовое, а внутрикурсовое, между `modules/` (NAV-TOP) и `lectures/` (`## Navigation`).
- Провенанс: ссылки на `knowledge/engineering/patents/patent-corpus.md#...` и мини-протоколы (например, в `labs/`, где встречаются mermaid-диаграммы) — своя, третья конвенция, используемая только в `labs/`.

### lucid-dreams

- Навигация в lesson `content.md` (все 7 файлов) — **та же форма, что и у extrasensory**: заголовок `## Navigation / Навигация` + markdown-таблица `| Link / Ссылка | Target / Куда ведет |`, сразу после шапки урока. Пример (`lucid-dreams/modules/01-vvedenie-i-bezopasnost/lessons/01-chto-takoe-osoznannyy-son/content.md:1-15`):
  ```
  # Lesson 1 / Урок 1 — Что такое осознанный сон

  **Module / Модуль:** 1 — Введение и безопасность
  **Status / Статус:** draft

  ---

  ## Navigation / Навигация

  | Link / Ссылка | Target / Куда ведет |
  | --- | --- |
  | Course / Курс | [README](../../../../README.md) |
  | Modules / Модули | [modules/README.md](../../../README.md) |
  | Current Module / Текущий модуль | [Введение и безопасность](../../README.md) |
  | Next / Следующий | [Дневник снов и намерение](../02-dnevnik-snov-i-namerenie/content.md) |
  ```
  На module-уровне (`modules/<N>/content.md`) такого блока нет — только `# Заголовок` и содержательный текст, как у tarot.
- Оглавление: `modules/<N>/README.md`, двуязычная шапка `# Module 1 / Модуль 1 — ...`, список уроков markdown-таблицей `| # | Lesson / Урок | Focus / Фокус |`.
- Футер: устойчивый паттерн — раздел `## Итог урока` в конце content.md, содержательное резюме, не служебный.
- Провенанс/safety: раздел `## Безопасность` со ссылкой на отдельный файл, например `[SAFETY](../../../../knowledge/practices/SAFETY-sleep-practices.md)` — провенанс-подобный блок про безопасность практики, не про источники.

### tarot

- Навигация в `content.md` — **отсутствует полностью**, ни в одной из проверенных форм (NAV-TOP, `## Navigation`, таблица). Урок начинается сразу с `# Заголовок` и одноязычного русского текста.
- Оглавление: только в `modules/<N>/README.md` (список уроков), заголовок курса моноязычный русский (в отличие от lucid-dreams, где шапка модуля двуязычная `Module 1 / Модуль 1`).
- Футер: устойчивый паттерн `## Итог` в конце content.md.
- Провенанс/safety: раздел `## Безопасность` со ссылкой, например `[Безопасность](../../../../knowledge/safety/tarot-course-safety.md)`; также внутритекстовые сноски вида `[REF-002]`, `[REF-006]` — маркер провенанса на уровне утверждений, отдельная от remaining четырёх курсов конвенция (в extrasensory/embedded провенанс — в шапке урока, здесь — инлайн-сноски по тексту).

### Вывод по разделу 5

Реальных навигационных конвенций на уровне lesson `content.md` — **три**, не пять, и группировка иная, чем предполагалось в задаче:
1. `<!--NAV-TOP-->` HTML-комментарий с хлебными крошками/мини-TOC — embedded (52/117 файлов) и uap на lesson-уровне (14/14); также встречается в extrasensory (16/85, соседствует с табличной формой).
2. `## Navigation / Навигация` + markdown-таблица — extrasensory (24/85) и **lucid-dreams (7/7, все уроки)** — то есть lucid-dreams структурно ближе к extrasensory, чем к соседнему tarot.
3. Полное отсутствие навигации в content.md — tarot (0/15) и module-уровень уap/lucid-dreams (навигация только в README.md модуля).

Заголовок `## Navigation` вне модулей (в `uap-reverse-engineering/lectures/`) — отдельная, третья форма внутри одного курса uap, не связанная с конвенцией уроков. Оглавление во всех пяти курсах устроено одинаково — на уровне `modules/<N>/README.md` (список уроков таблицей или списком), не внутри content.md. Safety/provenance-блок `## Безопасность` в конце урока — общий паттерн lucid-dreams и tarot; у extrasensory/embedded вместо него — шапка урока с Source Material/Evidence Frame.

## 6. Схема имён каталогов

не проверено

## 7. Крупные бинарники и LFS

не проверено

## 8. lucid-dreams / tarot vs каркас курсов-заготовок

не проверено

## Сводная таблица «конвенция x курс»

не проверено

## Что это значит для единого стандарта

не проверено
