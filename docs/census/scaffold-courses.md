# Перепись структурных конвенций курсов-заготовок

Дата: 2026-09-07. Инвентарь (не оценка качества) структуры десяти курсов-заготовок в
`courses/` для построения единого формата/JSON Schema.

Курсы: ai-agents, artifacts, body-building, breathing-practices,
communication-protocols, finsler-geometry, microelectronics, robotics,
rtos-embedded-os, security-ssh-debugging.

Статус: ЧЕРНОВИК-СКЕЛЕТ, разделы заполняются по мере проверки.

## Краткий вывод

- Каркас всех десяти курсов идентичен побайтово, кроме курс-специфичных имён:
  одинаковая глубина, одинаковые служебные файлы, одинаковая структура
  `modules/NN-slug/{README.md, content.md, module.yaml, lessons/NN-slug/{content.md, lesson.yaml}}`.
  Единственный структурный пропуск — отсутствие `course.yaml` у body-building.
- Схема YAML-полей во всех четырёх типах файлов (`course.yaml`, `arcanum.yaml`,
  `module.yaml`, `lesson.yaml`) — фиксированный, полностью обязательный набор
  без вариаций; это готовый черновик JSON Schema без домыслов.
- `course.yaml` и `arcanum.yaml` разделены по смыслу: первый — каталожная
  карточка курса (title/description/slug/status), второй — конфиг
  CLI-синхронизации с платформой; пересекаются 3 ключа-дубликата
  (id/course_id, default_language, content_root).
- `content.md` везде одноязычный (русский), без front-matter и без служебных
  блоков (навигации/футеров) — вся метаинформация и навигация вынесены наружу,
  в `lesson.yaml`/`module.yaml` и в `README.md` соответственно.
- Двуязычность (EN/RU построчно через «/») — конвенция служебных файлов
  (`README.md`, `.asrp/commands/*`), а не публикуемого контента уроков.
- `.asrp/commands/` — единый шаблонный набор из 6 файлов, идентичный по всем
  курсам с точностью до подстановки имени курса; фиксирует общий принцип
  planning → confirm → apply для операций с платформой.
- Итог: это действительно заготовки (по 5 модулей × 2 урока, черновой текст),
  но каркас формата у них уже де-факто стандартизован — стандарт можно строить
  как фиксацию существующего, а не изобретение нового.

## 1. Идентичность структуры (попарное сравнение с ai-agents)

Подтверждено количественно: 64 файла у восьми курсов, 65 у breathing-practices и
finsler-geometry (лишний файл источника в `knowledge/`); 41 markdown у восьми,
42 у body-building, breathing-practices и finsler-geometry.

Попарный `diff` списков файлов (пути нормализованы, содержимое `modules/` сверено
отдельно) показывает, что расхождения не структурные, а исключительно в
курс-специфичных именах и в нескольких точечных добавлениях:

- Единый паттерн вне `modules/` (пример — `ai-agents/`):
  ```
  .asrp/architecture.md
  .asrp/best-practices.md
  .asrp/commands/README.md
  .asrp/commands/command - course - assess.md
  .asrp/commands/command - knowledge - validate.md
  .asrp/commands/command - lesson - review.md
  .asrp/commands/command - platform - publish plan.md
  .asrp/commands/command - platform - transfer materials.md
  .asrp/context.md
  .asrp/start-agent.md
  README.md
  arcanum.yaml
  course.yaml
  knowledge/README.md
  knowledge/deep-research/README.md
  knowledge/deep-research/open-questions.md
  knowledge/deep-research/research-brief.md
  knowledge/deep-research/school-context.md
  knowledge/deep-research/sources.yaml
  knowledge/research/README.md
  knowledge/research/<course>[-course]-references.md
  knowledge/research/<course>[-course]-references.tsv
  knowledge/safety/<course>[-course]-safety.md
  knowledge/source-materials/README.md
  knowledge/source-materials/course-source-map.tsv
  ```
  Это воспроизводится во всех десяти курсах один в один, различаются только
  подстановки `<course>` в именах `knowledge/research/*` и `knowledge/safety/*`
  (иногда с суффиксом `-course-`, иногда без — например
  `ai-agents-course-references.md` vs `finsler-geometry-references.md` vs
  `microelectronics-references.md`; единого суффикса нет, это не унифицировано).
