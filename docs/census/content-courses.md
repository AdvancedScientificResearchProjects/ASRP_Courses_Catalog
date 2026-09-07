# Перепись структурных конвенций контентных курсов

Дата: 2026-09-07. Автор переписи: агент Claude (info@asrp.tech).

Это инвентарь, не критика. Курсы: extrasensory, embedded-systems, uap-reverse-engineering, lucid-dreams, tarot.
Критика — в отдельном документе, не повторяется здесь.

Параллельно другой агент пишет docs/census/scaffold-courses.md (курсы-заготовки) — не пересекаемся.

## Краткий вывод

- Front-matter в `content.md` действительно отсутствует у всех пяти курсов (0 из 248 файлов) — но метаданные полностью покрыты параллельными YAML (`course.yaml`/`module.yaml`/`lesson.yaml`/`arcanum.yaml`, ~172 файла), поэтому контракт нужно строить на них, а не изобретать front-matter для 500 md-файлов.
- Базовая YAML-схема (10–12 ключей на уровень) на 100% совпадает по всем пяти курсам; реально расходится только двуязычный контракт (`content_mode`/`content_type` объявлен лишь у 2 из 5) и присутствует лишь в одном месте флаг для выгрузки (`strip_navigation` только у extrasensory).
- Навигационных форм на уровне content.md реально три (HTML-комментарий, markdown-таблица, отсутствие блока), и они группируются не так, как ожидалось: lucid-dreams ближе к extrasensory, uap на lesson-уровне идентичен embedded; заголовок `## Navigation` — не курсовая, а внутрикурсовая особенность одного корпуса uap (`lectures/`).
- Двуязычие устроено в три режима: двойное хранение (extrasensory, embedded — оба «зависли» между интерливом-легаси и раздельными файлами), чистый интерлив без раздельных файлов (uap) и монолингва (lucid-dreams, tarot).
- LFS применяется точечно к одному файлу в одном курсе; остальные ~155 МБ PDF во всех курсах лежат обычными git-объектами — системная, не курс-специфичная задача.
- lucid-dreams и tarot выросли из того же скелета, что и курсы-заготовки, без структурных отличий каркаса; их реальное отличие друг от друга — lucid-dreams переписал module-level content.md вручную, tarot оставил его нетронутым шаблоном.
- Слаги смешивают русский translit и английские термины по предсказуемому механическому паттерну (transliterate русский заголовок, английские термины не трогать) в 3 из 5 курсов — это не хаос, а единый, просто не всегда применяемый до конца, механизм генерации.

Подробности, цитаты и пути к файлам — по каждому из 8 вопросов ниже; сводная таблица «конвенция x курс» и развёрнутые выводы для стандарта — после раздела 8.

## 1. Раскладка каталогов

Базовый каркас общий для всех пяти (и совпадает с каркасом курсов-заготовок, см. §8): `.asrp/commands/` (тулинг агента), `clis/arcanum12th-cli/` (CLI синхронизации с платформой), `knowledge/` (источники/исследования/безопасность), `modules/NN-slug/` (уроки). Поверх этого базового каркаса три из пяти курсов нарастили дополнительные, специфичные для себя верхнеуровневые корпуса:

| Корпус | extrasensory | embedded-systems | uap-reverse-engineering | lucid-dreams | tarot |
| --- | --- | --- | --- | --- | --- |
| `modules/` | да (9) | да (15) | да (6) | да (4) | да (5) |
| `knowledge/` | да (много подпапок, включая `author-voice/`, `glossary/`, `context-packs/`, `videos/`) | да | да (включая `case-studies/`, `claims/`, `uap-reverse-engineering-study/`) | да | да (включая `safety/`) |
| `lectures/` | нет | да | да | нет | нет |
| `labs/` | нет | да | да (16 лаб) | нет | нет |
| `assignments/`, `exams/` | нет | да | да | нет | нет |
| `docs/` (reviews/curriculum/reports) | да (`docs/reviews`) | да | да (шире: `agents/`, `curriculum/`, `platform/`, `reports/`, `research/`, `reviews/`) | нет | нет |
| `projects/`, `readings/`, `sources/` | нет | да (`projects/`, `readings/`, `sources/`) | да (`projects/`, `readings/`, `sources/primary/`) | нет | нет |
| `agents/`, `tools/` | нет | нет | да (`agents/`, `tools/ingest/`) | нет | нет |
| `.github/`, `.githooks/` | да | да (`.github/ISSUE_TEMPLATE`) | нет | нет | нет |
| `threads/`, `Errors/` (курс-специфичные) | да (уникально для extrasensory) | нет | нет | нет | нет |
| `.opencode/` (альтернативный агентный тулинг) | нет | нет | да (уникально для uap) | нет | нет |

Вывод: lucid-dreams и tarot — самые «тонкие» из пяти курсов по верхнеуровневой раскладке — у обоих нет ни одного корпуса сверх базового каркаса `.asrp/clis/knowledge/modules`. embedded-systems и uap-reverse-engineering, напротив, обросли множеством параллельных, не до конца пересекающихся корпусов (`lectures/`+`labs/`+`assignments/`+`exams/`+`docs/`+`sources/` у обоих, плюс уникальные `agents/`+`tools/` только у uap и `.opencode/` только у uap). extrasensory занимает промежуточное положение — у него нет `lectures/labs/assignments`, но есть собственные уникальные корпуса `threads/` и `Errors/`, не встречающиеся больше нигде. Ни один из «лишних» корпусов (`lectures/`, `labs/` и т.д.) не имеет аналога-заготовки в структуре пустых курсов — это означает, что они добавлялись курс-специфично, а не были частью изначального шаблона.

