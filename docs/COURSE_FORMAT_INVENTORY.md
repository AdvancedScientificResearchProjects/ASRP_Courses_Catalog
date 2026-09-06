# Инвентаризация трёх курсов ASRP — факты и цифры

Замер: 2026-09-06, по коммитам, на которых закреплены submodules в `asrp.courses-hub`.
Фактура для [COURSE_FORMAT_SPEC.md](COURSE_FORMAT_SPEC.md).

## 0. Общая структура

| | embedded-systems | uap-reverse-engineering | extrasensory |
|---|---|---|---|
| .md файлов (без .git) | 130 | 97 | 273 |
| Модулей (`modules/NN-*`) | 15 | 6 | 7 |
| Уроков (`lessons/NN-*/content.md`) | 52 | 12 | 24 |
| `module.yaml` | 15 | 6 | 7 |
| `lesson.yaml` | **29 из 52** | 12 из 12 | 24 из 24 |
| Размер уроков content.md (min/avg/max, байт) | 50 357 / 97 374 / 155 888 | 9 060 / 9 656 / 10 667 | 12 363 / 18 335 / 43 368 |
| Слои вне modules/ | `lectures/ labs/ assignments/ exams/ projects/ readings/ sources/ templates/` — все содержат только README.md | `lectures/` 8 лекций, `labs/` 16 лаб + матрица, `sources/primary/` 4 файла | нет; только `knowledge/` |
| SUMMARY.md / book.toml (mdBook) | есть | нет | нет |
| SYLLABUS.md / COURSE_CALENDAR.md | есть | есть | нет |
| CONTRIBUTING/SECURITY/SUPPORT, .github/ISSUE_TEMPLATE | есть | нет | нет |
| Сабмодули (gitlink, пустые) | knowledge/arcanum12th-documents, knowledge/asrp.media-documents, clis/arcanum12th-cli | те же + knowledge/uap-reverse-engineering-study | knowledge/asrp-knowledge/{arcanum12th-documents, asrp.media-documents}, clis/arcanum12th-cli — **другой путь** |

---

## 1. Front-matter

**YAML front-matter отсутствует во всех ~500 md-файлах (0/130, 0/97, 0/273).** Все файлы начинаются с `# `. Метаданные — в sidecar-YAML.

### 1.1 Ключи `lesson.yaml` (частота)

| ключ | embedded (29) | uap (12) | extrasensory (24) |
|---|---|---|---|
| type, title, status, source_path, slug, index | 29 | 12 | 24 |
| id | 27 | 12 | 24 |
| module_id | 27 | 12 | 24 |
| remote_id | 29 (все заполнены) | 12 (все **пустые**) | 22 |
| active | 29 | 12 | 23 |
| description | 29 | 12 | **0** |

Отклонения:
- embedded: 2 lesson.yaml без `id`/`module_id` — `modules/13-assembly-machine-code-microarchitecture/lessons/{01,02}-*/lesson.yaml`. 23 урока (модули 06–12) **вообще без lesson.yaml**.
- extrasensory: без `remote_id` — `01-vstuplenie/lessons/00-predanie-*`, `02-kasty-*/lessons/03-reinkarnatsiya-*`; без `active` — `04-probuzhdenie-*/lessons/05-energetika-fiksatsii-4-1`.
- `status: draft` — все 85 yaml. `source_path`: 78 × `content.md`, 7 × `README.md` (все module.yaml extrasensory).

### 1.2 Ключи `module.yaml`

| ключ | embedded (15) | uap (6) | extrasensory (7) |
|---|---|---|---|
| title, remote_id, index, id, description | 15 | 6 | 7 |
| type, status, source_path, slug, active, course_id, lessons[] | **7** (модули 01–05, 14, 15) | 6 | 7 |
| thread_id | 7 | 6 | 0 |
| weeks[], outputs[] | **7** (модули 06–13, другая схема) | 0 | 0 |
| формат `id` | UUID (7) / **slug-строка** `id: 06-qnx-deep-case` (8) | UUID | UUID |
| course_id | UUID | `pending-platform-course-id` | UUID |