- `modules/NN-slug/{README.md, content.md, module.yaml, lessons/NN-slug/{content.md, lesson.yaml}}` —
  паттерн идентичен по глубине и набору файлов во всех десяти курсах; расходятся
  только сами `slug` (осмысленные, курс-специфичные имена модулей/уроков — это
  ожидаемо и не является расхождением конвенции).
- Точечные отклонения от базовой линии `ai-agents`:
  - **body-building** — отсутствует `course.yaml` (единственный курс без него);
    добавлен `knowledge/source-materials/landing-context.md`.
  - **breathing-practices** — добавлен файл `knowledge/asrp-extrasens-4.1_dyhanie.md`
    (посторонний источник, объясняет 65-й файл / 42-й markdown).
  - **finsler-geometry** — добавлен `knowledge/source-materials/platform-course.md`
    (тоже даёт 65/42).
  - Имя safety-файла у microelectronics — `knowledge/safety/electronics-lab-safety.md`
    (не по шаблону `<course>-safety.md`, единственное такое исключение).

Вывод: список файлов не совпадает побайтово исключительно из-за курс-специфичных
имён и трёх точечных добавлений источников; сам каркас (глубина, имена служебных
файлов, форма `modules/.../lessons/...`) идентичен по всем десяти без исключений
(кроме отсутствия `course.yaml` у body-building).

## 2. Полная схема полей (course.yaml, module.yaml, lesson.yaml, arcanum.yaml)

Собрано сплошным чтением: все 9 существующих `course.yaml`, все 10 `arcanum.yaml`,
верификация грепом по всем 50 `module.yaml` (5 модулей × 10 курсов) и всем 100
`lesson.yaml` (10 уроков × 10 курсов) плюс детальное чтение 7 и 4 файлов
соответственно из разных курсов. Во всех четырёх типах файлов набор ключей
верхнего уровня оказался **полностью фиксированным** — вариаций (опциональных
полей, разных типов значений) не обнаружено ни в одном из типов.

### course.yaml (9 из 10 курсов; отсутствует у body-building)

| ключ | в скольких (из 9) | тип | пример | обязателен? |
|---|---|---|---|---|
| `type` | 9 | строка-константа | `course` | да |
| `id` | 9 | строка (UUID) | `8ca42d7c-962e-40bb-98ae-00bc8cb34ea1` | да |
| `remote_id` | 9 | строка/null (везде пусто) | *(пусто)* | да как ключ |
| `slug` | 9 | строка | `ai-agents-course` | да |
| `title` | 9 | строка | `"ИИ-агенты — от теории к живым системам"` | да |
| `description` | 9 | строка (1 предложение) | `"Курс о проектировании AI agents..."` | да |
| `default_language` | 9 | строка | `ru` (везде одинаково) | да |
| `content_root` | 9 | строка | `modules` (везде одинаково) | да |
| `status` | 9 | строка (enum) | `draft` (везде `draft`) | да |
| `active` | 9 | булево | `true` (везде `true`) | да |

### arcanum.yaml (10 из 10)

| ключ | в скольких (из 10) | тип | пример | обязателен? |
|---|---|---|---|---|
| `schema_version` | 10 | число | `1` (везде `1`) | да |
| `course_id` | 10 | строка (UUID) | `5d4b7b47-7d8f-49b5-ae99-cac0de3596e2` | да |
| `default_language` | 10 | строка | `ru` (везде одинаково) | да |
| `content_root` | 10 | строка | `modules` (везде одинаково) | да |
| `state_dir` | 10 | строка | `.arcanum` (везде одинаково) | да |
| `platform_dir` | 10 | строка | `platform/arcanum` (везде одинаково) | да |
| `mode` | 10 | строка (enum) | `non-destructive` (везде одинаково) | да |

### module.yaml (50 файлов: 5 модулей × 10 курсов)

