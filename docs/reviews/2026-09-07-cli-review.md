# Состязательный разбор arcanum12th-cli на реальных курсах (2026-09-07)

Объект: `/cores/arcanum12th-core/app/course-cli` (arcanum12th-cli) и `/cores/arcanum12th-core/course-kit`.
Данные: три реальных курса в `courses/` хаба (extrasensory, embedded-systems, uap-reverse-engineering).
Метод: чтение кода + фактические прогоны функций на реальных файлах. Ничего в сеть и на платформу не отправлялось.

## Краткое резюме

_не проверено_

## 1. strip_navigation

### Как устроено

Вся логика — 20 строк, две регулярки и один вызов:

- `course-cli/src/course_folder.py:29-31` — `_NAV_COMMENT_BLOCK_RE = re.compile(r"<!--NAV-(\w+)-->.*?<!--/NAV-\1-->\n?", re.DOTALL)`
- `course-cli/src/course_folder.py:36-39` — `_NAV_HEADING_BLOCK_RE = re.compile(r"^## (?:Navigation|Навигация)\s*$\n.*?(?=^## |^---\s*$|\Z)", re.DOTALL | re.MULTILINE)`
- `course-cli/src/course_folder.py:42-61` — `strip_navigation_block()`: применяет обе регулярки, затем схлопывает `\n{3,}` → `\n\n` и `strip("\n")`.
- `course-cli/src/course_folder.py:2986-2987` — применяется **после** чтения/сплита, ко всем языкам разом.
- `course-cli/src/course_folder.py:2402-2407` — `_resolve_strip_navigation()`: `bool(config.get("strip_navigation", False))`. **По умолчанию выключено.**

Итого распознаётся ровно ДВЕ конвенции. Третьей (markdown-таблица) не существует в коде.

### Поведение на трёх конвенциях — проверено фактически

Флаг в реальных курсах (`grep strip_navigation courses/*/arcanum.yaml`):

| курс | `strip_navigation` |
|---|---|
| extrasensory | `true` (`courses/extrasensory/arcanum.yaml:10`) |
| embedded-systems | **отсутствует** → `False` |
| uap-reverse-engineering | **отсутствует** → `False` |

То есть для двух курсов из трёх strip не работает вообще, независимо от конвенции: вся навигация с относительными путями (`../../README.md`) уезжает на платформу. Это **молчаливый промах №0** и он же самый массовый.

Дальше — что было бы, даже если флаг включить. Прогон обеих регулярок по всем `*.md` трёх курсов:

**(а) embedded-systems, `<!--NAV-TOP-->` — работает.** 157 файлов с NAV-комментариями, регексп срабатывает, удаляет ~2.1–2.6 КБ на урок (это парные блоки, баланс маркеров сохранён). Единственная конвенция, которая реально обслуживается. Но флаг у курса выключен, так что на практике не срабатывает.

**(б) uap-reverse-engineering — молчаливый промах.** В реальных публикуемых `content.md` маркеры `<!--NAV-TOP-->` и `<!--NAV-BOT-->` стоят как **одиночные указатели без закрывающих** — например `courses/uap-reverse-engineering/modules/01-evidence-safety-frame/lessons/01-chto-takoe-uap-observation-claim-hypothesis/content.md:1` (`<!--NAV-TOP-->`) и `:225` (`<!--NAV-BOT-->`), закрывающих `<!--/NAV-*-->` в файле нет. Регексп на `course_folder.py:30` требует парного закрывателя с backreference `\1` → **удаляет 0 байт**. Таких файлов 16, во всех удалено ровно 0. Навигация вида `[← Course](../../README.md) · [Module 01](../README.md) · [Next →](../02-.../content.md)` (строка 2 того же файла) целиком уходит в payload.
Заголовочная конвенция `## Navigation` в uap есть (9 файлов), но не в тех файлах, где живут одиночные NAV-комментарии, — то есть вторая регулярка эти 16 файлов не спасает.

**(в) extrasensory, навигация markdown-таблицей — молчаливый промах при включённом флаге.** Это худший случай, потому что флаг `true` и автор вправе считать, что стрип работает. Прогон на модульных `contents/ru.md`:

