# Единый формат курсов ASRP + линтер + пайплайн нормализации

> ## ⚠️ ЧЕРНОВИК, НЕ ПРИНЯТЫЙ СТАНДАРТ
>
> Этот документ — **предложение**, а не действующий стандарт. Строить на нём инструменты
> и мигрировать курсы **нельзя** до решения владельца портфеля.
>
> **Разделы, отменённые замечаниями владельца** (см.
> [OWNER_NOTES_RECONCILIATION.md](OWNER_NOTES_RECONCILIATION.md)):
>
> | Раздел | Что не так | Пункт замечаний |
> |---|---|---|
> | §C, контракт front-matter | Front-matter нет ни в одном из 398 `content.md` портфеля; принят обратный принцип «каждый контент имеет свой YAML» | N-3, N-11 |
> | Всё про режим `bilingual` | Режим решено не чинить, а удалить; единственный разрешённый — `separate_files` | N-1 |
> | Таксономия артефактов | Спека молчит про лабы/экзамены/лекции/проекты, а этих сущностей не должно быть: только урок и домашнее задание (уровня урока и уровня модуля) | N-9 |
>
> **Нерешённая развилка, от которой зависит нужность всего документа:** репозиторий
> становится arcanum12th-native с автоматической выгрузкой, либо GitHub остаётся площадкой
> для написания, а выгрузка и редактирование идут руками на платформе (N-10). Во втором
> случае стандарт нужен в минимальном виде — только чтобы не утекало закрытое.
>
> **Фактические предпосылки, оказавшиеся неверными** (см. [census/](census/)):
> «три несовместимые конвенции навигации» — фактически две плюс отсутствие; «стандарта нет» —
> базовые 10–12 ключей YAML совпадают на 100 % по всем курсам и всем четырём уровням,
> реально расходятся только `content_mode` / `content_type` / `strip_navigation`.
>
> **POC по этому документу:** [../poc/course-lint/](../poc/course-lint/) — карантин,
> не инструмент. Не подключать к CI и не использовать как гейт.

Спецификация подготовлена 2026-09-06 на основе разведки трёх выкачанных курсов
(`embedded-systems`, `uap-reverse-engineering`, `extrasensory`) и исходников
`arcanum12th-cli`. Фактура — в [COURSE_FORMAT_INVENTORY.md](COURSE_FORMAT_INVENTORY.md).

---

## 0. Что реально нашлось (факты, на которых построен дизайн)

### 0.1 course.yaml / arcanum.yaml в трёх курсах

| Поле | embedded-systems | uap-reverse-engineering | extrasensory | Вывод |
|---|---|---|---|---|
| `type: course` | да | да | да | общее |
| `id` | uuid4 | **`pending-platform-course-id`** (не UUID) | uuid4 | ad-hoc плейсхолдер вместо `null` |
| `remote_id` | пусто | пусто | пусто | всегда пусто → поле мёртвое (ID платформы лежит в `id`) |
| `slug` | `embedded-systems-programming-course` | `uap-reverse-engineering-course` | `extrasensory-course` | суффикс `-course` = имя репо, не slug курса |
| `title` | RU, 37 симв. | **EN / RU в одной строке, 190 симв.** | **RU, 380 симв.** (по сути description) | нет ограничений длины и языковой структуры |
| `description` | EN / RU через « / » | EN / RU через « / » | RU | двуязычие «через слэш» в одной строке |
| `default_language`, `content_root`, `status`, `active` | ru / modules / draft / true | то же | то же | общее |
| `level`, `evidence_posture` | **есть** | нет | нет | явный ad-hoc |
| **arcanum.yaml** (7 ключей) | идентичен | идентичен | идентичен | `course_id`, `default_language`, `content_root` **дублируют** course.yaml; уникальны только `state_dir`, `platform_dir`, `mode`, `schema_version` |

### 0.2 module.yaml / lesson.yaml

- **embedded-systems: два поколения module.yaml.** 7 модулей — CourseKit-форма (`type/id(uuid)/course_id/slug/lessons[]/status/active/thread_id`), 8 модулей (06–13) — легаси: `id: 06-qnx-deep-case` (slug вместо UUID), `weeks: [7]`, `outputs: [...]`, без `type/slug/status/active`. 23 урока (модули 06–12) **без lesson.yaml**. Модули 14–15 без `content.md`.
- **extrasensory:** 7 модулей с `source_path: README.md` (контент модуля = README, при этом рядом `content.md` с почти тем же текстом — два источника). Урок `00-predanie-…` имеет `index: 1`, а `01-vstuplenie` — index 2 (префикс ≠ index). Два каталога с префиксом `03-` (index 3 и 4). Один урок без `active`, два без `remote_id`.
- `module.yaml.lessons[]` дублирует lesson.yaml — два места правды для порядка.
- `description` в lesson.yaml — автозаглушки: `'Урок: <title>'`.
- `status`: только `draft` (88) — `review/published` никто не использует.

### 0.3 Markdown-контент

- **YAML front-matter: 0 из ~500 md-файлов.** Все метаданные — в sidecar-YAML.
- **Навигация — три несовместимые конвенции:**
  - embedded: `<!--NAV-TOP-->…<!--/NAV-TOP-->` (52 файла) с крошками + inline-оглавлением, **плюс второе** bulleted-оглавление «On this page / На этой странице» (17 файлов) с якорями другого стиля (`#overview-обзор` vs `#overview--обзор`, один битый); `<!--NAV-BOT-->` футер с `⟵ … ⟶`.
  - uap: лекции — `## Navigation / Навигация` H2 + строка ссылок; лабы — строка ссылок сразу под H1 без заголовка; уроки — таблица навигации.
  - extrasensory: шапка `**Module / Модуль:** … **Source Material:** … **Context Pack:** …`, затем `## Navigation` таблицей, футер — курсивный абзац провенанса.
- **Язык — три разных двуязычных режима в одном формате `content.md`:** embedded/uap-lectures — строгие пары EN-абзац → RU-абзац; uap-lessons и extrasensory — RU-тело с блоком `## English Brief/Overview` (сплиттер на этом даст мусор — это уже признано в `docs/content-splitter-redesign-analysis.md` в ядре CLI).
- Заголовки: embedded H1→H2→H3, uap/extrasensory плоские H2. Module README extrasensory — **два H1**.
- Размер урока: embedded медиана **95 КБ** (50–156 КБ), uap ~9.6 КБ, extrasensory ~16 КБ.
- Ссылки: embedded — 68 ссылок внутрь невыкачанного submodule, extrasensory — 283. Линтер обязан быть submodule-aware.
- Картинок в уроках **нет** (0 `![]()`). Вся графика — mermaid (160 файлов).
- Бинарники: 79 PDF, в LFS **1** (162 МБ); остальные ~285 МБ — обычные git-блобы.
- README-бейджи с захардкоженными числами (`modules-15`, `lessons-52`); `lectures/README.md` embedded — заглушка с устаревшим счётчиком. `SUMMARY.md` (mdBook) есть только в embedded.

### 0.4 Инструменты

- **`arcanum12th-cli` есть и живой**: `arcanum12th-core/app/course-cli` (Python, ~7.1k строк). Во всех трёх курсах `clis/arcanum12th-cli/` — **пустой каталог** (nested submodule не инициализирован). Уже умеет: `init/pull/status`, `plan publish --local-structure`, `publish apply` с resume, `lint` (только утечки языков + `--style`), `content_mode: bilingual|single_language|platform_translated|separate_files`, `content_type: md|html`, `strip_navigation: true` (regex по `<!--NAV-*-->` и `## Navigation`), threads, homework. **Не умеет:** JSON-Schema-валидацию, проверку ссылок/якорей/ассетов, TOC/сироты, нумерацию, размеры, бинарники, структуру документа.
- **`course-kit`** (`arcanum12th-core/course-kit`): `coursekit new|validate`, 4 JSON Schema — но `validate.py` парсит YAML регексами по строкам, схемы **не применяются**. Дублирует контракт CLI.

---

## A. Каноническая схема курса

### A.1 Layout