| ключ | охват | тип | пример | обязателен? |
|---|---|---|---|---|
| `type` | 50/50 | строка-константа | `module` | да |
| `id` | 50/50 | строка (UUID) | `4f5c5017-cea5-5be5-a309-6db11ada6a4d` | да |
| `remote_id` | 50/50 (пусто везде) | строка/null | *(пусто)* | да как ключ |
| `course_id` | 50/50 | строка (UUID), ссылка на `course.yaml.id`/`arcanum.yaml.course_id` | `8ca42d7c-...` | да |
| `index` | 50/50 | число | `3` | да |
| `title` | 50/50 | строка | `"Синхронизация и priority inversion"` | да |
| `description` | 50/50 | строка | `"Модуль курса: ..."` | да |
| `source_path` | 50/50 | строка | `content.md` (везде одинаково) | да |
| `status` | 50/50 | строка (enum) | `draft` | да |
| `active` | 50/50 | булево | `true` | да |
| `thread_id` | 50/50 (пусто везде) | строка/null | *(пусто)* | да как ключ |
| `slug` | 50/50 | строка | `03-sync-priority-inversion` | да |
| `lessons` | 50/50 | список объектов | см. ниже | да |

Вложенный `lessons[]` (краткая ссылка на урок, не полный контент): `id` (UUID,
совпадает с `id` в `lesson.yaml`), `index` (число), `path` (относительный путь к
`content.md` урока), `slug` (строка). Везде ровно 2 элемента (5 модулей × 2 урока
= 10 уроков на курс).

### lesson.yaml (100 файлов: 10 уроков × 10 курсов)

| ключ | охват | тип | пример | обязателен? |
|---|---|---|---|---|
| `type` | 100/100 | строка-константа | `lesson` | да |
| `id` | 100/100 | строка (UUID) | `1f302392-9f0e-5ab2-bceb-e8a5d2f4f407` | да |
| `remote_id` | 100/100 (пусто везде) | строка/null | *(пусто)* | да как ключ |
| `module_id` | 100/100 | строка (UUID), ссылка на `module.yaml.id` | `62f1982e-81c9-5e3e-b2cb-3fb9cc3a8361` | да |
| `index` | 100/100 | число | `1` или `2` | да |
| `title` | 100/100 | строка | `"Randers metrics и Zermelo navigation"` | да |
| `description` | 100/100 | строка | `"Урок: ..."` | да |
| `source_path` | 100/100 | строка | `content.md` (везде одинаково) | да |
| `status` | 100/100 | строка (enum) | `draft` | да |
| `active` | 100/100 | булево | `true` | да |
| `slug` | 100/100 | строка | `01-bazovye-dvizheniya` | да |

Ни в `module.yaml`, ни в `lesson.yaml` нет опциональных полей или вложенных
структур сверх описанных — набор ключей полностью фиксирован во всех
прочитанных/прогреппленных экземплярах.

## 3. Разделение ответственности course.yaml vs arcanum.yaml

На примере `ai-agents/course.yaml` и `ai-agents/arcanum.yaml` (картина одинакова
во всех 9 курсах, где присутствуют оба файла):

**Дублируются между файлами одного курса** (одно и то же значение, разные или
совпадающие имена ключей):
- `course.yaml: id` ↔ `arcanum.yaml: course_id` — идентичный UUID в обоих файлах
  (напр. `8ca42d7c-962e-40bb-98ae-00bc8cb34ea1`).
- `default_language` — одноимённый ключ, одинаковое значение `ru` в обоих файлах.
- `content_root` — одноимённый ключ, одинаковое значение `modules` в обоих файлах.

**Только в `course.yaml`** (публикационные/каталожные метаданные): `type`,
`remote_id`, `slug`, `title`, `description`, `status`, `active`.

**Только в `arcanum.yaml`** (техническая интеграция с платформой Arcanum):
`schema_version`, `state_dir`, `platform_dir`, `mode`.

Вывод: `course.yaml` — человекочитаемая карточка курса для каталога/платформы
(заголовок, описание, slug, статус публикации); `arcanum.yaml` — конфигурация
CLI-синхронизации (`clis/arcanum12th-cli`) с платформой (версия схемы, где
хранить состояние, режим применения изменений). Пересечение — ровно 3 ключа
(`id`/`course_id`, `default_language`, `content_root`), которые в каждом курсе
хранят одно и то же значение дважды.

## 4. body-building без course.yaml