```
extrasensory/modules/04-probuzhdenie-sensitivnosti/contents/ru.md: table=True nav_comment=False nav_head=False strip_removes=0
extrasensory/modules/06-taro-i-stikhii/contents/ru.md:              table=True nav_comment=False nav_head=False strip_removes=0
extrasensory/modules/05-mekhanika-vospriyatiya/contents/ru.md:      table=True nav_comment=False nav_head=False strip_removes=0
```

Таблица не начинается ни с `<!--NAV-`, ни с `## Navigation`, поэтому обе регулярки промахиваются и возвращают текст без изменений. Ошибки/предупреждения не выдаётся: `strip_navigation_block()` (`course_folder.py:42-61`) не имеет ни одной ветки, которая сообщала бы «конвенция не распознана». Функция всегда возвращает строку.

### Съедание авторского текста — подтверждено, это реально

Это опаснее промаха, и оно воспроизводится. Механизм: `.*?` под `re.DOTALL` на `course_folder.py:30` не проверяет вложенность/баланс. Если открывающих маркеров одного типа больше, чем закрывающих, движок матчит от **первого** открывающего до **единственного** закрывающего, поглощая всё между — включая авторский текст.

Синтетический минимальный репро (фактический вывод):

```
in : '<!--NAV-TOP-->\nnav1\n<!--NAV-TOP-->\nВАЖНЫЙ АВТОРСКИЙ ТЕКСТ УРОКА\n<!--/NAV-TOP-->\nхвост\n'
out: 'хвост\n'
```

Строка авторского текста исчезает целиком, тихо, без диагностики.

На реальных данных это уже произошло: `courses/uap-reverse-engineering/.asrp/enhanced-standard.md` содержит маркеры `TOP,BOT,TOP,BOT,TOP,BOT,TOP,BOT` при закрывающих всего `TOP,BOT,TOP,BOT` (unbalanced). Один матч регулярки покрывает **39 903 символа** из 88 807 (span 8159–48062) — почти половина файла. Съеденная середина — обычный авторский текст стандарта, например:

```
'...**Show the propagation.** At least once per quantitative lesson, do the error propagation explicitly —
  in the main line if it is simple, in `<details>` if it is not.
- **Report the dominant uncertainty term by name.** Which unknown is killing your precision?...'
```

Оговорка честности: конкретно этот файл лежит в `.asrp/` и в текущей раскладке в publish-план не попадает (сканируются только `content_root/*/module.yaml` и `lessons/*/lesson.yaml`, `course_folder.py:1658` и `:1694`). Но это не защита, а совпадение: файл — не источник, а **документ стандарта, который сам предписывает авторам ставить NAV-маркеры и `<details>`**. Любой урок, где автор поставит второй `<!--NAV-TOP-->` (например добавив дубль оглавления — а в embedded-systems двойные оглавления уже есть), потеряет всё между дублем и закрывателем. Диффа автор не увидит: стрип работает in-memory и файл на диске не меняется (`course_folder.py:47-49`, `:2986`).

Второй, более узкий канал съедания — заголовочная регулярка `course_folder.py:37`: она останавливается только на `^## `, `^---$` или конце файла. Заголовок `#` (h1) или `###` (h3) её **не** останавливает, поэтому `## Navigation`, за которым следует `### Подраздел`, поглотит подраздел и всё дальше до следующего `## `. Проверил фактически по всем трём курсам: сегодня таких мест **0** — во всех 48 срабатываниях следующим заголовком оказался `## ` (`## English Overview` / `## Английский обзор`), удаляется 390–432 байта, то есть корректно. Так что это латентный дефект, а не активный: он ждёт первого урока, где nav-секция стоит перед h3.

### Вывод по вопросу 1

Да, молча не срабатывает там, где не знает конвенцию — и это накрывает 2 из 3 курсов на уровне флага и 3-ю конвенцию (таблицы extrasensory) на уровне регулярок. И да, может съесть авторский текст: при небалансе NAV-маркеров — доказано на 39 903 символах реального файла и на минимальном репро; при `## Navigation` перед h3 — механизм есть, срабатываний в текущих данных нет.

## 2. leak_check.py и копирайтные PDF

### Что он на самом деле считает утечкой

`leak_check.py` — это **не** детектор утечки приватных материалов. Слово «leak» в нём означает совсем другое: утечку одного естественного языка в текст другого после сплита двуязычного файла.