```
<course-repo>/
├── course.yaml                 # учебная сущность (обяз.)
├── arcanum.yaml                # интеграция с платформой (обяз.)
├── README.md                   # обложка; TOC между маркерами генерируется
├── SYLLABUS.md                 # обяз. при course.yaml.kind: academic
├── CALENDAR.md                 # опц. (переименование COURSE_CALENDAR.md)
├── .arcanum/                   # локальный state CLI (в .gitignore)
├── .asrp/                      # контекст агентов
├── .github/workflows/course-ci.yml
├── modules/                    # ЕДИНСТВЕННЫЙ публикуемый на платформу слой
│   ├── README.md               # генерируемый индекс модулей
│   └── NN-<slug>/
│       ├── module.yaml
│       ├── content.md          # текст модуля — единственный source_path
│       ├── assets/
│       └── lessons/
│           └── NN-<slug>/
│               ├── lesson.yaml
│               ├── content.md            # или contents/en.md, contents/ru.md
│               ├── assets/
│               └── homework/             # опц., ≤1 на урок
├── threads/                    # опц.: потоки (cohorts)
├── tracks/                     # НЕ-платформенные плоские коллекции
│   ├── lectures/  NN-<slug>.md
│   ├── labs/      LAB-NN-<slug>.md
│   ├── assignments/ A-NN-<slug>.md
│   ├── exams/     EXAM-NN-<slug>.md
│   ├── projects/  P-NN-<slug>.md
│   └── readings/  README.md
├── knowledge/                  # база знаний (свой kb_lint)
│   └── media/                  # тяжёлые бинарники — только через LFS
├── templates/
└── dist/                       # выход `course build` (в .gitignore)
```

### A.2 Почему так

1. **`modules/` — единственный вход на платформу.** Платформа знает только Course → Module → Lesson → Homework (+Thread). Смешивать `lectures/` (uap) и `modules/` как два параллельных «курса» — источник битых индексов.
2. **Один `content.md` на сущность, `source_path` фиксирован.** `source_path: README.md` в extrasensory создаёт два источника правды. README модуля становится **генерируемым** индексом.
3. **Порядок — из имени каталога и `index`, не из `module.yaml.lessons[]`.** Список `lessons[]` удаляется: трижды дублирует то, что уже есть, и уже расходится.
4. **Идентичность — в sidecar-YAML, не во front-matter `content.md`.** CLI делает write-back `remote_id` после publish; во front-matter каждый publish менял бы авторский текст и ломал diff. Для плоских документов `tracks/*` и `knowledge/**` — inline front-matter (у них нет каталога).
5. **Ассеты рядом с уроком (`assets/`).** Единственный способ надёжно переписать пути при экспорте.
6. **Служебные блоки — генерируемые и размеченные** (см. E).
7. **CLI не вкладывается submodule-ом в каждый курс.** `clis/arcanum12th-cli` пустой во всех трёх репо. Вместо этого — `requirements-dev.txt` с пином `arcanum12th-cli==X.Y.Z`.

### A.3 Миграционная таблица

| Сейчас | embedded | uap | extrasensory | Канон / действие |
|---|---|---|---|---|
| `course.yaml` | `level`, `evidence_posture` ad-hoc | `id: pending-…` | title 380 симв. | схема B.1: `id: null`; `level` → `audience.level`; `evidence_posture` → `pedagogy.evidence_policy`; title ≤ 120, длинное — в `subtitle` |
| `arcanum.yaml` | 7 ключей | 7 | 7 | сократить до B.2 (без `course_id/default_language/content_root`) |
| `SUMMARY.md` + `book.toml` | есть | нет | нет | `SUMMARY.md` — генерируемый `course toc --mdbook`; линтер проверяет совпадение |
| `COURSE_CALENDAR.md` | есть | есть | нет | `CALENDAR.md`, front-matter `type: calendar` |
| `lectures/` | заглушка | 8 лекций | — | embedded: удалить; uap: → `tracks/lectures/` + front-matter |
| `labs/` | README | 16 лаб | — | → `tracks/labs/LAB-NN-slug.md`, `publish: homework` где привязано |
| `assignments/ exams/ projects/ readings/` | заглушки | README | — | → `tracks/<kind>/`; заглушки удалить (CRS402) |
| `sources/` | README | primary PDFs | — | → `knowledge/sources/` (PDF > 1 МБ → LFS) |
| легаси `module.yaml` (8 шт.) | `id=slug`, `weeks`, `outputs` | — | — | `course fix --ids`: `id` → uuid5; `weeks` → `schedule.weeks`; `outputs` → `outcomes` |
| 23 урока без `lesson.yaml` | есть | — | — | `course fix --scaffold-yaml` |
| `module.yaml.lessons[]` | 7 | 6 | 7 | удалить |
| `source_path: README.md` | — | — | 7 модулей | `content.md` единственный, README генерируется |
| каталог `00-` с index 1; два `03-` | — | — | да | `course fix --renumber` (git mv + обновление ссылок) |
| `<!--NAV-TOP/BOT-->` | 52 | — | — | → `<!-- arcanum:nav:start -->` (автофикс CRS901) |
| `## Navigation / Навигация` | — | лекции | уроки (таблица) | обернуть маркерами и перегенерировать |
| второе bulleted-оглавление | 17 файлов | — | — | удалить, оглавление одно — внутри `arcanum:toc` |
| шапка `**Module / Модуль:**…` | — | — | уроки | → `<!-- arcanum:meta … -->` / поля lesson.yaml |
| футер-провенанс курсивом | — | — | уроки | → `<!-- arcanum:repo-only:start -->…` |
| `clis/arcanum12th-cli` submodule | пустой | пустой | пустой | убрать из `.gitmodules`; `requirements-dev.txt` |
| ссылки в невыкачанный submodule | 68 | — | 283 | путь унифицировать; линтер — `warn` (CRS204) |
| PDF > 1 МБ не в LFS | — | 1 (2.4 МБ) | ~30 | `.gitattributes` + `git lfs migrate` (CRS701) |
| README-бейджи с числами | да | — | — | генерируются между `<!-- arcanum:badges -->` |

---

## B. JSON Schema

### B.0 Граница ответственности

| | `course.yaml` — **учебная сущность** | `arcanum.yaml` — **интеграция с платформой** |
|---|---|---|
| Кто читает | любой инструмент (mdBook, статический сайт, каталог хаба, LLM-агенты) | только `arcanum12th-cli` |
| Что внутри | что это за курс: id, slug, title/description по языкам, языки, аудитория, педагогика, треки, лицензия, авторы | *как* публиковать: версия схемы, языковой маппинг на platform language_id, режим контента, strip/transform-политика, пути state, лимиты |
| Меняется когда | меняется курс | меняется платформа или способ выгрузки |

Правило: если поле имеет смысл без платформы — оно в `course.yaml`. Если бессмысленно без API Arcanum12th (language_id, content_type html/md) — в `arcanum.yaml`.