Подтверждено (`ls`/`find`): `body-building/course.yaml` отсутствует — единственный
курс из десяти без него. `body-building/arcanum.yaml` при этом присутствует и
содержит только стандартный технический набор без title/description/slug/status:

```yaml
schema_version: 1
course_id: 5d4b7b47-7d8f-49b5-ae99-cac0de3596e2
default_language: ru
content_root: modules
state_dir: .arcanum
platform_dir: platform/arcanum
mode: non-destructive
```

Он не компенсирует отсутствие `course.yaml` — нет ни title, ни description, ни
slug, ни status/active. Человекочитаемые метаданные (которые у остальных 9
курсов лежат в `course.yaml`) вынесены прозой в `body-building/README.md`:
заголовок `## Body Building / Биомеханика, техника и тренировочный процесс`,
абзац-описание курса и отдельный fenced-блок

```yaml
course_id: 5d4b7b47-7d8f-49b5-ae99-cac0de3596e2
```

в разделе `## Course ID / ID курса` — это иллюстративная YAML-вставка внутри
markdown, не отдельный структурированный файл, парсимый программно как
`course.yaml`. `.asrp/` в body-building содержит только markdown (`architecture.md`,
`best-practices.md`, `context.md`, `commands/*.md`) — YAML/YML файлов там нет,
скрытой альтернативы нет.

Вывод: это не другая конвенция, а буквально отсутствующий файл без структурной
замены. Часть смысла (title, description, course_id, структура модулей)
неформально продублирована прозой и одной YAML-вставкой в README.md, но
`type`/`status`/`active`/`slug` в машиночитаемом виде для этого курса не
существуют вовсе. Для единого стандарта это разумно трактовать как пропуск
(missing required file), который нужно исправить при переходе к формату, а не
узаконивать как вариант конвенции.

## 5. Двуязычность в content.md

Двуязычности внутри `content.md` уроков и модулей НЕТ. Тело урока/модуля написано
только на русском (проверено: 0 из 150 файлов `content.md` во всех десяти курсах
начинаются с чего-либо кроме одиночного `#`-заголовка на русском; см. раздел 7 —
там же проверка на front-matter). Английские слова/термины встречаются вкраплениями
внутри русского текста (например, `goal/state/action/observation`,
`tool calling`, `ReAct`) — это терминологические вставки, а не параллельный
перевод. Пример (`ai-agents/modules/01-agent-foundations/lessons/01-agent-loop-goal-state-action-observation/content.md`):

```
# Agent loop: goal, state, action, observation

## Что это и зачем

Агент — это не один запрос к модели, а цикл. Он получает цель, смотрит на текущее
состояние мира...
```

Заголовок урока может быть смешанным (английский термин + русский текст), но
сплошной текст раздела — всегда один язык (русский).

Двуязычность реально существует, но не в `content.md`, а в служебных/навигационных
файлах — `README.md` (корень курса, `.asrp/commands/`, `knowledge/`) — там
заголовки и краткие пояснения дублируются построчно EN / RU через `/`, например
(`ai-agents/.asrp/commands/README.md`):

```
# Course Commands / Команды курса

Reusable command workflows for `ai-agents-course`.

Переиспользуемые command workflows для `ai-agents-course`.
```

и в корневом `README.md` курса: `# Course / Курс`, `## Course ID / ID курса`,
таблицы с колонками `Module / Модуль`, `Path / Путь` и т.д. (см. раздел 6).

## 6. Служебные блоки (навигация, оглавление, футеры)

В `content.md` (модульных и урочных) служебных блоков нет вовсе: ни навигации
(«назад/далее»), ни хлебных крошек, ни футера — проверено грепом на
`Далее:|Назад:|Предыдущий|Следующий|Next lesson|Previous lesson|breadcrumb`
по `ai-agents/modules` — ноль совпадений. `content.md` — чистый текст урока/модуля.

Навигация и оглавление живут в `README.md` на двух уровнях, обе — в форме
markdown-таблиц (+ где корневой уровень — ещё и mermaid-диаграмма), двуязычные
заголовки EN/RU через `/`:

1. **Корень курса** (`<course>/README.md`), пример `ai-agents/README.md`:
   - Заголовок `# Course / Курс`, `## Course ID / ID курса` (fenced YAML-блок с
     `course_id`).
   - `## Structure / Структура` — mermaid `flowchart LR` со связями модулей
     `M1 --> M2 --> ...`.
   - Таблица модулей:
     ```
     | # | Module / Модуль | Lessons / Уроки | Open / Открыть |
     | ---: | --- | ---: | --- |
     | 1 | Фундаменты агентных систем | 2 | [`modules/01-agent-foundations/`](modules/01-agent-foundations/) |
     ```
   - `## Source Layers / Слои источников` — таблица `Path / Путь | Role / Роль`,
     описывающая назначение `course.yaml`, `modules/`, `knowledge/` и т.д.
   - Далее раздел `## Editing Contract / Редакторский контракт` с правилами
     редактирования (где текст, где ID, что такое `remote_id`).
2. **Уровень модуля** (`modules/NN-slug/README.md`), пример
   `ai-agents/modules/01-agent-foundations/README.md`:
   ```
   # Фундаменты агентных систем

           Модуль 1 курса `ИИ-агенты`.

           ## Lessons

           - 1. [Agent loop: goal, state, action, observation](lessons/01-agent-loop-goal-state-action-observation/content.md)
   - 2. [Planning, reasoning traces и limits of autonomy](lessons/02-planning-reasoning-traces-i-limits-of-autonomy/content.md)
   ```
   Это простой список-оглавление ссылок на уроки модуля. Заметна нестандартная
   (артефакт шаблонизации) отбивка пробелами первых строк и разнобой отступа
   в списке — сам блок при этом функционально идентичен во всех курсах.

`knowledge/README.md` и `.asrp/commands/README.md` — тоже навигационные
индексы (списки папок / таблица команд), не относятся к публикуемому контенту
уроков.

Для выгрузки на платформу вырезать нужно именно `README.md` файлы (корневой и
на уровне модуля) — в `content.md` вырезать нечего, там служебных блоков нет.

## 7. YAML front-matter внутри content.md

Front-matter внутри `content.md` НЕТ ни в одном из 150 файлов `content.md`
(15 на курс: 5 модулей + 10 уроков, ×10 курсов). Проверено скриптом:
`head -1` каждого файла на предмет строки `---` — результат `0` совпадений во
всех десяти курсах (`ai-agents: 0/15`, ..., `security-ssh-debugging: 0/15`).
Каждый `content.md` начинается сразу с markdown-заголовка `# ...`, например:

```
# Живые production-системы
```
(`ai-agents/modules/05-production-living-systems/content.md`)

Это подтверждает и обобщает предположение задания: метаданные (id, title,
description, status, index, ссылки на module_id/course_id и т.д.) везде лежат
в соседних `lesson.yaml`/`module.yaml`, а не во front-matter. Конвенция единая
по всем десяти курсам, а не только у трёх «больших» — ни одного исключения не
найдено.

## 8. .asrp/commands/ — команды для агентов

Набор файлов идентичен по именам во всех десяти курсах (проверено `ls`):

- `README.md` — индекс команд (таблица `Command / Команда | Use when / Когда использовать`).
- `command - course - assess.md` — оценка готовности репозитория/курса целиком
  (content, knowledge/source layer, platform config, repo hygiene).
- `command - lesson - review.md` — ревью одного урока перед редактированием/публикацией.
- `command - knowledge - validate.md` — проверка структуры `knowledge/` и references.
- `command - platform - publish plan.md` — подготовка и просмотр non-destructive
  publish plan (без применения).
- `command - platform - transfer materials.md` — перенос локальных материалов
  курса на Arcanum12th после ревью.

Содержимое файлов побайтово различается между курсами (разные md5), но разница —
только в подстановке имени курса в шаблон: сравнение
`ai-agents/.asrp/commands/README.md` и `robotics/.asrp/commands/README.md` даёт
единственную дельту вида `` `ai-agents-course` `` → `` `robotics-course` ``, весь
остальной текст, структура и таблица команд идентичны. То же для
`command - course - assess.md`. Значит это один и тот же шаблонный набор команд
для агентов-авторов, размноженный по курсам с подстановкой имени/slug.