- `course-cli/src/leak_check.py:1-2` — докстринг модуля: "Heuristic detector for cross-language leaks in split bilingual content."
- `course-cli/src/leak_check.py:45-49` — единственная публичная функция `find_leak_runs(content, expect_lang, min_run_words=6)`: ищет серии из 6+ подряд идущих слов «неправильного» алфавита.
- `course-cli/src/leak_check.py:62-63` — весь критерий: `has_cyr = bool(_CYRILLIC_RE.search(w))` и `wrong = has_cyr if expect_lang == "en" else not has_cyr`.
- `course-cli/src/leak_check.py:28-33` — результат `LeakRun(line, text)`: номер строки и текст. Никакого понятия «файл», «путь», «каталог», «тип файла» в модуле нет вообще — он принимает `content: str`, то есть уже прочитанный markdown-текст.

Модуль физически не способен рассуждать о PDF: у него нет входа, куда можно подать путь к файлу.

### Ловит ли он копирайтные PDF в `private-only/`

**Нет.**

Проверено фактически, а не по названиям функций:

1. В `courses/extrasensory/` — 6 каталогов `private-only/`, 21 файл в них, из них PDF от Springer, SAGE, Charles C Thomas и др. Их собственный README прямо запрещает публикацию: `courses/extrasensory/knowledge/research/areas/04-police-psychics/private-only/README.md` — "Do not publish this folder. If the repository ever becomes public, remove `private-only/` from git history…".
2. Поиск по всему `src/` на `private|copyright|\.pdf|licence|denylist|allowlist` не даёт ни одного места, где CLI различал бы приватные материалы. Единственные попадания на `private` — `github_repo.py:42` и `:55` (флаг видимости создаваемого репозитория) и `cli.py:307`.
3. `leak_check` вызывается только из линтера по markdown-контенту (`src/lint.py`), не по дереву файлов курса.

То есть: у CLI **нет** проверки на публикацию копирайтных материалов ни в `leak_check.py`, ни где-либо ещё.

### Где именно это становится реальной ценой

Не через `publish apply` — на платформу заливается только то, что найдено сканером `read_local_manifest` по `content_root/*/module.yaml` и `lessons/*/lesson.yaml` (`course_folder.py:1658`, `:1694`), а `knowledge/` под это не попадает. Дыра — в git-ветке workflow:

- `src/git_sync.py:97-105` — `commit_all()` делает `git add -A`, то есть стейджит **всё**, что не заигнорено.
- `src/git_sync.py:17` — `GITIGNORE_LINES = [".arcanum/"]`, и `ensure_gitignore()` (`git_sync.py:51-61`) добавляет в `.gitignore` **только** `.arcanum/`. Ни `private-only/`, ни `*.pdf`.
- `src/cli.py:307` — флаг `--public`: "Create a public repo (default: private)"; `course_folder.py:325` и `:341` передают его в `github_repo.create_repo`.

Фактическая проверка в реальном курсе:

```
$ cat courses/extrasensory/.gitignore
.arcanum/
config.json

$ git check-ignore -v .../private-only/SRC-069_sarapin-sparks-2015-sci-psi-csi.pdf
exit=1              # не игнорируется

$ git ls-files .../04-police-psychics/private-only/
README.md
SRC-049_psychic-criminology-guide-second-edition.pdf
SRC-069_sarapin-sparks-2015-sci-psi-csi.pdf
SRC-071_keatley-odonnell-2023-winthropping.pdf
SRC-074_lilienfeld-landfield-2008-science-pseudoscience-law-enforcement.pdf
```

Копирайтные PDF **уже отслеживаются git** и уже в истории. `arcanum12th git create --public` + `git push` опубликует их одной командой, без единого предупреждения. Даже без `--public` эти файлы попадают в любую копию репозитория.

Ценность оговорки «репозиторий приватный» нулевая, потому что хаб собирается публиковать, а `--public` — это один флаг в CLI, а не отдельное осознанное действие.

### Вывод по вопросу 2

Копирайтные PDF не ловятся ни `leak_check.py` (он про другое), ни каким-либо другим механизмом CLI. Защиты нет; путь утечки — `git create --public` / `git push` при `.gitignore`, куда CLI сам вписывает только `.arcanum/`.

## 3. content_splitter.py на трёх двуязычных режимах

_не проверено_

## 4. Возобновление `publish apply`

_не проверено_

## 5. Валидация: validate.py против JSON Schema

_не проверено_

## 6. Обработка ошибок

_не проверено_

## Таблица находок

_не проверено_

## Что это значит для спеки формата

_не проверено_