### B.1 `course.schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://asrp.tech/schemas/course/v2/course.schema.json",
  "type": "object",
  "additionalProperties": false,
  "required": ["schema_version","type","id","slug","title","languages","default_language","status","kind"],
  "properties": {
    "schema_version": { "const": 2 },
    "type": { "const": "course" },
    "id": { "type": ["string","null"], "format": "uuid",
            "description": "Platform course UUID. null until it exists on the platform (never a placeholder string)." },
    "slug": { "type": "string", "pattern": "^[a-z0-9]+(?:-[a-z0-9]+)*$", "maxLength": 60,
              "description": "Stable course slug, no `-course` suffix." },
    "title":       { "$ref": "#/$defs/i18nShort" },
    "subtitle":    { "$ref": "#/$defs/i18nText" },
    "description": { "$ref": "#/$defs/i18nText" },
    "languages": { "type": "array", "minItems": 1, "uniqueItems": true, "items": { "$ref": "#/$defs/lang" } },
    "default_language": { "$ref": "#/$defs/lang" },
    "status": { "enum": ["draft","review","published","archived"] },
    "active": { "type": "boolean", "default": true },
    "kind": { "enum": ["academic","practice","workshop","reference"],
              "description": "Governs which optional files are required (SYLLABUS for academic)." },
    "audience": { "type": "object", "additionalProperties": false, "properties": {
      "level": { "enum": ["beginner","intermediate","advanced","graduate","mixed"] },
      "prerequisites": { "$ref": "#/$defs/i18nList" } } },
    "pedagogy": { "type": "object", "additionalProperties": false, "properties": {
      "outcomes": { "$ref": "#/$defs/i18nList" },
      "evidence_policy": { "enum": ["source_first","author_model","mixed"] },
      "safety_note": { "$ref": "#/$defs/i18nText" } } },
    "duration": { "type": "object", "additionalProperties": false, "properties": {
      "weeks": { "type": "integer", "minimum": 1 },
      "hours_per_week": { "type": "number", "minimum": 0 },
      "total_hours": { "type": "number", "minimum": 0 } } },
    "tracks": { "type": "array", "uniqueItems": true,
      "items": { "enum": ["lectures","labs","assignments","exams","projects","readings"] } },
    "authors": { "type": "array", "items": { "type": "object", "additionalProperties": false,
      "required": ["name"], "properties": {
        "name": { "type": "string" }, "role": { "type": "string" },
        "url": { "type": "string", "format": "uri" } } } },
    "license": { "type": "string" },
    "repository": { "type": "string", "format": "uri" },
    "tags": { "type": "array", "items": { "type": "string", "pattern": "^[a-z0-9-]+$" }, "uniqueItems": true }
  },
  "allOf": [
    { "if": { "properties": { "kind": { "const": "academic" } } }, "then": { "required": ["duration"] } },
    { "if": { "properties": { "status": { "const": "published" } } },
      "then": { "required": ["description","id"], "properties": { "id": { "type": "string" } } } }
  ],
  "$defs": {
    "lang": { "enum": ["ru","en","ua","es","de","fr","kz"] },
    "i18nShort": { "type": "object", "minProperties": 1,
      "propertyNames": { "$ref": "#/$defs/lang" },
      "additionalProperties": { "type": "string", "minLength": 1, "maxLength": 120 } },
    "i18nText": { "type": "object", "minProperties": 1,
      "propertyNames": { "$ref": "#/$defs/lang" },
      "additionalProperties": { "type": "string", "minLength": 1, "maxLength": 4000 } },
    "i18nList": { "type": "object", "minProperties": 1,
      "propertyNames": { "$ref": "#/$defs/lang" },
      "additionalProperties": { "type": "array", "items": { "type": "string" }, "minItems": 1 } }
  }
}
```

Пример (embedded-systems после миграции):

```yaml
schema_version: 2
type: course
id: 17e056bb-420e-48f0-8163-1d6f0ad31a7e
slug: embedded-systems-programming
title:
  ru: Программирование встроенных систем
  en: Embedded Systems Programming
description:
  ru: "Курс по программированию встроенных систем: MCU, C/C++, драйверы, RTOS…"
  en: "Course on embedded systems programming: MCU architecture, C/C++ correctness…"
languages: [en, ru]
default_language: ru
status: draft
kind: academic
audience: { level: mixed }
pedagogy: { evidence_policy: source_first }
duration: { weeks: 16, hours_per_week: 7 }
tracks: [labs, assignments, exams, projects]
```

### B.2 `arcanum.schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://asrp.tech/schemas/course/v2/arcanum.schema.json",
  "type": "object",
  "additionalProperties": false,
  "required": ["schema_version","content_mode","publish"],
  "properties": {
    "schema_version": { "const": 2 },
    "environment": { "enum": ["production","staging"], "default": "production",
                     "description": "Credentials are NEVER stored here." },
    "content_root": { "type": "string", "default": "modules", "pattern": "^[a-z0-9_-]+$" },
    "state_dir":    { "type": "string", "default": ".arcanum" },
    "dist_dir":     { "type": "string", "default": "dist/platform" },
    "content_mode": { "enum": ["bilingual","single_language","platform_translated","separate_files"] },
    "content_type": { "enum": ["md","html"], "default": "md" },
    "language_map": { "type": "object",
      "propertyNames": { "enum": ["ru","en","ua","es","de","fr","kz"] },
      "additionalProperties": { "type": "integer", "minimum": 1 } },
    "publish": { "type": "object", "additionalProperties": false, "required": ["mode"], "properties": {
      "mode": { "enum": ["non-destructive","sync"] },
      "min_status": { "enum": ["draft","review","published"], "default": "review" },
      "include_inactive": { "type": "boolean", "default": false },
      "write_back_remote_id": { "type": "boolean", "default": true } } },
    "transform": { "type": "object", "additionalProperties": false, "properties": {
      "strip_blocks": { "type": "array", "uniqueItems": true,
        "items": { "enum": ["nav","toc","footer","badges","repo-only","meta"] },
        "default": ["nav","toc","footer","badges","repo-only","meta"] },
      "legacy_nav_compat": { "type": "boolean", "default": false,
        "description": "Also strip <!--NAV-*--> and '## Navigation' (migration aid, emits CRS901)." },
      "heading_shift": { "type": "integer", "minimum": -1, "maximum": 1, "default": 0 },
      "drop_h1": { "type": "boolean", "default": true },
      "link_policy": { "type": "object", "additionalProperties": false, "properties": {
        "internal_lesson_links": { "enum": ["platform-url","text","drop"], "default": "platform-url" },
        "repo_only_links": { "enum": ["text","github-url","drop"], "default": "text" },
        "github_base": { "type": "string", "format": "uri" } } },
      "assets": { "type": "object", "additionalProperties": false, "properties": {
        "mode": { "enum": ["upload","inline-base64","github-raw"], "default": "upload" },
        "max_inline_kb": { "type": "integer", "default": 64 } } },
      "mermaid": { "enum": ["keep","svg","png"], "default": "keep" } } },
    "limits": { "type": "object", "additionalProperties": false, "properties": {
      "lesson_max_kb": { "type": "integer", "default": 120 },
      "module_max_kb": { "type": "integer", "default": 40 },
      "homework_max_kb": { "type": "integer", "default": 60 } } },
    "threads": { "type": "object", "additionalProperties": false,
                 "properties": { "enabled": { "type": "boolean", "default": false } } }
  }
}
```

Пример:

```yaml
schema_version: 2
environment: production
content_mode: bilingual
publish: { mode: non-destructive, min_status: review }
transform:
  legacy_nav_compat: true      # только на период миграции
  drop_h1: true
  link_policy: { internal_lesson_links: platform-url, repo_only_links: text }