## 2. Полная схема полей YAML (course/module/lesson/arcanum)

Метод: распарсил все `course.yaml` (5), все `module.yaml` (39: 9+15+6+4+5), все `lesson.yaml` (123: 40+52+14+7+10) и все `arcanum.yaml` (5) в пяти курсах, объединил ключи. Скрипт — `/tmp/census/keys.py` (не в репозитории).

### course.yaml (1 файл на курс, в корне курса)

| Ключ | В скольких курсах | Тип | Пример |
| --- | --- | --- | --- |
| type | 5/5 | str | `course` |
| id | 5/5 | str (UUID) | `563a5377-6652-4c40-887c-90fba98c9c37` |
| remote_id | 5/5 | None (всегда пусто) | `null` |
| slug | 5/5 | str | `tarot-course` |
| title | 5/5 | str | — |
| description | 5/5 | str | — |
| default_language | 5/5 | str | `ru` |
| content_root | 5/5 | str | `modules` |
| status | 5/5 | str | `draft` |
| active | 5/5 | bool | `true` |
| level | 1/5 (embedded-systems) | str | `MIT_advanced_undergraduate_to_graduate` |
| evidence_posture | 1/5 (embedded-systems) | str | `source_first_vendor_docs_standards_and_reproducible_labs` |

Обязательных де-факто (100%) полей 10, расходящихся — 2, оба только у embedded-systems и оба не структурные (не влияют на выгрузку), а описательные метаданные уровня курса.

### module.yaml (по одному на модуль)

| Ключ | В скольких курсах | Тип | Пример |
| --- | --- | --- | --- |
| type | 5/5 | str | `module` |
| id | 5/5 | str (UUID) | — |
| remote_id | 5/5 | str или None | — |
| course_id | 5/5 | str (UUID) | — |
| index | 5/5 | int | `1` |
| title | 5/5 | str | — |
| description | 5/5 | str | — |
| source_path | 5/5 | str | `content.md` (extrasensory: местами `README.md`) |
| status | 5/5 | str | `draft` |
| active | 5/5 | bool | `true` |
| slug | 5/5 | str | — |
| lessons | 5/5 | list[dict{id, index, path, slug}] | — |
| thread_id | 4/5 (нет в extrasensory) | None | `null` |
| content_type | 2/5 (extrasensory, embedded-systems) | str | `md` |
| content_mode | 2/5 (extrasensory, embedded-systems) | str | `separate_files` |
| availability_date | 1/5 (embedded-systems) | str (дата) | `'2026-09-10'` |
| available_by_date | 1/5 (embedded-systems) | bool | `true` |
| available_by_prev_completed | 1/5 (embedded-systems) | bool | `false` |
| outputs | 1/5 (embedded-systems) | list[str] | — |
| weeks | 1/5 (embedded-systems) | list[int] | `[6, 9]` |

Обязательных де-факто — 12 (включая вложенный `lessons[]`). Реально расходящееся: `content_type`/`content_mode` есть только у extrasensory и embedded-systems — у uap, lucid-dreams, tarot режим двуязычия/формата в module.yaml **не декларируется вообще**, хотя различия в разметке content.md всё равно существуют (см. §4). embedded-systems — единственный курс с полями планирования (`availability_date`, `weeks`, `outputs`) — это учебно-организационные, не структурные поля.

### lesson.yaml (по одному на урок)

| Ключ | В скольких курсах | Тип | Пример |
| --- | --- | --- | --- |
| type | 5/5 | str | `lesson` |
| id | 5/5 | str (UUID) | — |
| module_id | 5/5 | str (UUID) | — |
| index | 5/5 | int | `1` |
| title | 5/5 | str | — |
| source_path | 5/5 | str | `content.md` |
| status | 5/5 | str | `draft` |
| active | 5/5 | bool | `true` |
| slug | 5/5 | str | — |
| remote_id | 5/5 | str или None | — |
| description | 4/5 (нет у extrasensory) | str | `'Урок 1'` |
| content_type | 2/5 (extrasensory, embedded-systems) | str | `md` |
| content_mode | 2/5 (extrasensory, embedded-systems) | str | `separate_files` |

Это ключевая находка для контракта: **у extrasensory и embedded-systems (2 из 5) `lesson.yaml` явно объявляет `content_mode: separate_files`; у uap-reverse-engineering, lucid-dreams и tarot (3 из 5) поле `content_mode` в lesson.yaml вообще отсутствует** — то есть режим двуязычия там не задокументирован декларативно ни в одном YAML, несмотря на то что физически он есть (см. §4). Отсутствие поля — не значит "режим не separate_files", это значит "поле никогда не вводилось для этих трёх курсов".

### arcanum.yaml (1 файл на курс, в корне курса — служебный, для CLI-синхронизации с платформой)