### 1.3 Примеры

Полная схема (embedded, module 01):
```yaml
type: module
id: badce48f-7fa2-5581-b49a-7214e6bf6243
remote_id: 6791905b-b628-418f-960d-909f1f147bc4
course_id: 17e056bb-420e-48f0-8163-1d6f0ad31a7e
index: 1
title: MCU, память и toolchain
description: 'Модуль курса: MCU, память и toolchain'
source_path: content.md
status: draft
active: true
thread_id: null
lessons:
- id: 7018abb5-3db9-5a52-a39c-b9f9c1564c7e
  index: 1
  path: lessons/01-karta-mcu-cpu-memory-map-interrupts-peripherals/content.md
  slug: 01-karta-mcu-cpu-memory-map-interrupts-peripherals
slug: 01-mcu-architecture-toolchain
```

Легаси-схема (embedded, `modules/06-qnx-deep-case/module.yaml`, аналогично 07–13):
```yaml
id: 06-qnx-deep-case
title: QNX Deep Case / Глубокий кейс QNX
description: 'Модуль курса: QNX Deep Case / Глубокий кейс QNX'
index: 6
weeks:
- 7
outputs:
- QNX architecture memo
- trace analysis
remote_id: 24eb1056-1547-4c35-b464-4fe9f2ab209a
```

lesson.yaml extrasensory (без description, title только RU):
```yaml
type: lesson
id: d87f7575-37c5-51c4-84c2-3a8945cc6d6b
remote_id: 3fc08e26-5967-4737-8e96-0b7164de8354
module_id: 0fe67125-6cd0-506c-9042-e95f6fbfd25d
index: 1
title: 'Кто такой «экстрасенс»: разные мозги, мифы и честная граница'
source_path: content.md
status: draft
active: true
slug: 01-chto-takoe-ekstrasens
```

Другие YAML: `knowledge/deep-research/sources.yaml` (все 3 курса; `meta:` + `sources[]` с id `DRS-NNN`, дублирующие поля `use`/`use_in_course`, `caution`/`cautions`), `knowledge/research/areas/*/metadata.yaml` (extrasensory, 8 шт.).

### 1.4 Псевдо-метаданные в теле (extrasensory)

24/24 уроков начинаются с bold-строк:
```
**Module / Модуль:** 3 — Фундамент экстрасенсорики · **Unit / Юнит:** M3-U1
**Source Material / Источник материала:** Основы экстрасенсорики, ч.1 (VIDEO-012)
**Context Pack / Контекст-пак:** PACK-M3-FOUNDATION
```
(`Module`: 24, `Source Material`: 23, `Context Pack`: 22, иногда `· **Key Claim:** CLAIM-007`). В embedded/uap таких строк нет.

---

## 2. Служебные блоки в теле

