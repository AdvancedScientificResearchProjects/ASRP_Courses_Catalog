# SPEC-NOTES

Расхождения спецификации (`docs/COURSE_FORMAT_SPEC.md`) с реальностью и
неоднозначные/невыполнимые места, найденные при реализации линтера.
Спека не правится — заметки собираются здесь.

## §B.2 `arcanum.schema.json`: `additionalProperties: false` запрещает блок `lint`

`§D` требует `arcanum.yaml → lint.content_profile` (профили обязательных секций),
`§F.5` — `lint.severity`, `lint.allow_terms`, `lint.exclude`, `lint.external_links`.
Но в схеме `§B.2` `additionalProperties: false` и свойства `lint` нет: любой
курс, который сконфигурирует линтер по `§F.5`, немедленно провалит CRS002.

**Решение в реализации:** в `courselint/schemas/arcanum.schema.json` добавлено
свойство `lint` (помечено `$comment`). Альтернатива из `§F.5` — отдельный
`.arcanum-lint.yaml` — тоже поддерживаема и не требует правки схемы, но тогда
из `§D` надо убрать формулировку «`arcanum.yaml → lint.content_profile`».

## §B.3: полных JSON Schema для `module.yaml` / `homework.yaml` / `thread.yaml` в спеке нет

`§B.3` описывает их прозой («те же поля минус `duration_minutes`, плюс
`thread_id`, `schedule`, `outcomes`; без `lessons[]`»; «как в course-kit +
`status`, `lang`»). Схемы выведены из этого текста
(`courselint/schemas/module.schema.json`, `homework.schema.json`) и являются
интерпретацией, а не переносом. Спорные места, требующие решения автора спеки:

- обязателен ли `course_id` в `module.yaml` (в v1 course-kit — обязателен;
  в v2 он избыточен, так как выводится из расположения). Взято как optional,
  но проверяется CRS104.
- нужен ли `id` в `homework.yaml`: в course-kit v1 его нет в `required`, при
  этом `§C.3` требует UUID для homework. Взято как optional-но-UUID.
- `thread.yaml` не описан вообще; `threads/` в extrasensory существует.
  Правило для него не реализовано.

## §D CRS006: `content.md` xor `contents/<lang>.md` — но в extrasensory они есть одновременно

Реальность: у уроков extrasensory есть **и** легаси `content.md`, **и**
публикуемые `contents/ru.md` + `contents/en.md`, при том что README курса
объявляет `content.md` неисточником. Строгий xor из CRS006 сделал бы это
ошибкой уровня «файл лишний», что скрывает настоящую проблему — расхождение
двух представлений. В реализации CRS006 для этого случая даёт **warn** и
отсылает к CRS903 (см. ниже), который сравнивает содержимое.

## §B.1: `slug` `maxLength: 60` + запрет суффикса `-course` не выражены в схеме

`description` поля говорит «no `-course` suffix», но в `pattern` этого нет,
поэтому реальные `extrasensory-course`, `embedded-systems-programming-course`,
`uap-reverse-engineering-course` проходят валидацию `slug` и ловятся только
прозой миграционной таблицы `§A.3`. Отдельного кода правила для суффикса
`-course` в `§D` нет — фактически это дырка между `§A.3` и `§D`.

## §B: `format` в JSON Schema не является assertion по умолчанию

`format: uuid`, `format: date`, `format: uri` в Draft 2020-12 — аннотации.
Чтобы `id: pending-platform-course-id` действительно упал, валидатор должен
быть создан с `FormatChecker` (сделано). Дополнительно `format: uri`
проверяется только при установленном `rfc3987`/`rfc3986-validator`, иначе
молча пропускается — то есть `repository`/`authors[].url` фактически не
валидируются. Это стоит указать в спеке, иначе «валиден по схеме» означает
разное на разных машинах.

## §F.2 exit 2 vs §D CRS902

`§F.2` говорит, что exit 2 — «невалидный course/arcanum.yaml». Буквально это
означало бы exit 2 на всех трёх реальных курсах (они v1 и валидными по v2 не
являются), и `build` никогда бы не стартовал в период миграции. В реализации
exit 2 даётся только когда YAML **физически не парсится** (или сломаны парные
маркеры, CRS902); невалидность по схеме — обычный exit 1. Иначе `§G` этап 0
(«все CRS — warn, кроме CRS0xx») несовместим с `§F.2`.