| Ключ | В скольких курсах | Тип | Пример |
| --- | --- | --- | --- |
| schema_version | 5/5 | int | `1` |
| course_id | 5/5 | str (UUID) | — |
| default_language | 5/5 | str | `ru` |
| content_root | 5/5 | str | `modules` |
| state_dir | 5/5 | str | `.arcanum` |
| platform_dir | 5/5 | str | `platform/arcanum` |
| mode | 5/5 | str | `non-destructive` |
| languages | 2/5 (extrasensory, embedded-systems) | list[str] | `[ru, en]` |
| language_ids | 2/5 (extrasensory, embedded-systems) | dict | `{ru: 2, en: 1}` |
| strip_navigation | 1/5 (только extrasensory) | bool | `true` |

**Важная находка**: `extrasensory/arcanum.yaml` содержит `strip_navigation: true` — то есть у одного курса уже существует декларативный флаг «резать навигационные блоки при выгрузке на платформу». У остальных четырёх курсов этого поля нет вовсе (не `false`, а отсутствует). Это прямо релевантно задаче «вырезать лишнее при выгрузке»: инструментарий для этого уже частично существует, вопрос стандартизации — не изобрести механизм, а унифицировать и включить его для всех курсов.

### Итог по разделу 2

Базовая схема (type/id/slug/title/description/status/active + FK-поля) — единообразна на 100% по всем пяти курсам на всех четырёх уровнях. Расхождения группируются в три категории: (а) декоративные метаданные конкретного курса (level, evidence_posture, weeks — не мешают единому контракту, просто игнорируются остальными), (б) двуязычный контракт `content_type`/`content_mode`/`languages`/`language_ids` — реально расходится 2 vs 3 курса, и именно это должно стать обязательным полем в JSON Schema, а не опциональным, (в) единичный флаг `strip_navigation` — кандидат стать обязательным полем arcanum-контракта.

## 3. Front-matter в content.md

**Ответ: front-matter (YAML-блок `---...---` в начале файла) отсутствует в 100% content.md во всех пяти курсах.** Проверено программно: для каждого `content.md` во всех пяти курсах (85+117+20+11+15 = 248 файлов) прочитана первая строка — ни одна не равна `---`.

```
extrasensory: content.md starting with '---' front matter: 0
embedded-systems: content.md starting with '---' front matter: 0
uap-reverse-engineering: content.md starting with '---' front matter: 0
lucid-dreams: content.md starting with '---' front matter: 0
tarot: content.md starting with '---' front matter: 0
```

Это подтверждает исходную запись инвентаря (0 из ~500 md-файлов — точнее, 0 из 248 `content.md`, плюс отдельно 0 из `contents/ru.md`/`en.md` у extrasensory/embedded, см. §4).

Метаданные урока реально лежат **не во front-matter**, а в соседнем файле `lesson.yaml` в той же директории — он существует один-в-один с каждым уроком:

| Курс | lesson.yaml | content.md |
| --- | --- | --- |
| extrasensory | 40 | 85 (40 lesson + 45 module/прочие) |
| embedded-systems | 52 | 117 |
| uap-reverse-engineering | 14 | 20 |
| lucid-dreams | 7 | 11 |
| tarot | 10 | 15 |

Число `lesson.yaml` совпадает с заявленным числом уроков по курсам (52/40/14/7/10) — подтверждено. Разница между числом `lesson.yaml` и числом `content.md` объясняется тем, что `content.md` существует также на уровне модуля (module-level content.md, без сопровождающего lesson.yaml — там метаданные модуля лежат в `module.yaml`) и что у extrasensory/embedded content.md продублирован в `contents/ru.md`+`contents/en.md` (см. §4).

**Вывод: контракт front-matter, выведенный в исходном инвентаре из «0 front-matter», в целом корректен по факту (front-matter действительно нигде не используется), но неверен по интерпретации «значит, метаданные негде взять» — метаданные полностью покрыты соседними `lesson.yaml`/`module.yaml`/`course.yaml`/`arcanum.yaml` по единой схеме (см. §2). Мигрировать нужно не 500 md-файлов, вставляя в них front-matter, а нормализовать уже существующие ~172 YAML-файла (5 course + 39 module + 123 lesson + 5 arcanum) под единую JSON Schema — на порядок меньший объём работы.**

## 4. Двуязычные режимы

Три реально существующих режима, а не «пять разных»:

### extrasensory — оба режима одновременно (переходное состояние, задокументировано как таковое)

Каждый урок содержит одновременно: интерлив-двуязычный `content.md` (объявлен legacy) и раздельные `contents/ru.md` + `contents/en.md` (объявлены авторитетными). Цитата из `extrasensory/modules/README.md:1-9`:
> «Each module contains `module.yaml`, a module `README.md`, and lesson folders with `lesson.yaml` and authoritative `contents/ru.md` + `contents/en.md` files. A root `content.md` may remain as a legacy audit snapshot only.»

Пример разметки `content.md` (интерлив, EN/RU в одной строке через « / »), `extrasensory/.../content.md:1`:
```
# Lesson 1 / Урок 1 — Tradition of the Origin of Magic / Предание происхождения Магии
```
Пример `contents/ru.md` (монолингва, шапка урезана до русской части), `.../contents/ru.md:1`:
```
# Предание происхождения Магии
```
`lesson.yaml` декларирует `content_mode: separate_files` — то есть YAML уже описывает целевой (raздельный) режим, а не фактическое двойное состояние файлов на диске.