limits: { lesson_max_kb: 160 }  # embedded: уроки 50–156 КБ
```

### B.3 `lesson.schema.json` (sidecar) — изменения к course-kit v1

```json
{
  "$id": "https://asrp.tech/schemas/course/v2/lesson.schema.json",
  "type": "object", "additionalProperties": false,
  "required": ["type","id","slug","index","title","status","lang"],
  "properties": {
    "type": { "const": "lesson" },
    "id": { "type": "string", "format": "uuid" },
    "remote_id": { "type": ["string","null"], "format": "uuid" },
    "module_id": { "type": "string", "format": "uuid" },
    "slug": { "type": "string", "pattern": "^[a-z0-9]+(?:-[a-z0-9]+)*$", "maxLength": 64,
              "description": "WITHOUT numeric prefix; directory = NN-<slug>" },
    "index": { "type": "integer", "minimum": 1 },
    "title": { "$ref": "course.schema.json#/$defs/i18nShort" },
    "description": { "$ref": "course.schema.json#/$defs/i18nText" },
    "status": { "enum": ["draft","review","published","archived"] },
    "active": { "type": "boolean", "default": true },
    "lang": { "type": "array", "minItems": 1, "items": { "$ref": "course.schema.json#/$defs/lang" },
              "description": "Languages actually present in this lesson's content" },
    "duration_minutes": { "type": "integer", "minimum": 1 },
    "objectives": { "$ref": "course.schema.json#/$defs/i18nList" },
    "prerequisites": { "type": "array", "items": { "type": "string" } },
    "tags": { "type": "array", "items": { "type": "string", "pattern": "^[a-z0-9-]+$" } },
    "sources": { "type": "array", "items": { "type": "string", "pattern": "^(REF|SRC|VIDEO|PACK)-[A-Z0-9-]+$" } },
    "content_mode": { "enum": ["bilingual","single_language","platform_translated","separate_files"] },
    "content_language": { "$ref": "course.schema.json#/$defs/lang" },
    "content_type": { "enum": ["md","html"] },
    "availability_date": { "type": ["string","null"], "format": "date" },
    "available_by_date": { "type": ["boolean","null"] },
    "available_by_prev_completed": { "type": ["boolean","null"] }
  },
  "allOf": [
    { "if": { "properties": { "status": { "enum": ["review","published"] } } },
      "then": { "required": ["description","duration_minutes","objectives"] } }
  ]
}
```

- `source_path` **удалено** (всегда `content.md` или `contents/<lang>.md`).
- `module.yaml`: те же поля минус `duration_minutes`, плюс `thread_id`, `schedule: {weeks: [int]}`, `outcomes: i18nList` (из легаси `outputs`); **без `lessons[]`**.
- `homework.yaml`: как в course-kit (`hw_type`, `max_score`) + `status`, `lang`.
- **Порог обязательности зависит от `status`** — это и есть механизм «не всё красное на старте».

---

## C. Front-matter контракт

### C.1 Два носителя метаданных

| Тип | Носитель | Файл | Публикуется |
|---|---|---|---|
| module | sidecar | `modules/NN-slug/module.yaml` | да |
| lesson | sidecar | `…/lessons/NN-slug/lesson.yaml` | да |
| homework | sidecar | `…/homework/homework.yaml` | да |
| thread | sidecar | `threads/slug/thread.yaml` | да |
| lecture | inline front-matter | `tracks/lectures/NN-slug.md` | нет (`publish: none`) |
| lab | inline | `tracks/labs/LAB-NN-slug.md` | опц. `publish: homework` |
| assignment / exam / project | inline | `tracks/<kind>/<PREFIX>-NN-slug.md` | опц. |
| knowledge note | inline | `knowledge/**/*.md` | нет |
| root docs | inline | `README.md`, `SYLLABUS.md`, `CALENDAR.md` | нет |

**Жёсткое правило:** `content.md` сущностей **не содержит** YAML front-matter (CRS011). Один источник правды на поле.

### C.2 Общие обязательные поля (inline front-matter)

```yaml
---
type: lecture            # lecture | lab | assignment | exam | project | reading | note | calendar | syllabus
id: lec-01-propulsion-patents
title: { en: "How to Read Propulsion Patents", ru: "Как читать патенты по движителям" }
order: 1                 # == NN в имени файла
lang: [en, ru]
status: draft            # draft | review | published | archived
tags: [patents, method]
---
```

Обязательны при `status: review|published`: `duration_minutes`, `objectives`, `prerequisites` (может быть `[]`), `description`.

| type | доп. поля |
|---|---|
| lecture | `module: <module-slug>`, `sources: [REF-…]` |
| lab | `lesson: <module-slug>/<lesson-slug>` (обяз. при `publish: homework`), `safety_class: theory-only \| home \| supervised`, `equipment`, `deliverables`, `publish`, `hw_type`, `max_score` |
| assignment / exam / project | `lesson` или `module`, `publish`, `max_score`, `due_week` |
| note (knowledge) | `evidence_level` (словарь из `kb_lint.py`), `sources` |

### C.3 Правила именования

- **Каталоги сущностей:** `NN-<slug>`, `NN` — две цифры с ведущим нулём, начиная с `01` (не `00`); `<slug>` — `^[a-z0-9]+(-[a-z0-9]+)*$`, ≤ 64 симв., транслит по таблице `coursekit/slugify.py`. `NN == index` (CRS501). В YAML `slug` хранится **без** префикса.
- **Плоские документы:** `tracks/lectures/NN-<slug>.md`, `tracks/labs/LAB-NN-<slug>.md`, `tracks/assignments/A-NN-<slug>.md`, `tracks/exams/EXAM-NN-<slug>.md`, `tracks/projects/P-NN-<slug>.md`.
- **Ассеты:** `assets/<kebab-name>.<ext>`, ext ∈ {png, jpg, svg, webp, mp3, mp4, pdf}; без пробелов/кириллицы.
- **id:**
  - module/lesson/homework/thread — UUID; для детерминированной миграции легаси: `uuid5(NAMESPACE_ASRP, f"{course.id}/{module.slug}[/{lesson.slug}]")`. id **никогда не меняется** при переименовании/перенумерации (CRS103).
  - плоские документы — `^(lec|lab|asg|exam|proj|read|note)-[a-z0-9-]+$`, уникален в курсе.
  - `remote_id` — только UUID платформы, пишется CLI.
- **Языковые файлы** (`separate_files`): `contents/<lang>.md`.

---

## D. Правила линтера

Уровни: **E** = error (exit 1), **W** = warn (при `--strict` → error). «fix» — есть ли автофикс.

Область по умолчанию: `course.yaml`, `arcanum.yaml`, `README.md`, `SYLLABUS.md`, `CALENDAR.md`, `modules/**`, `tracks/**`, `threads/**`; `knowledge/**` — только ссылки/бинарники/front-matter; `templates/**`, `.asrp/**`, `dist/**`, `.arcanum/**`, submodules — исключены (кроме CRS204).

### CRS0xx — схемы и файлы

| Код | Ур. | Проверяет | Fix |
|---|---|---|---|
| CRS001 | E | `course.yaml` валиден по схеме (реальный YAML-парсер + jsonschema, не regex) | только `v1 → v2` (CRS005) |
| CRS002 | E | `arcanum.yaml` валиден по схеме | как выше |
| CRS003 | E | каждый `module.yaml`/`lesson.yaml`/`homework.yaml`/`thread.yaml` валиден; уровень требований — по `status` | частично: `type`, `slug` из каталога, `index` из префикса, `active: true`, `lang` по детекции |
| CRS004 | E/W | inline front-matter у `tracks/**`, `knowledge/**/*.md`, корневых docs валиден; отсутствует → E для `tracks/`, W для `knowledge/` | скаффолд из H1 и имени файла |
| CRS005 | W | `schema_version` < текущей | миграция v1→v2: title/description → i18n (разрез по « / » с проверкой кириллицы), удаление `remote_id: ""`, `content_root`, `lessons[]`, `source_path`, `id: pending-*` → `null`, `weeks→schedule.weeks`, `outputs→outcomes`, `level→audience.level` |
| CRS006 | E | обязательные файлы: `course.yaml`, `arcanum.yaml`, `README.md`, `modules/`, ≥1 модуль, у модуля `module.yaml`+`content.md`, у урока `lesson.yaml` + (`content.md` xor `contents/<lang>.md`) | нет |
| CRS007 | E | `kind: academic` → `SYLLABUS.md` существует и непустой | нет |
| CRS008 | W | лишние файлы в каталоге сущности | нет |
| CRS009 | E | `.gitmodules` содержит `clis/arcanum12th-cli`; `requirements-dev.txt` без пина | печатает `git rm --cached` |
| CRS010 | E | `course.yaml.id` — плейсхолдер (`pending*`, `TODO`, `xxx`) | → `null` |
| CRS011 | E | `content.md` сущности содержит YAML front-matter | переносит совпадающие поля в sidecar |
| CRS012 | W | `remote_id` задан, но `course.yaml.id == null` | нет |

### CRS1xx — идентичность

| Код | Ур. | Проверяет | Fix |
|---|---|---|---|
| CRS101 | E | `id` уникален в курсе (все yaml + front-matter); при `--hub` — по всем курсам | печатает пары |
| CRS102 | E | `slug` уникален среди сиблингов | нет |
| CRS103 | E | `id` изменился относительно `git HEAD` без `--allow-id-change` | нет |
| CRS104 | E | `module_id` ≠ `id` родителя; `course_id` ≠ `course.yaml.id` | проставляет правильные |
| CRS105 | E | `remote_id` встречается дважды | нет |
| CRS106 | W | `id` не UUID (легаси `id: 06-qnx-deep-case`) | `uuid5`; старое → `legacy_id` |
| CRS107 | E | `slug` в yaml ≠ `<slug>` каталога | yaml ← каталог |
| CRS108 | E | `lesson`/`module` ссылка в front-matter `tracks/*` не разрешается | нет |

### CRS2xx — ссылки и ассеты

| Код | Ур. | Проверяет | Fix |
|---|---|---|---|
| CRS201 | E | относительная ссылка не разрешается в файл/каталог (учитывая `%20`, `./`, `../`, trailing `/` → `README.md`) | если единственный кандидат с тем же basename — переписать |
| CRS202 | E | якорь `#…` не существует; якоря по GitHub-алгоритму (lowercase, удаление пунктуации и эмодзи, пробел→`-`, дубликаты `-1`) — именно из-за этого расходятся `#overview-обзор` / `#overview--обзор` | пересчёт по заголовку |
| CRS203 | E | ссылка на ассет не существует либо ведёт вне `assets/` своей сущности и вне `modules/_shared/assets/` | `--fix --move-assets` |
| CRS204 | W | ссылка ведёт внутрь **неинициализированного submodule**; при `--require-submodules` → E | нет |
| CRS205 | W | абсолютный путь (`/modules/…`) или `file://` | → относительный |
| CRS206 | W | ссылка на `README.md` каталога сущности, который перегенерируется | перепись |
| CRS207 | E | ссылка внутри `modules/**` ведёт в `.asrp/`, `.arcanum/`, `dist/` | нет |
| CRS208 | W | внешняя ссылка отвечает 4xx/5xx (только с `--external`, кэш 7 дней) | нет |
| CRS209 | E | «глубокая» ссылка на ASRP-домены вне белого списка | нет |
| CRS210 | W | ассет не используется ни одной ссылкой | `--prune-assets` |

### CRS3xx — оглавления, индексы, сироты

| Код | Ур. | Проверяет | Fix |
|---|---|---|---|
| CRS301 | E | каталог `modules/NN-*` без `module.yaml`, `lessons/NN-*` без `lesson.yaml` — сирота на диске | скаффолд yaml (`status: draft`) |
| CRS302 | E | блок `<!-- arcanum:toc:start -->` в README ≠ генерации | перегенерация |
| CRS303 | E | `SUMMARY.md` ≠ `course toc --mdbook` | перегенерация |
| CRS304 | E | `modules/README.md`, `modules/NN-*/README.md` ≠ генерации | перегенерация |
| CRS305 | E | `tracks/<kind>/README.md` ≠ генерации по front-matter | перегенерация |
| CRS306 | W | `.md` в `modules/**`/`tracks/**` без входящих ссылок (сирота-контент) | нет |
| CRS307 | W | в module.yaml остался `lessons[]` | удалить |
| CRS308 | W | бейджи `<!-- arcanum:badges -->` устарели | перегенерация |

### CRS4xx — пустые/заглушечные файлы, размер

| Код | Ур. | Проверяет | Fix |
|---|---|---|---|
| CRS401 | E/W | `content.md` пустой или < 200 симв. текста после снятия служебных блоков при `status ≥ review`; W при `draft` | нет |
| CRS402 | W | заглушка: `TODO`, `TBD`, `Lorem`, `WIP`, `coming soon`, «в разработке», только заголовок + строка | нет |
| CRS403 | W | `description` — автогенерат (`^(Урок\|Модуль\|Lesson\|Module)…` + повтор title) | очищает поле |
| CRS404 | W/E | размер `content.md` > `limits.lesson_max_kb`; E при `> 2×` | нет |
| CRS405 | W | `content.md` < 3 КБ при `status ≥ review` | нет |
| CRS406 | E | не UTF-8, BOM, CRLF, табы в yaml, trailing whitespace | нормализация |

### CRS5xx — нумерация и порядок

| Код | Ур. | Проверяет | Fix |
|---|---|---|---|
| CRS501 | E | префикс `NN` каталога ≠ `index` (extrasensory `00-` с index 1) | `--renumber`: `git mv` + перезапись ссылок |
| CRS502 | E | дубликат `NN` среди сиблингов (`03-reinkarnatsiya…`, `03-tretya-kasta`) | `--renumber` |
| CRS503 | W | дыра в нумерации (01, 02, 04) | `--renumber` |
| CRS504 | E | нумерация начинается не с `01` | `--renumber` |
| CRS505 | W | `order` во front-matter ≠ `NN` в имени файла | yaml ← имя |
| CRS506 | W | `index` модуля ≠ позиции в `SYLLABUS`/`CALENDAR` | нет |

### CRS6xx — язык

| Код | Ур. | Проверяет | Fix |
|---|---|---|---|
| CRS601 | E | детектированные языки контента (кириллическая плотность блоков, порог 0.25 как в `content_splitter`) ⊄ `lesson.lang` | `lang` ← детекция |
| CRS602 | E | `content_mode: bilingual`, но доля блоков без пары EN↔RU > 20 % (это ровно uap-lessons и extrasensory: RU-тело + `## English Brief`) → сплиттер даст мусор; подсказка: `single_language + platform_translated` либо `separate_files` | нет |
| CRS603 | W | «Runglish»: RU-абзац, где > 30 % слов латиницей и это не код/акронимы из `allow_terms` | нет |
| CRS604 | E | утечка при сплите (`leak_check.find_leak_runs`, уже есть в CLI) — RU-текст в EN-выходе и наоборот, ≥ 6 слов | нет |
| CRS605 | W | заголовок в bilingual-режиме без « / » второго языка | нет |
| CRS606 | W | `separate_files`: `contents/<lang>.md` отсутствует | создаёт пустой с `<!-- arcanum:todo translate -->` |
| CRS607 | E | смешение языков в одном заголовке без разделителя « / » | нет |
| CRS608 | W | `course.title`/`description` заданы строкой с « / » (v1) | разрез с проверкой алфавитов |

### CRS7xx — бинарники и размер репозитория

| Код | Ур. | Проверяет | Fix |
|---|---|---|---|
| CRS701 | E | бинарник > 1 МБ **не под LFS** (`git check-attr filter` ≠ `lfs`) | паттерн в `.gitattributes`; печатает `git lfs migrate import` (историю не переписывает) |
| CRS702 | W | бинарник > 25 МБ даже под LFS | нет |
| CRS703 | E | бинарник в `modules/**` вне `assets/` | `--move-assets` |
| CRS704 | W | `.zip`, `.rar`, `.7z`, `.tar.*` в контенте | нет |
| CRS705 | E | `.DS_Store`, `Thumbs.db`, `__pycache__`, `.venv` под контролем git | `git rm --cached` + `.gitignore` |
| CRS706 | W | суммарный размер non-LFS блобов > 100 МБ | нет |
| CRS707 | E | картинка без alt-текста | нет |

### CRS8xx — структура документа и заголовки

| Код | Ур. | Проверяет | Fix |
|---|---|---|---|
| CRS801 | E | ровно один H1, и он — первая непустая строка после служебных блоков (extrasensory module README: два H1) | второй H1 → H2 |
| CRS802 | E | скачок уровней (H2 → H4) | понижение |
| CRS803 | W | H1 ≠ `title` из yaml | `--title-from=h1\|yaml` |
| CRS804 | E/W | обязательные секции по `content_profile` отсутствуют при `status ≥ review` | вставка скелетов с `<!-- arcanum:todo -->` |
| CRS805 | E | пустая секция (заголовок → сразу следующий того же/высшего уровня) при `status ≥ review` | нет |
| CRS806 | W | дубликаты заголовков в файле (ломают якоря) | нет |
| CRS807 | E | незакрытый code-fence / mermaid не парсится | нет |
| CRS808 | W | таблица с непостоянным числом колонок | нет |
| CRS809 | W | `<details>` без `<summary>`; сырой HTML вне белого списка | нет |
| CRS810 | W | mermaid > 25 узлов | нет |

**Профили обязательных секций** (`arcanum.yaml → lint.content_profile`):

```yaml
lint:
  content_profile: enhanced-v1        # embedded: .asrp/enhanced-standard.md §3
  profiles:
    enhanced-v1:
      lesson: [Overview|Обзор, Capstone lab|Итоговая лаба, Checkpoint|Тест, Safety|Безопасность, Summary|Итог, Sources|Источники]
      module: [Purpose|Цель, Lessons|Уроки]
    minimal:
      lesson: [Summary|Итог|Итоги]
    practice-v1:                      # extrasensory
      lesson: [Чему вы научитесь, Рамка урока, Итоги]
```

### CRS9xx — служебные блоки, экспорт, совместимость

| Код | Ур. | Проверяет | Fix |
|---|---|---|---|
| CRS901 | W | легаси-маркеры `<!--NAV-TOP-->`, `<!--NAV-BOT-->`, `## Navigation / Навигация`, строка ссылок под H1 в labs, шапка `**Module / Модуль:**…` — распознаны эвристикой, не размечены каноническими маркерами | оборачивает в `<!-- arcanum:nav:start/end -->` и удаляет дублирующее оглавление |
| CRS902 | E | маркер без пары, вложенные одноимённые блоки, неизвестное имя | нет |
| CRS903 | E | сгенерированный блок ≠ выходу генератора (правка руками внутри) | перегенерация |
| CRS904 | E | внутри генерируемого блока есть текст, не помеченный `repo-only`, который будет вырезан (риск потери авторского текста) | вывод diff |
| CRS905 | W | `course build --dry-run` даёт непустой `dropped_links` | нет |
| CRS906 | E | идемпотентность: `build(build(x)) ≠ build(x)` | нет |
| CRS907 | E | `.arcanum/`, `dist/`, `platform/` под контролем git | `.gitignore` |
| CRS908 | W | `status: published`, но `remote_id: null` | нет |
| CRS909 | W | у `tracks/labs/*` с `publish: homework` целевой урок уже имеет `homework/` | нет |

---

## E. Пайплайн нормализации: `arcanum12th course build | export`

### E.1 Принципы

1. **Исходник — единственный источник правды.** `dist/` не коммитится; «платформенная версия» в репо не хранится.
2. **Вырезание — только по явным маркерам.** Regex-эвристики (`_NAV_COMMENT_BLOCK_RE`, `## Navigation`) остаются лишь в `legacy_nav_compat: true` и каждый раз дают CRS901. После миграции флаг выключается.
3. **Служебные блоки генерируются, не пишутся.** Навигация, оглавление, бейджи, индексы — выход `course nav|toc`, записанный **между маркерами в исходник** (чтобы GitHub-читатель видел книгу), и он же вырезается при build. CRS903 гарантирует, что блок равен генерации → его можно безопасно выкинуть без потери информации.
4. **Идемпотентность:** `normalize(normalize(doc)) == normalize(doc)`; `nav(nav(doc)) == nav(doc)`. Проверяется CRS906 в CI на каждом файле.
5. **Трансформ работает на AST, не на строках.** Парсер — CommonMark+GFM (`markdown-it-py` с плагинами `front_matter`, `tables`, `deflist`). Комментарии-директивы становятся узлами `html_block`.

### E.2 Грамматика директив

```
<!-- arcanum:<block>:start [key=value ...] -->
   ...
<!-- arcanum:<block>:end -->

<!-- arcanum:<directive> [key=value ...] -->        # одиночная
```

| Блок / директива | Кто пишет | Судьба при build | Назначение |
|---|---|---|---|
| `nav:start/end` | генератор | **вырезается** | крошки + prev/next |
| `toc:start/end` | генератор | **вырезается** (или сохраняется при `keep_toc`) | оглавление H2 |
| `badges:start/end` | генератор | вырезается | shields.io в README |
| `footer:start/end` | генератор | вырезается | «⟵ … 🏠 … ⟶» |
| `meta:start/end` | автор | вырезается; содержимое парсится как YAML и **сливается** в manifest | шапка «Module / Source Material / Context Pack» из extrasensory |
| `repo-only:start/end` | автор | вырезается | провенанс транскриптов, ссылки на `knowledge/`, заметки для агентов |
| `platform-only:start/end` | автор | **раскрывается** | текст, нужный только на платформе |
| `include src=path` | автор | заменяется содержимым файла (только `.md` внутри курса; рекурсия ≤ 2) | общий Safety-блок, палитра DRAKON |
| `lang=ru\|en` на любом блоке | автор | блок попадает только в этот языковой выход | моноязычная вставка внутри bilingual-файла |
| `todo [text]` | автор/фикс | E при `status ≥ review`, иначе вырезается | скелеты секций |
| `id=<uuid>` на `nav`/`toc` | генератор | — | защита от копипаста блока в другой урок |

Пример размеченного урока (embedded после `course fix`):

```markdown
# MCU Map: CPU, Memory Map, Interrupts, Peripherals / Карта MCU

<!-- arcanum:nav:start generated=true -->
📚 [Course / Курс](../../../../README.md) › [Module 01](../../README.md) › Lesson 01
<!-- arcanum:nav:end -->

<!-- arcanum:toc:start generated=true -->
- [Overview / Обзор](#overview--обзор)
- [CPU core & execution model / Ядро CPU](#cpu-core--execution-model--ядро-cpu)
<!-- arcanum:toc:end -->

> **The learning job / Задача урока:** …

## Overview / Обзор
…

<!-- arcanum:repo-only:start -->
*Первоисточник: `knowledge/transcripts/01_kasty_I.txt`, ~0–20 мин.*
<!-- arcanum:repo-only:end -->

<!-- arcanum:footer:start generated=true -->
---
⟵ _start_ · 🏠 [Module](../../README.md) · [Next / Далее](../02-…/content.md) ⟶
<!-- arcanum:footer:end -->
```

### E.3 Шаги `course build`

```
course build [--lang ru,en] [--only <module-slug>] [--out dist/platform] [--dry-run] [--format json]
```

1. **Load & validate.** `course lint --strict --select CRS0,CRS1,CRS9` — build не стартует при ошибках схем/идентичности/маркеров (exit 2).
2. **Collect.** Обход `modules/NN-*/…` по `index`; фильтр `publish.min_status`, `active`. Сущности ниже порога попадают в manifest как `skipped: {reason}`.
3. **Parse.** Каждый `content.md` → AST. Front-matter отсутствует по контракту; найден — ошибка (CRS011).
4. **Resolve directives.** Проход по `html_block`-узлам: дерево блоков, проверка парности (CRS902). `include` подставляется (AST-сплайс, не текст). `meta` → YAML → `entity.meta`.
5. **Strip.** Удаляются узлы блоков из `transform.strip_blocks` и legacy-блоки (при `legacy_nav_compat`). Удаление — по границам узлов AST, поэтому невозможно «откусить» половину абзаца.
6. **Headings.** `drop_h1: true` → первый H1 удаляется (платформа рендерит `title`), проверка `H1 == title[lang]` (CRS803). `heading_shift` — ко всем остальным.
7. **Language split.** По `content_mode`:
   - `bilingual` → `content_splitter.split()` **по AST-блокам**; узлы `code`, `mermaid`, `table` без « / » — shared; блоки с `lang=` идут только в свой выход.
   - `single_language` → один выход `content_language`.
   - `platform_translated` → один выход + `manifest.entities[].translation: platform`.
   - `separate_files` → `contents/<lang>.md` каждый через шаги 3–6 отдельно.
8. **Links.** Для каждого `link`/`image`:
   - цель — урок/модуль курса → по `link_policy.internal_lesson_links`: `platform-url` (`https://arcanum12th.education/{lang}/courses/{course.remote_id}/lessons/{remote_id}`; если `remote_id` ещё null — плейсхолдер `arcanum://lesson/{id}`, который `publish apply` дорезолвит после write-back), `text` или `drop`;
   - цель — `knowledge/**`, `tracks/**`, `.asrp/**` → `repo_only_links`: `text` \| `github-url` \| `drop`;
   - цель — `assets/` → регистрируется в `manifest.assets[]` с sha256; путь → `asset://{sha256}` (или data-URI ≤ `max_inline_kb`, или raw-github);
   - якоря `#…` внутри файла — пересчитываются после снятия H1/сдвига уровней;
   - внешние — без изменений.
   Все переписанные/снятые ссылки → `manifest.entities[].links: {rewritten, dropped}` (источник CRS905).