| Паттерн | embedded | uap | extrasensory | Комментарий |
|---|---|---|---|---|
| `<!--NAV-TOP-->…<!--/NAV-TOP-->` | **52/52 уроков** | 0 | 0 | единственные HTML-комментарии во всех репо |
| `<!--NAV-BOT-->…<!--/NAV-BOT-->` | 52/52 | 0 | 0 | |
| Дублирующий список `**On this page / На этой странице:**` | 17/52 (плюс inline в NAV-TOP у всех 52) | 0 | 0 | 31 файл с anchor-списками всего |
| `## Navigation / Навигация` | 0 | 12/12 уроков + 9/9 лекций | 24/24 уроков (таблицей) | uap-лабы: 15/18 — breadcrumb на 3-й строке без заголовка |
| `## Visual Navigation / Визуальная навигация` (mermaid) | 0 | 12/12 | 0 | не навигация — схема урока |
| Стрелки `←→⬅➡` | 61 файл | 12 (только в mermaid) | 14 | |
| `<details><summary>` | 52 файла, **645 блоков** | 0 | 0 | «Глубже / Deeper», ответы к тестам |
| Бейджи shields.io | 1 (README, 4 бейджа) | 0 | 0 | |
| Emoji в заголовках `## 🎯 …` | 35 файлов | 0 | 2 | якоря вида `#-overview--обзор` |
| `---` в последних 6 строках | 69 | 2 | 26 | |
| `## Sources / Источники` | 57 файлов (50/52 уроков) | 24 | 55 | |
| `> [!NOTE]`, wikilinks `[[…]]`, `:::` | 0 | 0 | 0 | `[[…]]` только внутри mermaid |
| Footnotes `[^x]` | 0 | 0 | 4 урока | |
| ` ```mermaid ` | 71 файл | 62 | 27 | |
| Boilerplate «Русский основной текст ниже сохраняет авторскую лекционную подачу…» | – | – | 19/24 | |
| Дисклеймер `> ⚠️ Это авторская система развития восприятия…` | – | – | 15/24 | |
| Футер-курсив `*Первоисточник (сырой транскрипт): …*` | – | – | почти все | |
| Футер-блоки `**Our works / Наши работы (ASRP)**`, `**Scientific venue**`, `**UAP humor anchor**` | 14 / 9 / 11 уроков | – | – | |
| Файлы с >1 H1 | 5 уроков | 0 | **7/7 module README** | |

### 2.1 Дословные примеры

embedded (`modules/08-open-rtos-platforms/lessons/01-freertos-.../content.md`, строки 3–7):
```
<!--NAV-TOP-->
📚 [Курс / Course](../../../../README.md) › [Модуль 08 / Module 08](../../README.md) › Урок 01 / Lesson 01