### embedded-systems — та же двойственность, но без явного disclaimer'а

`content.md` — интерлив-двуязычный, каждое предложение/заголовок дан на двух языках через « / »: `embedded-systems/.../content.md:1`:
```
# MCU Map: CPU, Memory Map, Interrupts, Peripherals / Карта MCU: ядро, карта памяти, прерывания, периферия
```
Параллельно существуют `contents/ru.md` и `contents/en.md` — при сверке первых строк это **производный, де-интерливленный** сплит того же текста (заголовок и NAV в `ru.md` урезаны до русской половины). `lesson.yaml` тоже декларирует `content_mode: separate_files`, как у extrasensory, но `embedded-systems/modules/README.md` не содержит аналогичного disclaimer'а про legacy-статус `content.md` — то есть у embedded то же фактическое двоение файлов, но без явной документированной политики, какой файл главный. `source_path` в `lesson.yaml`/`module.yaml` у обоих курсов всегда указывает на `content.md`, а не на `contents/ru.md` — то есть система синхронизации формально по-прежнему считает источником интерлив-файл, несмотря на `content_mode: separate_files`.

### uap-reverse-engineering — только интерлив, без раздельных файлов

Один `content.md` на урок/модуль, двуязычный интерлив как у embedded (по предложению/абзацу через « / »), `contents/` директорий нет вообще (`find uap-reverse-engineering -type d -name contents` → пусто). Пример (`uap-reverse-engineering/modules/01-evidence-safety-frame/content.md:8-11`):
```
This module teaches the first discipline of UAP reverse engineering...
Этот модуль задает первую дисциплину реверс-инжиниринга UAP...
```
Здесь интерлив не построчный «EN / RU» в одном предложении, а абзац-за-абзацем (EN-абзац, затем RU-абзац) — третий подвариант интерлива внутри одного корпуса, отличный от построчного стиля embedded/extrasensory. Баланс языков смещён: примерно равные по объёму абзацы, но заголовки почти всегда двуязычные через « / », а сноски/термины часто только на английском.

### lucid-dreams — монолингва (только русский), без раздельных файлов

`contents/` директорий нет. Тело урока полностью на русском; двуязычны только служебные метки — заголовок и слово «Navigation» (`lucid-dreams/.../content.md:1,8`):
```
# Lesson 1 / Урок 1 — Что такое осознанный сон
...
## Navigation / Навигация
```
Основной текст (например, «Искусство сновидения начинается с осознанного сна...») — только на русском, без английской версии вообще. Это **не двуязычный курс по содержанию**, двуязычны только ярлыки навигации/шапки, унаследованные от общего шаблона.

### tarot — монолингва (только русский), полностью без двуязычных меток

`contents/` нет. Заголовки, шапка, навигация (которой нет, см. §5) — всё по-русски, без единого английского слова даже в лейблах. Пример (`tarot/.../content.md:1`):
```
# Историческая карта колод, игр и эзотерических интерпретаций
```
Это самый «чистый» монолингвальный курс из пяти — в отличие от lucid-dreams, где двуязычные ярлыки остались как след общего шаблона.

### Вывод по разделу 4

Реальных режимов — три: (1) двойное хранение — интерлив `content.md` + раздельные `contents/ru.md`/`en.md` одновременно (extrasensory, embedded-systems — оба в переходном состоянии, но с разной степенью документированности перехода); (2) только интерлив, без раздельных файлов (uap, при этом с двумя разными стилями интерлива — построчным на lesson-уровне и абзацным на module-уровне); (3) монолингва (lucid-dreams, tarot — с разной степенью «протекания» двуязычных лейблов из общего шаблона). Ни один из пяти курсов не хранит **только** `contents/ru.md`+`en.md` без legacy `content.md` — то есть заявленный в задаче переход extrasensory «на contents/ru.md + en.md» пока не завершён физически, несмотря на то что он завершён декларативно в README и в `lesson.yaml.content_mode`.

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

Общее для всех пяти курсов: двузначный числовой префикс `NN-` у модулей и (внутри модуля, с рестартом нумерации на каждый модуль) у уроков — `01-`, `02-`, ... Никаких трёхзначных или произвольных номеров не встречено.

### Язык слага: два курса — translit, три — смешанный translit+английский

| Курс | Модули | Уроки |
| --- | --- | --- |
| extrasensory | чистый русский translit (`02-kasty-i-evolyutsiya-soznaniya`) | чистый translit (`01-tochka-sborki-po-chakram`), одно исключение — есть урок `00-predanie-proiskhozhdeniya-magii` с нулевым префиксом (единственный `00-` во всех пяти курсах, нарушает паттерн «нумерация с 01») |
| lucid-dreams | чистый translit (`03-vhod-v-osoznannyy-son`) | чистый translit, с редкими вкраплениями английских акронимов техник (`01-wbtb-i-gipnagogiya`, `02-probuzhdeniya-i-mild`) |
| embedded-systems | английские слаги (`06-qnx-deep-case`) | смешанные: английские термины + русские связки через translit `i` (= «и») — например `01-cmake-make-cross-compilation-i-artifacts`, `01-standartizaciya-i-obektnaya-model-tkernel` |
| uap-reverse-engineering | английские слаги (`02-observation-sensor-forensics`) | тот же смешанный паттерн: `01-chto-takoe-uap-observation-claim-hypothesis`, `02-metamaterials-debris-claims-i-vosproizvodimost-analiza` |
| tarot | английские слаги (`02-semiotics-symbol-systems`) | тот же смешанный паттерн: `01-istoricheskaya-karta-kolod-igr-i-ezotericheskih-interpretatsiy` (чистый translit), но `02-evidence-ladder-chto-yavlyaetsya-faktom-gipotezoy-i-prakticheskoy-ramkoy` (смешанный) — внутри одного курса встречаются оба варианта |