9. **Mermaid.** `keep` как есть, либо `svg`/`png` через `mmdc` → assets.
10. **Render.** AST → Markdown (канонический сериализатор: `-` для списков, `**` для bold, ATX-заголовки, одна пустая строка между блоками) и, при `content_type: html`, → HTML через тот же AST (санитайз по белому списку CRS809).
11. **Emit.** См. E.4 + `dist/platform/build.log.json`.
12. **Self-check.** Повторный build поверх `dist` должен дать байт-в-байт тот же результат (CRS906); `leak_check` на каждом языковом выходе (CRS604).

### E.4 Промежуточный формат (`dist/platform/`)

```
dist/platform/
├── manifest.json
├── modules/
│   └── 01-mcu-architecture-toolchain/
│       ├── module.json
│       ├── content.ru.md
│       ├── content.en.md
│       └── lessons/
│           └── 01-karta-mcu-…/
│               ├── lesson.json
│               ├── content.ru.md
│               ├── content.en.md
│               └── homework/{homework.json, content.*.md}
└── assets/
    └── 3f9a…c2.png              # по sha256
```

`manifest.json` (сокращённо):

```json
{
  "manifest_version": 1,
  "built_at": "2026-09-06T10:12:00Z",
  "cli_version": "0.3.0",
  "source": { "git_commit": "7e75fc4", "dirty": false },
  "course": {
    "id": "17e056bb-…", "slug": "embedded-systems-programming",
    "title": { "ru": "…", "en": "…" },
    "languages": ["en", "ru"], "default_language": "ru", "status": "draft",
    "language_ids": { "ru": 1, "en": 2 }
  },
  "transform": { "strip_blocks": ["nav","toc","footer","badges","repo-only","meta"], "drop_h1": true },
  "entities": [
    {
      "kind": "lesson", "id": "7018abb5-…", "remote_id": "200646c4-…", "parent": "badce48f-…", "index": 1,
      "slug": "karta-mcu-cpu-memory-map-interrupts-peripherals",
      "title": { "ru": "Карта MCU: …", "en": "MCU Map: …" },
      "status": "review", "duration_minutes": 90,
      "content": { "mode": "bilingual", "type": "md",
                   "ru": { "path": "…/content.ru.md", "sha256": "…", "bytes": 51200, "words": 6400 },
                   "en": { "path": "…/content.en.md", "sha256": "…" } },
      "source": { "path": "modules/01-…/lessons/01-…/content.md", "sha256": "…" },
      "meta": { "sources": ["REF-001", "REF-003"] },
      "links": {
        "rewritten": [ { "from": "../02-…/content.md", "to": "arcanum://lesson/3c1e…", "kind": "lesson" } ],
        "dropped":   [ { "href": "../../../../knowledge/research/…", "text": "REF-001", "reason": "repo-only" } ]
      },
      "stripped_blocks": [ { "block": "nav", "lines": [3,5] }, { "block": "legacy:NAV-BOT", "lines": [410,414] } ],
      "warnings": ["CRS901 legacy NAV-TOP marker"]
    }
  ],
  "skipped": [ { "kind": "lesson", "path": "modules/06-…/lessons/01-…", "reason": "status draft < min_status review" } ],
  "assets": [ { "sha256": "3f9a…", "bytes": 48213, "mime": "image/png", "used_by": ["7018abb5-…"] } ],
  "stats": { "modules": 15, "lessons": 52, "words": { "ru": 210000, "en": 190000 } }
}
```