**На странице / On this page:** [Overview / Обзор](#overview-обзор) · [🧩 Scheduler, tasks and stacks / Планировщик, задачи и стеки](#-scheduler-tasks-and-stacks-планировщик-задачи-и-стеки) …
<!--/NAV-TOP-->
```
хвост:
```
<!--NAV-BOT-->
---
⟵ [T-Kernel Portability / Переносимость T-Kernel](../../../07-tron-tkernel-deep-case/lessons/02-…/content.md) · 🏠 [Модуль / Module](../../README.md) · 📖 [Курс / Course](../../../../README.md) · [Zephyr, NuttX, RTEMS …](../02-…/content.md) ⟶
<!--/NAV-BOT-->
```
Первый урок модуля: `⟵ _начало / start_ · 🏠 [Модуль / Module](../../README.md) · …`.

Module README embedded (`modules/03-peripherals-drivers/README.md`, весь файл 925 байт): `> [📖 Курс / Course home](../../README.md)` → таблица `| # | Урок / Lesson | ▶ |` → `## Карта модуля / Module map` mermaid → `---` → строка prev/next.

extrasensory (`modules/02-kasty-i-evolyutsiya-soznaniya/lessons/02-kasty-kak-stadii-evolyutsii/content.md`, строки 1–17):
```
# Lesson 2 / Урок 2 — Castes as Stages of Consciousness Evolution / Касты как стадии эволюции сознания

**Module / Модуль:** 2 — Картина мира: касты и эволюция сознания · **Unit / Юнит:** M2-U2
**Source Material / Источник материала:** Касты II–III (VIDEO-002, VIDEO-003)
**Context Pack / Контекст-пак:** PACK-M2-WORLDVIEW · **Key Claim / Ключевое положение:** CLAIM-007

---

## Navigation / Навигация

| Link / Ссылка | Target / Куда ведет |
| --- | --- |
| Course / Курс | [README](../../../../README.md) |
| Modules / Модули | [modules/README.md](../../../README.md) |
| Current Module / Текущий модуль | [Castes and Evolution … ](../../README.md) |
| Previous / Предыдущий | [Gaia Hypothesis … ](../01-gipoteza-gei/content.md) |
| Next / Следующий | [Reincarnation … ](../03-reinkarnatsiya-i-soyuzniki/content.md) |
```
Хвост extrasensory:
```
---

> Научный контекст: связь сна, гидратации, дыхания и оксигенации с устойчивостью внимания — …

*Первоисточник (сырой транскрипт): `knowledge/transcripts/06_kasty_VI.txt` (Касты VI). Контекст-пак: `PACK-M4-AWAKENING`. Карточка практики: `knowledge/practices/PRACTICE-004-…`*
```
uap лекция (`lectures/03-inertial-reactionless-drive-claims.md`, строки 1–5):
```
# Inertial and Reactionless Drive Claims / Инерционные и безопорные движители

## Navigation / Навигация

[Lectures / Лекции](README.md) · [Subsystem Hypotheses](../modules/04-…/content.md) · [LAB-02](…
```
uap лаба (`labs/LAB-01-high-voltage-capacitor.md`, строка 3, без заголовка):
```
[Labs / Лаборатории](README.md) · [LAB-03 Musha/Honda](LAB-03-dynamical-biefeld-brown-musha-honda.md) · [Patent Corpus](../knowledge/e…
```

### 2.2 Канонический скелет H2 в уроках (частота)

| embedded (52) | uap (12) | extrasensory (24) |
|---|---|---|
| Overview / Обзор 51 · Sources 50 · Safety 49 · Summary 47 · Capstone lab 40 · Test / Тест 34 (+Checkpoint 10) · Cheat-sheet ~25 · DRAKON ~12 | English Brief 12 · Visual Navigation 12 · What and Why 12 · Analysis 12 · Practice 12 · Safety 12 · Summary 12 — **жёстко одинаково** | Navigation 24 · Takeaways / Итоги 24 · English Overview 21 (+Abstract 2) · What You Will Learn 21 · Lesson Frame 16 · остальные H2 уникальные |

---

## 3. Именование и нумерация

| Слой | embedded | uap | extrasensory |
|---|---|---|---|
| Модуль | `modules/NN-kebab-en/` (01–15, без дыр) | `modules/NN-kebab-en/` (01–06) | `modules/NN-kebab-translit-ru/` (01–07) |
| Урок | `lessons/NN-kebab-translit-ru-с-en/content.md` | `lessons/NN-…/content.md` | `lessons/NN-translit-ru/content.md` |
| README vs content в каталоге модуля | различаются во всех 13 парах (README — nav-index 0.9–4 КБ, content — описание) | различаются во всех 6 | **README = content побайтно в 3 из 7** (03, 04, 06) |
| Лекции | `lectures/README.md` (только индекс) | `lectures/NN-kebab.md` (01–08) | — |
| Лабы | `labs/README.md` | **`labs/LAB-NN-kebab.md`** — иной префикс, чем у лекций | — |
| Прочее | `.asrp/commands/command - platform - publish plan.md` (пробелы в именах, все 3 курса) | `knowledge/case-studies/*.md` | `knowledge/videos/VIDEO-NNN-slug/`, `knowledge/transcripts/NN_kasty_ROMAN.txt` (snake_case!), `research/areas/NN-slug/papers/SRC-NNN_…`, `PACK-M1-…`, `PRACTICE-004-…`, `CLAIM-NNN`, `DRS-NNN`, `REF-NNN` |

Дыры/дубли:
- extrasensory `modules/01-vstuplenie/lessons/` нумеруется с **`00-`** (`00-predanie-proiskhozhdeniya-magii`, index=1; `01-vstuplenie` index=2) — префикс ≠ index.
- extrasensory `modules/02-kasty-i-evolyutsiya-soznaniya/lessons/`: **два `03-`** — `03-reinkarnatsiya-i-soyuzniki` (index 3) и `03-tretya-kasta` (index 4).
- embedded: уроков на модуль 2 / 8 / 5 / 10 / 7; в module.yaml 06–13 `lessons[]` отсутствует.
- H1 уроков: embedded `# EN / RU`, extrasensory `# Lesson N / Урок N — EN / RU`, uap `# EN / RU` — все три строят название через ` / `.

---

## 4. Язык

Эвристика: доля кириллицы среди букв (без code-fence и URL); ru > 0.8, en < 0.2, иначе mixed.

| | ru | en | mixed | файлов с заголовками `EN / RU` | всего таких заголовков |
|---|---|---|---|---|---|
| embedded | 1 | 30 | **98 (75 %)** | 120/130 | 2 354 |
| uap | 12 | 4 | **81 (84 %)** | 90/97 | 562 |
| extrasensory | 36 | 18 | **219 (80 %)** | 151/273 | 1 203 |

Практически весь корпус — принудительно двуязычный «EN / RU» построчно. Пики: `embedded/modules/08-open-rtos-platforms/lessons/04-posix-realtime-profili-pse51-54/content.md` — 55 из 68 заголовков двуязычные; `extrasensory/knowledge/course-design/minor-arcana-lecture-track.md` — 23/23.

**Но режимы двуязычия разные:** embedded — параллельные EN/RU абзацы; uap-уроки — RU-тело + `## English Brief`; extrasensory — RU-тело + `## English Overview` + boilerplate. Автоматический сплиттер корректно работает только на первом.

---

## 5. Ссылки

| | локальные | внешние | якоря `#` | в пустые сабмодули | битые локальные | ссылки на картинки | файлов изображений |
|---|---|---|---|---|---|---|---|
| embedded | 1 313 | 355 | 1 187 | 68 | **6** | 0 | 0 |
| uap | 248 | 0* | 0 | 0 | 0 | 0 | 0 |
| extrasensory | 1 243 | 31 | 0 | 283 | 0 | 0 | 0 |

\* uap: внешние URL записаны как `<https://…>`/голый текст, не как `[..](..)`.

Все 6 «битых» — плейсхолдеры в шаблоне стандарта:
```
embedded-systems/.asrp/enhanced-standard.md -> ../../../../README.md
embedded-systems/.asrp/enhanced-standard.md -> ../../README.md
embedded-systems/.asrp/enhanced-standard.md -> ../<prev>/content.md
embedded-systems/.asrp/enhanced-standard.md -> ../<next>/content.md
```
Условно-битые: 68 (embedded) + 283 (extrasensory) ведут внутрь невыкачанных сабмодулей — при экспорте без них 404. **Изображений нет ни одного**: вся графика — mermaid (160 файлов).

---

## 6. Оглавления vs реальность

**embedded SUMMARY.md** (mdBook, `book.toml src="."`): 68 ссылок, 0 битых, покрывает все 15 модулей и 52/52 урока.
Не перечислены в SUMMARY (29 из 97 «учебных» md): `CONTRIBUTING.md, COURSE_CALENDAR.md, SECURITY.md, SUPPORT.md, SYLLABUS.md, SUMMARY.md, docs/REPOSITORY_STANDARD_AUDIT_EN_RU.md, templates/lab-report-template.md, modules/README.md, {assignments,exams,labs,lectures,projects,readings,sources}/README.md` и **все 13 `modules/NN/content.md`** (в SUMMARY идёт README.md, а `source_path` в module.yaml указывает на content.md — расхождение источника). `knowledge/` (21 md) в SUMMARY не входит.

**SYLLABUS.md** (embedded и uap): не содержат ни одной ссылки на файлы и не перечисляют модули. embedded SYLLABUS декларирует «16 weeks, 24 graded labs, 4 problem sets, midterm, final oral exam» — при этом `labs/`, `exams/`, `assignments/` содержат только README. uap SYLLABUS: «14 weeks»; заголовок курса в нём ≠ title в course.yaml.

`modules/README.md` во всех трёх курсах перечисляет ровно столько модулей, сколько на диске (15/6/7).

---

## 7. Заглушки

- md < 200 байт: **0** во всех курсах. 200–1000 байт — 5: `embedded/modules/{01,03}/README.md` (891, 925), `extrasensory/knowledge/documents/denis-drafts/{analysis,raw}/README.md` (277, 422), `extrasensory/knowledge/research/areas/01-remote-viewing-stargate/private-only/nature/README.md` (791).
- TODO/TBD/FIXME в md: embedded — 4 строки `// TODO:` в коде задания (`modules/10-…/lessons/01-shiny-can-…/content.md:74,165,260,377` — намеренные учебные пропуски); uap — 0 в md; extrasensory — 0. «будет добавлено / в разработке / coming soon» — 0.
- Пустые разделы: embedded 3 (ложные — `#` внутри code-fence), uap 0, extrasensory 21 в 16 файлах — из них 14 это двойной H1 `# Module N / Модуль N` в `modules/*/{README,content}.md`, плюс `knowledge/course-design/bilingual-md-visual-style-guide.md` (3 шаблонных пустых H2) и `knowledge/COURSE_STRUCTURE.md`.
- Структурные заглушки embedded: 8 директорий (`assignments, exams, labs, lectures, projects, readings, sources, templates`) содержат по одному README/шаблону.
- Пустые платформенные поля: `remote_id` пуст в 19 yaml (все 18 uap + 1 extrasensory); `course_id: pending-platform-course-id` во всех 6 uap module.yaml и в course.yaml/arcanum.yaml uap.

---

## 8. Вес репозиториев

| | worktree | .git pack | .gitignore | LFS |
|---|---|---|---|---|
| embedded | 6.0M (modules 5.2M, knowledge 476K, .asrp 100K) | 7.3M | 12 правил | нет |
| uap | 3.3M (**sources 2.4M** = `HAL5-Dec2018-Talk-AntiGravity.pdf`; modules 268K, knowledge 248K, labs 168K) | 3.1M | 10 правил | нет |
| extrasensory | **454M** (knowledge 453M, modules 660K) | **452M** (pack 282.8 MiB) | 1 правило (`.arcanum/`) | `.gitattributes` — 1 файл |

Файлы по расширениям: embedded 130 md / 47 yaml / 4 yml / 2 tsv / 1 txt / 1 toml; uap 97 md / 21 yaml / 2 tsv / 1 pdf / 1 html / 1 txt; extrasensory 273 md / **94 tsv / 78 pdf** / 42 yaml / 16 txt / 4 html / 3 py / 1 zip. `.DS_Store` — 2 (extrasensory).

**Что раздувает extrasensory:** 78 PDF = **447 МБ** (98.5 % объёма), все в `knowledge/research/areas/`:
```
449M  knowledge/research/areas
248M    06-esp-zener-ganzfeld        (private-only 185M)
126M    08-historical-psychical-research
 44M    01-remote-viewing-stargate
 11M    03-pear-rng-psychokinesis
  8M    04-police-psychics
```
Топ файлов:
```
162.4M  areas/06-esp-zener-ganzfeld/private-only/books/SRC-003_rhine-extra-sensory-perception-dli-scan.pdf   (в LFS)
 44.4M  areas/08-…/papers/SRC-150_richet-1923-thirty-years-psychical-research-book/…pdf                     (обычный git)
 22.7M  areas/06-…/private-only/books/SRC-004_rhine-1937-new-frontiers-of-the-mind-dli-scan.pdf
 21.4M  areas/06-…/papers/SRC-149_sinclair-1930-mental-radio-book/…pdf
 21.2M  areas/08-…/papers/SRC-151_gurney-myers-podmore-1918-phantasms-of-the-living-abridged/…pdf
 19.0M  areas/08-…/papers/SRC-155_spr-proceedings-1905/…pdf
 18.8M  areas/06-…/papers/SRC-147_rhine-1934-extra-sensory-perception-book/…pdf
 18.0M  areas/06-…/papers/SRC-148_rhine-1937-new-frontiers-of-the-mind-book/…pdf
 15.6M  areas/08-…/papers/SRC-152_barrett-1911-psychical-research-book/…pdf
 14.1M  areas/08-…/papers/SRC-154_spr-proceedings-vol4-1887/…pdf
 10.5M  areas/01-…/papers/SRC-013_CIA-RDP96-00791R000200180006-4_air-evaluation-remote-viewing/…pdf
  9.7M  areas/01-…/papers/SRC-014_…hyman-evaluation/…pdf
  8.3M  areas/01-…/papers/SRC-098_…perceptual-augmentation-techniques-part-two/…pdf
  7.6M  areas/08-…/papers/SRC-153_thomas-1905-thought-transference-book/…pdf
  5.3M  areas/03-…/papers/SRC-115_jahn-1982-persistent-paradox-procieee/…pdf
  4.6M  areas/01-…/papers/SRC-135_puthoff-targ-1976-perceptual-channel-procieee-ciacopy/…pdf
  4.2M  areas/08-…/private-only/books/SRC-159_kardec-1861-2011-the-mediums-book.pdf
  2.5M  areas/06-…/papers/SRC-122_bem-honorton-1994-does-psi-exist-psychbull/…pdf
  2.4M  uap-reverse-engineering/sources/primary/HAL5-Dec2018-Talk-AntiGravity.pdf
  2.2M  areas/01-…/papers/SRC-015_…utts-assessment/…pdf
```
В LFS — только 1 файл (162 МБ); остальные ~285 МБ PDF лежат прямо в git-истории (крупнейшие блобы в pack: 44.4M, 22.7M, 21.4M, 21.2M, 19.0M, 18.8M, 18.0M, 15.6M). Плюс `knowledge/research/intake/manual-download-2026-06-24/raw-cia-reading-room-pages.zip` 681 КБ, `knowledge/transcripts/` 1.4 МБ txt, `knowledge/documents/` 584 КБ, `knowledge/media/` 500 КБ. Директории `private-only/` (6 шт., 197 МБ суммарно) содержат материалы с ограничениями на распространение.

---

## 9. course.yaml / arcanum.yaml

`arcanum.yaml` — одинаковая схема во всех трёх:
```yaml
schema_version: 1
course_id: <UUID | pending-platform-course-id>
default_language: ru
content_root: modules
state_dir: .arcanum
platform_dir: platform/arcanum
mode: non-destructive
```

`course.yaml`:

| поле | embedded | uap | extrasensory |
|---|---|---|---|
| type | course | course | course |
| id | `17e056bb-420e-48f0-8163-1d6f0ad31a7e` | **`pending-platform-course-id`** | `563a5377-6652-4c40-887c-90fba98c9c37` |
| remote_id | пусто | пусто | пусто |
| slug | embedded-systems-programming-course | uap-reverse-engineering-course | extrasensory-course |
| title | RU only, 37 симв. | EN / RU через ` / `, 190 симв. | RU only, **~430 симв.** |
| description | EN / RU, ~900 симв. | EN / RU, ~700 симв. | RU only, 1 предложение |
| default_language | ru | ru | ru |
| content_root | modules | modules | modules |
| status | draft | draft | draft |
| active | true | true | true |
| level | `MIT_advanced_undergraduate_to_graduate` | **нет** | **нет** |
| evidence_posture | `source_first_vendor_docs_standards_and_reproducible_labs` | **нет** | **нет** |

`embedded-systems/book.toml`: `title = "Embedded Systems Programming / Программирование встроенных систем"`, `language = "ru"`, `src = "."`, preprocessor mdbook-mermaid.

**Названия курса расходятся между `course.yaml` / `book.toml` / `SYLLABUS.md` / `.asrp/context.md`** — у uap это три разные формулировки title.