### Вывод по разделу 6

Единообразие внутри курса — частичное, не полное ни у одного из пяти: у extrasensory/lucid-dreams модуль и урок совпадают по стилю (чистый translit), но у extrasensory есть аномальный `00-`-префикс. У embedded/uap/tarot модуль называется по-английски, а урок — смесью английского термина с русскими связующими словами через translit «i» (`-i-`) — то есть слаг явно собирается из русскоязычного названия темы автоматическим транслитом, в котором английские технические термины остаются нетронутыми, а связки типа «и», «что», «как» — транслитерируются. Это единый механический паттерн генерации слагов (видимо, из русского заголовка), общий для 3 из 5 курсов, а не три независимых расхождения.

## 7. Крупные бинарники и LFS

Проверено через `.gitattributes` каждого курса и подсчёт PDF.

| Курс | PDF-файлов | Общий вес PDF | Под LFS | `.gitattributes` |
| --- | --- | --- | --- | --- |
| extrasensory | 78 | 447 МБ | 1 из 78 (`SRC-003_rhine...dli-scan.pdf`, 162 МБ) | 1 правило, точечное на конкретный файл, не по маске `*.pdf` |
| embedded-systems | 0 | — | — (нет .gitattributes) | нет |
| uap-reverse-engineering | 1 | 2.4 МБ | нет | нет |
| lucid-dreams | 24 | 21 МБ | нет | нет |
| tarot | 0 | — | — (нет .gitattributes) | нет |

Все PDF, кроме одного файла в extrasensory, закоммичены как обычные git-blob'ы, не через LFS — включая 44 МБ и 23 МБ файлы в extrasensory (`SRC-150_richet...`, `SRC-004_rhine-1937...`), которые крупнее многих типичных порогов для LFS-миграции, но не отслеживаются `.gitattributes`. Правило LFS в extrasensory не масочное (`*.pdf filter=lfs`), а точечное — прописан один конкретный путь; то есть даже внутри extrasensory нет автоматической политики «PDF ⇒ LFS», кто-то вручную добавил один файл.

Расположение бинарников: у extrasensory — `knowledge/research/areas/*/papers/` и `.../private-only/books/`; у lucid-dreams — та же структура `knowledge/research/areas/*/papers/*.pdf` (например `lucid-dreams/knowledge/research/areas/06-stimulation-two-way/papers/SRC-027_konkoly-2021-real-time-dialogue.pdf`, 2.3 МБ) — то есть **общая конвенция расположения источников** (`knowledge/research/areas/<NN-topic>/papers/SRC-NNN_*.pdf`), но без общей политики LFS. У uap единственный PDF лежит вне `knowledge/` — в `sources/primary/HAL5-Dec2018-Talk-AntiGravity.pdf` (2.4 МБ), это отдельный корпус `sources/`, которого нет у lucid-dreams/tarot.

Отдельно у lucid-dreams и tarot встречается непдфный крупный бинарник иного типа — экспортированный JSON-снапшот платформы: `lucid-dreams/knowledge/platform-snapshot/backup-export/_raw/tables/documents_content.json` (2.2 МБ) и `tarot/knowledge/platform-snapshot/backup-export/_raw/tables/lessons_content.json` (903 КБ) — это не source-материалы курса, а служебный бэкап данных платформы, лежащий внутри репозитория контента; ни один из пяти курсов не выносит такие снапшоты в LFS или `.gitignore`.

**Вывод**: LFS-политики как таковой нет ни в одном из пяти курсов — есть один случайный, ручной, точечный LFS-трек в extrasensory. Остальные 133 МБ (44+23+21+19+19+18 МБ и мельче) PDF в extrasensory и все 21 МБ PDF в lucid-dreams при клонировании репозитория тянутся полным весом в обычный git-объект. Это системная проблема веса репозитория, не специфичная для одного курса — при выработке единого стандарта нужна маска `*.pdf filter=lfs` (и, возможно, `*.json` для backup-export) на уровне хаба или единого `.gitattributes`, а не точечные правки.

## 8. lucid-dreams / tarot vs каркас курсов-заготовок

Для сравнения использован курс-заготовка `ai-agents` (без реального авторского контента, один из курсов, которые разбирает параллельный агент в `scaffold-courses.md`) — сравнение только для целей этого пункта, не пересекается с чужим разделом.

### Каркас (`.asrp/`, `clis/`, `knowledge/`, `modules/`) — тот же самый

И у lucid-dreams, и у tarot верхнеуровневая раскладка идентична каркасу курса-заготовки: `.asrp/commands/`, `clis/arcanum12th-cli/`, `knowledge/{arcanum12th-documents,asrp.media-documents,deep-research,research,source-materials,...}`, `modules/NN-slug/{module.yaml,README.md,content.md,lessons/*}`. Файлы `.asrp/*.md` в tarot и в `ai-agents` совпадают по именам один-в-один (`architecture.md`, `best-practices.md`, `context.md`, `start-agent.md`, `commands/command - course - assess.md` и т.д.), но различаются по содержимому (курс-специфичная настройка тулинга) — то есть это действительно общий шаблон, растиражированный на все курсы, включая заготовки.

