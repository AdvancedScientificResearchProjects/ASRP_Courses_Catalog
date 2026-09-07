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

Обновляется после каждого шага. Шаг 2 из 6.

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

### Не начато

- Правила CRS1xx–CRS9xx, автофиксы, идемпотентность §E, BASELINE.md.

Расхождения спеки с реальностью — в [SPEC-NOTES.md](SPEC-NOTES.md).