### E.5 Что уходит на платформу (`course export`)

- `export --target arcanum` — читает **только `dist/`** (никогда исходник) и строит publish-plan в существующем формате `.arcanum/plans/*.json`; текущий `plan publish --local-structure` становится `build` + `export`.
- `export --target mdbook` — `SUMMARY.md` + копия `dist` с сохранёнными nav/toc (другой набор `strip_blocks`) — доказывает, что тот же AST-пайплайн обслуживает несколько целей.
- `export --target json` — `manifest.json` + контент (для хаба/каталога/LLM-индекса).
- `publish apply` остаётся guarded и resumable; после write-back `remote_id` отдельная фаза `resolve_links` разрешает `arcanum://lesson/{id}` → URL и делает второй `lessons_content update` только для затронутых уроков.

---

## F. CLI

### F.1 Дерево команд (расширение существующего `arcanum12th`)

```
arcanum12th course <subcommand> [--course DIR] [--format text|json|sarif|github] [--quiet]

  lint      [PATHS…] [--strict] [--select CRS2,CRS501] [--ignore CRS603] [--changed] [--since REF]
            [--external] [--require-submodules] [--hub] [--max-warnings N] [--baseline FILE]
  fix       [PATHS…] [--dry-run] [--rules CRS…] [--renumber] [--move-assets] [--prune-assets]
            [--scaffold-yaml] [--migrate-v2] [--title-from h1|yaml] [--allow-id-change]
  nav       [--check]                      # генерирует nav/toc/footer/badges/индексы
  toc       [--readme] [--mdbook] [--check]
  ids       [--assign] [--check]           # uuid5 для легаси, отчёт по коллизиям
  build     [--lang …] [--only SLUG] [--out DIR] [--dry-run] [--min-status …]
  export    --target arcanum|mdbook|json [--from dist/platform] [--output PATH]
  status
  plan publish / publish apply             # plan publish = build + export --target arcanum
  init      --course-id UUID | --new SLUG --title "…" [--kind academic] [--languages ru,en]
  hub       lint|build|report [--courses DIR] [--parallel N]
```

