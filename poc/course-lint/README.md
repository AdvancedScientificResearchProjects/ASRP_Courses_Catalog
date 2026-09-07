# course-lint

Линтер курсов ASRP по спецификации [`docs/COURSE_FORMAT_SPEC.md`](../../docs/COURSE_FORMAT_SPEC.md).

Реализация правил `CRS***` из §D, JSON Schema из §B, детект/нормализация служебных
блоков из §E. Курсы (`courses/*`) — read-only, линтер их только читает.

## Установка

```bash
pip install -r tools/course-lint/requirements.txt
```

## Запуск

```bash
# человекочитаемый отчёт
python3 -m courselint lint --course courses/extrasensory

# машиночитаемо
python3 -m courselint lint --course courses/embedded-systems --format json
python3 -m courselint lint --course courses/uap-reverse-engineering --format sarif > lint.sarif
python3 -m courselint lint --course courses/extrasensory --format github

# фильтры и режимы
python3 -m courselint lint --course DIR --select CRS9 --ignore CRS903
python3 -m courselint lint --course DIR --strict            # W -> E
python3 -m courselint lint --course DIR --baseline .arcanum-baseline.json
python3 -m courselint lint --course DIR --write-baseline .arcanum-baseline.json

# список правил
python3 -m courselint rules
```

Из корня хаба нужен `PYTHONPATH=tools/course-lint` (или запуск из `tools/course-lint`).

### Коды выхода (§F.2)

| Код | Значение |
|---|---|
| 0 | ошибок нет (варнинги допустимы) |
| 1 | есть error, либо warn при `--strict` |
| 2 | невозможно выполнить: не парсится `course.yaml`/`arcanum.yaml`, сломаны парные маркеры |
| 3 | ошибка окружения: курс не найден |

## Статус: что работает / что не начато

Обновляется после каждого шага. Шаг 4 из 6 (в работе).

### Работает

- Скелет пакета, CLI `lint` / `fix` / `rules`, коды выхода §F.2.
- Обнаружение структуры курса (`courselint/model.py`): modules → lessons →
  homework, `content.md` и `contents/<lang>.md` одновременно, плоские
  документы в каноническом `tracks/<kind>/` и в легаси-корневых `lectures/`,
  `labs/`, …; submodule-aware (читает `.gitmodules`, отличает
  неинициализированный submodule от отсутствующего пути).
- Движок правил (`registry.py`, `engine.py`): реестр с кодом / severity /
  признаком автофикса, `--select`, `--ignore`, `--strict`, `--baseline`,
  `--write-baseline`; правило не может уронить прогон.
- Вывод (`report.py`): `text`, `json` (§F.3), `sarif` (SARIF 2.1.0), `github`.
- JSON Schemas §B — отдельные файлы `courselint/schemas/*.json`
  (course, arcanum, module, lesson, homework, frontmatter). Валидация
  **настоящая**: `yaml.safe_load` + `jsonschema` Draft 2020-12 + `FormatChecker`
  + локальный `referencing`-registry, чтобы `$ref course.schema.json#/$defs/…`
  разрешался офлайн. Для контраста: `course-kit/coursekit/validate.py` разбирает
  YAML регекспом `^([A-Za-z_][A-Za-z0-9_]*):` построчно и свои четыре схемы не
  загружает вообще — здесь этой ошибки нет, что закреплено тестом
  `test_yaml_is_parsed_not_regexed`.
- Правила CRS001, CRS002, CRS003, CRS004, CRS005, CRS006, CRS007, CRS010,
  CRS011, CRS012. Порог обязательности полей зависит от `status`
  (§B.3) — механизм «не всё красное на старте».
- Тесты: `python3 -m pytest tools/course-lint/tests -q` (12 шт.).

- Слой служебных блоков (`courselint/blocks.py`): канонические маркеры §E.2,
  распознавание **всех трёх легаси-конвенций** (embedded `<!--NAV-TOP/BOT-->`
  и второе оглавление «На странице»; uap `## Navigation` + строка ссылок и
  строка ссылок под H1; extrasensory шапка `**Модуль:**…`, `## Навигация`
  таблицей, курсивный футер-провенанс). Разбор — по блочным токенам
  CommonMark+GFM, поэтому маркеры внутри code-fence игнорируются, а вырезание
  идёт по границам блоков.
- Автофикс CRS901: обёртка распознанных блоков в канонические маркеры;
  идемпотентен по построению.
- `normalize` из §E.1 п.4 и правило **CRS906**: `normalize(normalize(x)) ==
  normalize(x)`. Инвариант держится на всех 1069 md-файлах трёх курсов.
- Правила CRS901, CRS902, CRS906 и **CRS910** — «два представления одной
  сущности разошлись» (кейс extrasensory: правки по внешнему ревью легли в
  легаси `content.md` и не попали в публикуемый `contents/ru.md`). Сравниваются
  не байты, а смысловые единицы одного языка после снятия служебных блоков;
  для двуязычного файла берётся половина нужного языка. Дата последнего
  коммита каждого представления показывает, куда именно легли правки.

- Якоря и ссылки (`courselint/anchors.py`): слагификация якорей **по алгоритму
  GitHub** (снятие разметки → lowercase → удаление пунктуации и эмодзи →
  пробел в дефис **без склейки повторов** → суффиксы `-1`, `-2` для дублей).
  Именно поэтому «Overview / Обзор» даёт `#overview--обзор`, и линтер находит
  битый `#overview-обзор` из второго оглавления embedded.
- Правила CRS201 (битые ссылки, с разрешением каталога в `README.md` и `%20`),
  CRS202 (якоря + подсказка ближайшего), CRS204 (ссылки в неинициализированный
  submodule, `--strict` → error), CRS205 (абсолютные и `file://`), CRS207
  (публикуемый контент ссылается в `.asrp/`, `.arcanum/`, `dist/`), CRS707.

### Не начато

- Правила CRS1xx, CRS3xx, CRS4xx, CRS5xx, CRS6xx, CRS7xx, CRS8xx,
  CRS903–905, CRS907–909; остальные автофиксы; BASELINE.md.

Расхождения спеки с реальностью — в [SPEC-NOTES.md](SPEC-NOTES.md).