Ни lucid-dreams, ни tarot **не завели** дополнительных корпусов вроде `lectures/`, `labs/`, `assignments/`, `exams/`, `docs/`, `projects/`, `sources/`, которые есть у embedded-systems и uap-reverse-engineering. У обоих курсов из этого задания состав каталогов на одном уровне сложности с заготовкой — просто `modules/` + `knowledge/` + `.asrp/` + `clis/`, без надстроек.

### Заполненность `knowledge/` — реально выросли за пределы заготовки

| Курс | Файлов в `knowledge/` |
| --- | --- |
| ai-agents (заготовка) | 12 |
| tarot | 131 |
| lucid-dreams | 231 |

По этому измерению lucid-dreams и tarot далеко ушли от заготовки — `knowledge/research/areas/` наполнен настоящими PDF/статьями (см. §7), есть `knowledge/safety/`, `knowledge/practices/` (не встречается в заготовке `ai-agents`).

### Но: module-level `content.md` у tarot — недописанный шаблон, у lucid-dreams — переписан

Ключевая находка: **все 5 module-level `content.md` в tarot побайтово совпадают со scaffold-текстом курса-заготовки, кроме заголовка H1.** Пример — единственная разница между `tarot/modules/01-history-evidence-boundaries/content.md` и `ai-agents/modules/01-agent-foundations/content.md`:
```
1c1
< # История и границы исследования
---
> # Фундаменты агентных систем
```
Остальной текст («## Цель / Сформировать у ученика рабочую карту темы... / ## Результат / ... / ## Source Guidance / ...») идентичен слово в слово. Это значит, что у tarot **никто не заполнил module-level content.md реальным текстом** — весь реальный контент модуля лежит только в lesson-level `content.md` (см. §3, §5), а модульный файл — технический остаток генерации курса из шаблона.

У lucid-dreams module-level `content.md`, напротив, переписан вручную и не содержит шаблонной фразы вообще (0 совпадений по всем 5 курсам с полным контентом, кроме tarot). Пример (`lucid-dreams/modules/02-bazovye-navyki-osoznaniya/content.md`, полностью):
```
# Базовые навыки осознания

Модуль переводит практику осознанных снов в дневную тренировку внимания:
проверки реальности, память намерения, работа с признаками сна и подготовка к
MILD.

Фокус модуля — качество осознанного вопроса, а не механическое повторение
ритуалов.
```

Дополнительно: `module.yaml.description` у embedded-systems (15/15) и uap-reverse-engineering (6/6) — тоже шаблонное авто-поле вида `Модуль курса: <title>` (просто повторяет title), у tarot — такой же паттерн (5/5), а у extrasensory и lucid-dreams `description` — авторский текст, не шаблон. То есть шаблонность `description` в module.yaml — отдельная от module-level `content.md` ось, и по ней tarot попадает в одну группу с embedded/uap, а не с lucid-dreams.

### Вывод по разделу 8

lucid-dreams и tarot оба выросли из одного и того же скелета курса-заготовки (`.asrp/`, `clis/`, `knowledge/`, `modules/`), никаких структурных отличий каркаса от заготовки нет — просто `knowledge/` и lesson-level `content.md` реально наполнены. Разница между ними самими: у lucid-dreams module-level `content.md` дописан вручную, у tarot — остался нетронутым шаблоном («Сформировать у ученика рабочую карту темы...» — тот же самый, слово в слово, текст, что и у пустых курсов-заготовок). Это значит, что при выгрузке tarot на платформу нужно либо переписать 5 module-level content.md, либо явно решить не показывать их и полагаться только на README.md модуля (который у tarot уже кастомный).

## Сводная таблица «конвенция x курс»

| Конвенция | extrasensory | embedded-systems | uap-reverse-engineering | lucid-dreams | tarot |
| --- | --- | --- | --- | --- | --- |
| Доп. корпуса сверх `.asrp/clis/knowledge/modules` | `threads/`, `Errors/`, `docs/`, `.github/`, `.githooks/` | `lectures/`, `labs/`, `assignments/`, `exams/`, `docs/`, `projects/`, `readings/`, `sources/`, `templates/`, `.github/` | `lectures/`, `labs/`, `assignments/`, `exams/`, `docs/`, `agents/`, `tools/`, `projects/`, `readings/`, `sources/`, `.opencode/` | нет (только базовый каркас) | нет (только базовый каркас) |
| `course.yaml` расширения | нет | `level`, `evidence_posture` | нет | нет | нет |
| `module.yaml`: `content_type`/`content_mode` | есть (`separate_files`) | есть (`separate_files`) | нет поля вообще | нет поля вообще | нет поля вообще |
| `module.yaml`: планирование (`weeks`, `availability_date`, `outputs`) | нет | есть (только тут) | нет | нет | нет |
| `module.yaml.description`: авторский текст или шаблон `Модуль курса: <title>` | авторский | шаблон (15/15) | авторский | авторский | шаблон (5/5) |
| `lesson.yaml`: `content_mode` | `separate_files` | `separate_files` | поля нет | поля нет | поля нет |
| Front-matter в `content.md` | нет (0/85) | нет (0/117) | нет (0/20) | нет (0/11) | нет (0/15) |
| `contents/ru.md` + `en.md` рядом с `content.md` | да, обе формы одновременно | да, обе формы одновременно | нет | нет | нет |
| `content.md` объявлен legacy в README | да, явно (`modules/README.md`) | нет явного disclaimer'а (тот же факт, но не задокументирован) | н/п | н/п | н/п |
| Двуязычный режим тела урока | интерлив (легаси) + раздельные файлы | интерлив + раздельные файлы | интерлив (построчно на lesson, абзацами на module) | монолингва RU (с двуязычными ярлыками) | монолингва RU (без двуязычных ярлыков) |
| Навигация в lesson `content.md` | `## Navigation` + таблица (24/85) и `<!--NAV-TOP-->` (16/85) — обе формы | `<!--NAV-TOP-->` (52/117) | `<!--NAV-TOP-->` на lesson (14/14), нет на module | `## Navigation` + таблица (7/7, все уроки) | нет вообще (0/15) |
| `## Navigation`-заголовок вне modules/ | нет | нет | да, в `lectures/` (9 файлов) — отдельный корпус | нет | нет |
| Оглавление | `modules/<N>/README.md` | `modules/<N>/README.md` | `modules/<N>/README.md` | `modules/<N>/README.md` | `modules/<N>/README.md` |
| Safety/provenance-блок в конце урока | шапка (Source Material/Evidence Frame) | нет явного маркера | ссылки на `patent-corpus.md` внутритекстово | `## Безопасность` + ссылка на `knowledge/practices/SAFETY-*.md` | `## Безопасность` + ссылка на `knowledge/safety/*.md`, плюс инлайн-сноски `[REF-NNN]` |
| `arcanum.yaml`: `strip_navigation` | `true` (единственный) | поля нет | поля нет | поля нет | поля нет |
| Слаг модулей | русский translit | английский | английский | русский translit | английский |
| Слаг уроков | чистый translit (+ аномальный `00-`) | смешанный (англ. термин + translit-связки) | смешанный | чистый translit | смешанный (не всегда — иногда чистый translit) |
| PDF под LFS | 1 из 78 (точечно) | 0 из 0 | 0 из 1 | 0 из 24 | 0 из 0 |
| `content.md` на module-уровне — авторский или шаблон-заготовка | авторский | авторский | авторский | авторский (переписан) | **шаблон**, слово в слово как у пустых курсов-заготовок (5/5) |
| `homework/` каталог у уроков | да | да | нет | нет | нет |

## Что это значит для единого стандарта

### Расхождения настоящие — требуют решения и, возможно, миграции

1. **Двуязычный режим тела урока — три реально разных режима**, не декларируемых единообразно: интерлив+раздельные файлы одновременно (extrasensory, embedded), чистый интерлив без раздельных файлов (uap), монолингва (lucid-dreams, tarot). Единый стандарт должен явно зафиксировать один целевой режим (скорее всего — раздельные `contents/<lang>.md`, к которому уже декларативно тяготеют extrasensory/embedded) и написать конвертер для uap (интерлив → раздельные) и решение для lucid-dreams/tarot (оставить монолингвой с явным `languages: [ru]` или переводить).
2. **`content_mode`/`content_type` в `module.yaml`/`lesson.yaml` объявлены только у 2 из 5 курсов** (extrasensory, embedded) — у остальных трёх поле физически отсутствует, а не равно другому значению. Это надо ввести как обязательное поле схемы для всех пяти, с явным значением, соответствующим фактическому состоянию файлов на диске (не декларативной цели).
3. **Навигационные блоки в `content.md` — минимум три несовместимые формы на уровне уроков** (`<!--NAV-TOP-->`, таблица под `## Navigation`, отсутствие блока), и они не выстраиваются по курсам один-в-один: extrasensory использует обе HTML- и табличную форму внутри себя; lucid-dreams структурно ближе к extrasensory (таблица), а не к соседнему по объёму tarot (ничего). Нужно выбрать одну форму (скорее HTML-комментарий `<!--NAV-TOP-->`/`<!--/NAV-TOP-->` — она единственная маркирует границы блока машиночитаемо, что критично для задачи «вырезать лишнее при выгрузке») и мигрировать под неё все content.md, либо явно перенести всю навигацию из content.md в module-level README (уже единообразный оглавительный слой) и вовсе убрать её из content.md.
4. **`strip_navigation` в `arcanum.yaml` объявлен только в extrasensory** — при унификации навигационной разметки этот флаг (или его аналог) стоит сделать обязательным полем контракта `arcanum.yaml` для всех пяти курсов, а не точечным решением одного курса.
5. **LFS не применяется системно нигде** — единственный LFS-трек в extrasensory точечный, не масочный; 133+ МБ PDF в extrasensory и 21 МБ в lucid-dreams лежат обычными git-объектами. Нужна единая политика (маска `*.pdf filter=lfs diff=lfs merge=lfs -text` в `.gitattributes` каждого курса или на уровне хаба), это реальный технический долг, не связанный с форматом контента.
6. **Слаги модулей/уроков смешивают английский, русский translit и связки** непоследовательно даже внутри одного курса (tarot: и чистый translit, и смешанный в соседних уроках). Если платформе нужны предсказуемые URL/пути, потребуется либо канонизировать существующие слаги, либо явно принять смешанный стиль как норму (он логически объясним — механическая транслитерация русского заголовка с сохранением английских терминов) и закрепить его в описании стандарта, а не считать браком.
7. **module-level `content.md` в tarot — незаполненный шаблон**, слово в слово совпадающий с текстом пустых курсов-заготовок (кроме заголовка). Перед выгрузкой tarot на платформу нужно либо дописать 5 текстов, либо явно решить не выгружать module-level content.md вообще (README.md модуля уже кастомный и достаточен как оглавление).
8. **`homework/` есть только у extrasensory и embedded** (0 у остальных трёх) — если стандарт предполагает единый тип «домашнее задание» на платформе, для uap/lucid-dreams/tarot это отсутствующий, а не просто иначе оформленный, слой контента.

### Что мы приняли за расхождение, а расхождения на самом деле нет (или оно ложное)

1. **Front-matter отсутствует везде одинаково (0 из 248 `content.md` во всех пяти курсах)** — здесь исходный инвентарь прав по факту, но вывод «нужен front-matter contract» **не следует** из этого факта: метаданные полностью и единообразно покрыты соседними `course.yaml`/`module.yaml`/`lesson.yaml`/`arcanum.yaml` по общей базовой схеме (10–12 ключей на уровне, совпадение 100% по всем пяти курсам). **Мигрировать нужно не ~500 md-файлов, а нормализовать уже существующие ~172 YAML-файла под единую JSON Schema — на порядок меньший объём работы, чем предполагала первоначальная формулировка задачи.**
2. **«uap использует заголовок `## Navigation`, в отличие от embedded с `<!--NAV-TOP-->`»** — неверно на уровне `modules/`: на lesson-уровне uap использует ровно ту же форму `<!--NAV-TOP-->`, что и embedded. Заголовок `## Navigation` в uap реально существует, но только в отдельном, вне-модульном корпусе `lectures/` — это внутрикурсовое расхождение между двумя корпусами одного курса, а не межкурсовая несовместимость трёх форматов.
3. **Базовая схема YAML-полей (`type/id/slug/title/description/status/active` + FK) не расходится вообще** — 100% совпадение по всем пяти курсам на всех четырёх уровнях (course/module/lesson/arcanum). Расхождения, которые есть (`level`, `evidence_posture`, `weeks`, `availability_date`), — декоративные метаданные конкретных курсов, не мешающие общей схеме; их можно оставить необязательными расширениями, не переделывая ядро контракта.
4. **Каркас каталогов lucid-dreams и tarot не «иначе устроен»**, чем у курсов-заготовок — это тот же самый шаблон (`.asrp/`, `clis/`, `knowledge/`, `modules/`), просто реально наполненный контентом и источниками. Дополнительные корпуса (`lectures/`, `labs/` и т.п.) — не часть базового шаблона ни для одного курса, включая embedded/uap; это добавленные курс-специфичные надстройки, а не элемент общей заготовки, который lucid-dreams/tarot «не осилили».
5. **Оглавление устроено одинаково во всех пяти курсах** (`modules/<N>/README.md` со списком уроков) — это не точка расхождения вообще, несмотря на то что навигация *внутри* content.md расходится сильно.

## Краткий вывод

- Front-matter в `content.md` действительно отсутствует у всех пяти курсов (0 из 248 файлов) — но метаданные полностью покрыты параллельными YAML (`course.yaml`/`module.yaml`/`lesson.yaml`/`arcanum.yaml`, ~172 файла), поэтому контракт нужно строить на них, а не изобретать front-matter для 500 md-файлов.
- Базовая YAML-схема (10–12 ключей на уровень) на 100% совпадает по всем пяти курсам; реально расходится только двуязычный контракт (`content_mode`/`content_type` объявлен лишь у 2 из 5) и присутствует лишь в одном месте флаг для выгрузки (`strip_navigation` только у extrasensory).
- Навигационных форм на уровне content.md реально три (HTML-комментарий, markdown-таблица, отсутствие блока), и они группируются не так, как ожидалось: lucid-dreams ближе к extrasensory, uap на lesson-уровне идентичен embedded; заголовок `## Navigation` — не курсовая, а внутрикурсовая особенность одного корпуса uap (`lectures/`).
- Двуязычие устроено в три режима: двойное хранение (extrasensory, embedded — оба «зависли» между интерливом-легаси и раздельными файлами), чистый интерлив без раздельных файлов (uap) и монолингва (lucid-dreams, tarot).
- LFS применяется точечно к одному файлу в одном курсе; остальные ~155 МБ PDF во всех курсах лежат обычными git-объектами — системная, не курс-специфичная задача.
- lucid-dreams и tarot выросли из того же скелета, что и курсы-заготовки, без структурных отличий каркаса; их реальное отличие друг от друга — lucid-dreams переписал module-level content.md вручную, tarot оставил его нетронутым шаблоном.
- Слаги смешивают русский translit и английские термины по предсказуемому механическому паттерну (transliterate русский заголовок, английские термины не трогать) в 3 из 5 курсов — это не хаос, а единый, просто не всегда применяемый до конца, механизм генерации.