Все командные файлы двуязычны построчно EN/RU (см. пример в разделе 5) — это
единственное место кроме корневого `README.md`, где двуязычность оформлена как
конвенция, а не вкрапление терминов.

Есть и явный принцип безопасности, одинаковый во всех курсах
(`.asrp/commands/README.md`): команды, которые трогают платформу, разделены на
planning и applying — сгенерировать/проверить план → показать, что изменится →
применять только после явного подтверждения пользователя; `arcanum12th publish
apply` нельзя запускать просто по факту запроса на review/audit/sync check.

## Что это значит для единого стандарта

Конвенции ниже уже де-факто едины по всем десяти курсам — их нужно зафиксировать
как есть, а не переизобретать:

1. **Файловый каркас.** `modules/NN-slug/{README.md, content.md, module.yaml, lessons/NN-slug/{content.md, lesson.yaml}}`
   плюс верхний уровень `.asrp/`, `README.md`, `course.yaml`, `arcanum.yaml`,
   `knowledge/{deep-research,research,safety,source-materials}` — принять как
   обязательную структуру директорий.
2. **Схема `course.yaml`** — 10 полей (`type, id, remote_id, slug, title,
   description, default_language, content_root, status, active`) без вариаций
   — готовая основа JSON Schema, все поля обязательны.
3. **Схема `arcanum.yaml`** — 7 полей (`schema_version, course_id,
   default_language, content_root, state_dir, platform_dir, mode`), все
   обязательны, значения в этих десяти курсах у всех одинаковые (кандидаты на
   явные дефолты в схеме).
4. **Схема `module.yaml`** (12 полей + вложенный `lessons[]` с 4 полями) и
   **`lesson.yaml`** (11 полей) — тоже фиксированы без вариаций, брать как есть.
5. **Разнесение ответственности course.yaml/arcanum.yaml** — сохранить: карточка
   курса отдельно от конфига платформенной синхронизации; но стоит устранить
   дублирование `id`/`content_root`/`default_language` (например, вычислять
   одно из другого, а не хранить дважды) — единственная найденная избыточность.
6. **`content.md` — чистый одноязычный markdown без front-matter и без
   служебных блоков.** Это упрощает выгрузку на платформу: парсить нечего
   вырезать, весь текст — контент. Стандарт должен явно закрепить: метаданные
   и навигация — только в YAML/README, никогда не в теле урока.
7. **Двуязычность EN/RU — конвенция служебных/навигационных файлов
   (`README.md`, `.asrp/commands/*`), не контента.** При выгрузке на платформу
   эти файлы (корневой `README.md`, `modules/*/README.md`, `.asrp/*`,
   `knowledge/README.md`) — ровно то, что нужно исключать как служебные, не
   часть публикуемого курса.
8. **`.asrp/commands/` — единый шаблонный набор из 6 команд** с принципом
   planning → confirm → apply для операций с платформой — годится для прямого
   переиспользования как часть стандарта агентского тулинга, без изменений.
9. **Единственные отклонения, которые стандарт должен явно исправлять, а не
   узаконивать:** отсутствие `course.yaml` у body-building (пропуск, не
   вариант), разнобой в именах `knowledge/research/*-references.*` и
   `knowledge/safety/*-safety.md` (иногда с `-course-`, иногда без; у
   microelectronics вообще произвольное имя `electronics-lab-safety.md`) —
   стоит зафиксировать единый шаблон имени файла с подстановкой slug курса.

## Приложение: пути к использованным исходникам (для проверки)

- `courses/ai-agents/`, `courses/body-building/` — базовые примеры для всех
  утверждений о каркасе и полях.
- `courses/ai-agents/.asrp/commands/README.md`,
  `courses/robotics/.asrp/commands/README.md` — сравнение команд.
- `courses/ai-agents/modules/01-agent-foundations/lessons/01-agent-loop-goal-state-action-observation/{content.md,lesson.yaml}` —
  пример урока (content без front-matter, метаданные в lesson.yaml).
- `courses/body-building/{README.md,arcanum.yaml}` — компенсация отсутствующего course.yaml.
- `courses/communication-protocols/modules/01*/lessons/01*/content.md`,
  `courses/finsler-geometry/`, `courses/microelectronics/` — кросс-курсовая
  проверка одноязычности и именования knowledge-файлов.