### F.2 Коды выхода

| Код | Значение |
|---|---|
| 0 | нет ошибок (варнинги допустимы) |
| 1 | есть ошибки (E) или варнинги при `--strict` |
| 2 | невозможно выполнить: невалидный course/arcanum.yaml, сломаны парные маркеры (build/export не стартуют) |
| 3 | ошибка окружения: не найден курс, нет git/LFS, нет сети при `--external`/`publish` |
| 4 | `--fix` внёс изменения (для pre-commit: «перепроверь и добавь в индекс») |

### F.3 Машиночитаемый вывод

`--format json` (стабильная схема `lint-report.schema.json`):

```json
{
  "tool": { "name": "arcanum12th", "version": "0.3.0", "rules_version": "2026.09" },
  "course": { "slug": "extrasensory", "dir": "/…/courses/extrasensory", "commit": "abc123" },
  "summary": { "errors": 3, "warnings": 12, "fixable": 9, "files": 71, "duration_ms": 840 },
  "findings": [
    {
      "code": "CRS502", "level": "error", "fixable": true,
      "path": "modules/02-kasty-i-evolyutsiya-soznaniya/lessons/03-tretya-kasta/lesson.yaml",
      "line": 5, "col": 1,
      "message": "Duplicate numeric prefix 03 among siblings: 03-reinkarnatsiya-i-soyuzniki (index 3), 03-tretya-kasta (index 4)",
      "suggestion": "arcanum12th course fix --renumber modules/02-kasty-i-evolyutsiya-soznaniya",
      "related": ["modules/02-…/lessons/03-reinkarnatsiya-i-soyuzniki/lesson.yaml"]
    }
  ]
}
```

`--format sarif` — SARIF 2.1.0 (GitHub Code Scanning показывает аннотации в PR). `--format github` — `::error file=…,line=…::CRS201 …`.

### F.4 `--fix` и `--strict`

- `--fix` применяет только `fixable: true`; порядок детерминирован: CRS005 миграция yaml → CRS1xx id → CRS5xx renumber → CRS901 маркеры → CRS3xx/9xx генерация → CRS2xx ссылки (генерация nav зависит от нумерации, а ссылки — от переименований). После фикса линтер перезапускается сам: осталось — exit 1, иначе 4.
- `--renumber`, `--move-assets`, `--prune-assets`, `--allow-id-change`, `--migrate-v2` — отдельные явные флаги: это правки с переименованием/удалением файлов.
- `--strict`: W → E; включает `--require-submodules`; `status`-зависимые правила считает как для `review`.
- `--baseline FILE`: findings, совпадающие с baseline (по `code+path+message-hash`), не влияют на exit code — механизм «не всё красное на старте».
- `--changed` / `--since origin/main`: файловые правила — только для изменённых файлов; правила курса (уникальность id, TOC, сироты) — всегда целиком.

### F.5 Конфиг правил

```yaml
# arcanum.yaml → lint:  (или отдельный .arcanum-lint.yaml)
lint:
  content_profile: enhanced-v1
  severity:
    CRS603: off          # Runglish — включить позже
    CRS404: warn
  allow_terms: [UART, SPI, I2C, CAN, RTOS, DMA, ISR, HAL, BSP]
  exclude: ["templates/**", "knowledge/research/intake/**"]
  external_links: false
```

### F.6 Pre-commit (в репозитории курса)

```yaml
repos:
  - repo: https://github.com/AdvancedScientificResearchProjects/arcanum12th-cli
    rev: v0.3.0
    hooks:
      - id: arcanum-course-lint
        entry: arcanum12th course lint --changed --format text
        language: python
        pass_filenames: false
        always_run: true
      - id: arcanum-course-nav
        entry: arcanum12th course nav --check
        language: python
        pass_filenames: false
        files: ^(modules|tracks)/.*\.(md|yaml)$
      - id: arcanum-lfs-guard
        entry: arcanum12th course lint --select CRS701,CRS705 --strict
        language: python
        pass_filenames: false
        files: \.(pdf|zip|png|jpg|jpeg|mp4|mp3)$
```

Хук `--changed` укладывается в ~1 с на курс; полный `lint` — в CI.

### F.7 CI по репозиторию курса — `.github/workflows/course-ci.yml`

```yaml
name: course-ci
on: [push, pull_request]
jobs:
  lint-build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { lfs: false, submodules: false }        # submodules не тянем → CRS204 = warn
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install -r requirements-dev.txt        # arcanum12th-cli==0.3.0
      - run: arcanum12th course lint --format sarif > lint.sarif
      - uses: github/codeql-action/upload-sarif@v3
        if: always()
        with: { sarif_file: lint.sarif }
      - run: arcanum12th course lint --strict --baseline .arcanum-baseline.json
      - run: arcanum12th course build --dry-run --format json > build.json
      - uses: actions/upload-artifact@v4
        with: { name: build-report, path: build.json }
  publish-plan:
    if: github.ref == 'refs/heads/main'
    needs: lint-build
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: pip install -r requirements-dev.txt
      - run: arcanum12th course build && arcanum12th course export --target arcanum --output plan.json
      - uses: actions/upload-artifact@v4
        with: { name: publish-plan, path: plan.json }   # apply — только вручную
```

### F.8 CI по хабу — `asrp.courses-hub/.github/workflows/hub-ci.yml`

```yaml
on:
  schedule: [{ cron: "0 5 * * 1" }]
  workflow_dispatch:
jobs:
  matrix:
    strategy:
      fail-fast: false
      matrix: { course: [ai-agents, artifacts, body-building, …, uap-reverse-engineering] }
    steps:
      - uses: actions/checkout@v4
      - run: git submodule update --init --depth 1 courses/${{ matrix.course }}   # update=none → явно
      - run: pip install arcanum12th-cli==0.3.0
      - run: arcanum12th course lint --course courses/${{ matrix.course }} --format json > ${{ matrix.course }}.json || true
      - uses: actions/upload-artifact@v4
  report:
    needs: matrix
    steps:
      - run: arcanum12th course hub report --from artifacts/ --output HUB_STATUS.md
      - run: arcanum12th course lint --hub --select CRS101   # кросс-курсовая уникальность id/slug
```

`hub report` пишет `HUB_STATUS.md` — единственный генерируемый файл, который коммитится в хаб (дашборд миграции).

---

## G. План внедрения

Цель — 15 курсов без периода «всё красное» и без остановки авторов.

### Этап 0 — инфраструктура (1 неделя, без изменений в курсах)

1. В `arcanum12th-cli` добавить пакет `course/` (schemas v2, AST-парсер, rules engine, `build/export`, `nav/toc`). Схемы course-kit переезжают сюда как v1 (для `--migrate-v2`); `coursekit new` → `arcanum12th course init --new`.
2. Опубликовать тег `v0.3.0`; в трёх выкачанных курсах — `requirements-dev.txt`.
3. Severities на старте: **все CRS — warn**, кроме CRS0xx (схемы), CRS902 (сломанные маркеры), CRS701 (LFS), CRS705 (мусор в git) — они error. Конфиг `rules_version: 2026.09-soft`.
4. Прогнать `course lint --format json` по трём курсам → `HUB_STATUS.md` (стартовая картина).

### Этап 1 — три пилота, 1–2 недели

Порядок внутри курса — **сначала то, что делает fix детерминированным**:

1. `course fix --migrate-v2` (course/arcanum yaml → v2; title/description → i18n; `id: pending` → null). Ручная проверка diff.
2. `course fix --scaffold-yaml` (23 урока embedded без lesson.yaml; модули 14–15 без content.md) и `course ids --assign` (легаси `id=slug` → uuid5). **`remote_id` не трогаем никогда.**
3. `course fix --renumber` только для extrasensory (`00-`→`01-`, `03/03`→`03/04`) — отдельный коммит, переименовываются каталоги и обновляются ссылки.
4. `course fix` CRS901: легаси-навигация → маркеры; удалить второе оглавление в embedded; `legacy_nav_compat: true` **остаётся** до конца этапа 2.
5. `course nav` → регенерация nav/toc/индексов/бейджей; `SUMMARY.md` из генератора; удалить `lectures/README.md`-заглушку embedded; `tracks/` для uap (`git mv lectures tracks/lectures`) + скаффолд front-matter.
6. `content_mode`: uap-уроки и extrasensory — `single_language, content_language: ru` + `platform_translated` (CRS602 подскажет); embedded остаётся `bilingual`.
7. LFS: `.gitattributes` `*.pdf *.zip filter=lfs`, `git lfs migrate import` для extrasensory/uap (история перепишется — согласовать, это force-push).
8. Все статусы остаются `draft` → CRS401/804/805/403 остаются warn. Никого не заставляем дописывать `objectives`.
9. `course build --dry-run` зелёный, `course export --target arcanum` даёт план, эквивалентный текущему `plan publish --local-structure` (сравнить JSON операций — acceptance-тест миграции пайплайна).

### Этап 2 — остальные 12 курсов (по 1–2 дня на курс, параллельно)

- `git submodule update --init courses/<slug>` по одному; тот же порядок шагов 1–8; `HUB_STATUS.md` обновляется каждой итерацией.
- Baseline: после fix — `course lint --format json > .arcanum-baseline.json` коммитится; в CI `--baseline`. Новые findings падают, старые — нет. Это и есть «не красное на старте»: красное только то, что добавил автор.
- **Правило «статус вместо ошибки»**: любое правило структуры/полноты (CRS4xx, CRS804/805, CRS403, обязательные поля схемы при `review`) ужесточается **только переводом сущности в `status: review`**. Автор сам решает, когда урок готов. Массово менять `draft` → `review` не нужно.

### Этап 3 — ужесточение (когда `HUB_STATUS` показывает 0 errors в soft-режиме у всех 15)

1. `rules_version: 2026.10-standard`: CRS1xx, CRS2xx (кроме 204/208), CRS3xx, CRS5xx, CRS9xx → error.
2. `legacy_nav_compat: false` везде; удалить regex-код `_NAV_*_RE` из CLI.
3. `publish.min_status: review` во всех `arcanum.yaml`; в `plan publish` включить фазу `resolve_links`.
4. Пилоты: перевод первых модулей в `review` → проверка, что требования схемы реалистичны; при необходимости скорректировать список до ужесточения для всех.
5. Baseline постепенно чистятся: baseline не может расти (`--no-new-baseline-entries`).

### Этап 4 — стационарный режим

- Pre-commit в каждом курсе (F.6), CI с SARIF (F.7), еженедельный хаб-отчёт (F.8).
- `CRS603` Runglish и `CRS208` external links — warn после месяца стабильности; в error не переводятся (субъективны/нестабильны).
- Изменения формата — только через `schema_version` bump + `--migrate-vN` в том же релизе CLI; хаб-CI проверяет, что все 15 курсов на одной версии.

### Риски и как закрыты

| Риск | Закрытие |
|---|---|
| `git lfs migrate` переписывает историю приватных репо | делать на этапе 1 отдельным PR/force-push с согласованием; CRS701 до этого — error только для **новых** файлов (`--changed`) |
| Сплиттер на RU-теле даёт мусор (uap/extrasensory) | CRS602 + `content_mode: single_language/platform_translated`; сплиттер не запускается на таких файлах |
| Ссылки внутрь невыкачанного submodule (68 + 283) | CRS204 warn; при экспорте `repo_only_links: text` → на платформе битых ссылок не будет |
| Уроки embedded по 150 КБ могут не влезть в платформу | `limits.lesson_max_kb` — сначала warn с реальным лимитом API, потом решение о разрезании |
| Ручные правки в сгенерированных блоках | CRS903 + `generated=true id=` в маркере; `course nav` восстанавливает |
| Два инструмента (coursekit и CLI) расходятся | coursekit сводится к шаблонам, схемы и валидация — только в CLI (этап 0) |

---

## Ключевые пути

- CLI: `arcanum12th-core/app/course-cli/src/{cli.py,course_folder.py,content_splitter.py,lint.py,leak_check.py}`; доки `docs/workspace-format.md`, `docs/content-splitter-redesign-analysis.md`.
- Схемы v1: `arcanum12th-core/course-kit/schemas/*.schema.json`, валидатор-заглушка `course-kit/coursekit/validate.py`.
- Стандарт урока embedded (источник профиля `enhanced-v1`): `courses/embedded-systems/.asrp/enhanced-standard.md`.
- Style guide extrasensory (профиль `practice-v1`): `courses/extrasensory/knowledge/course-design/bilingual-md-visual-style-guide.md`.
- Существующий KB-линтер со словарём `evidence_level`: `courses/extrasensory/knowledge/tools/kb_lint.py`.
- Примеры расхождений: легаси module.yaml — `courses/embedded-systems/modules/06-qnx-deep-case/module.yaml`; дубль префикса — `courses/extrasensory/modules/02-kasty-i-evolyutsiya-soznaniya/lessons/03-*`; двойное оглавление — `courses/embedded-systems/modules/01-mcu-architecture-toolchain/lessons/01-karta-mcu-*/content.md`.
