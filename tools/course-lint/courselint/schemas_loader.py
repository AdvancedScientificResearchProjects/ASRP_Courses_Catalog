"""Настоящая валидация YAML по JSON Schema §B.

Отличие от `course-kit/coursekit/validate.py`: там YAML разбирается регекспом
`^([A-Za-z_][A-Za-z0-9_]*):` построчно и проверяется только наличие ключей
верхнего уровня — четыре JSON Schema в репозитории не загружаются вообще.
Здесь: `yaml.safe_load` → `jsonschema` Draft 2020-12 с локальным `referencing`
registry, чтобы `$ref: course.schema.json#/$defs/i18nShort` разрешался офлайн.
"""

from __future__ import annotations

import functools
import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator
from jsonschema import FormatChecker
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

SCHEMA_DIR = Path(__file__).parent / "schemas"
BASE_URI = "https://asrp.tech/schemas/course/v2/"

SCHEMA_FILES = {
    "course": "course.schema.json",
    "arcanum": "arcanum.schema.json",
    "module": "module.schema.json",
    "lesson": "lesson.schema.json",
    "homework": "homework.schema.json",
    "frontmatter": "frontmatter.schema.json",
}


@functools.lru_cache(maxsize=1)
def _registry() -> Registry:
    resources = []
    for fname in SCHEMA_FILES.values():
        doc = json.loads((SCHEMA_DIR / fname).read_text(encoding="utf-8"))
        res = Resource.from_contents(doc, default_specification=DRAFT202012)
        # регистрируем и под $id, и под относительным именем — чтобы работали
        # относительные $ref вида "course.schema.json#/$defs/lang"
        resources.append((doc["$id"], res))
        resources.append((BASE_URI + fname, res))
        resources.append((fname, res))
    return Registry().with_resources(resources)


@functools.lru_cache(maxsize=16)
def validator(kind: str) -> Draft202012Validator:
    fname = SCHEMA_FILES[kind]
    doc = json.loads((SCHEMA_DIR / fname).read_text(encoding="utf-8"))
    return Draft202012Validator(
        doc, registry=_registry(), format_checker=FormatChecker()
    )


def schema_path(kind: str) -> Path:
    return SCHEMA_DIR / SCHEMA_FILES[kind]


def _pointer(err) -> str:
    parts = [str(p) for p in err.absolute_path]
    return "/".join(parts) if parts else "<root>"


def describe(err) -> str:
    """Короткое человекочитаемое сообщение об одной ошибке схемы."""
    where = _pointer(err)
    msg = err.message
    if err.validator == "additionalProperties":
        return f"{where}: {msg} (поле не описано схемой v2 — вероятно легаси)"
    if err.validator == "required":
        return f"{where}: {msg}"
    return f"{where}: {msg}"


_KEY_LINE_CACHE: dict[tuple[str, str], int | None] = {}


def find_line(text: str, pointer: str) -> int | None:
    """Грубая, но полезная привязка ошибки схемы к строке YAML.

    Ищем последний сегмент пути как ключ `key:` (с любым отступом).
    Для `<root>` и индексов массивов возвращаем None.
    """
    if not pointer or pointer == "<root>":
        return None
    key = pointer.split("/")[-1]
    if key.isdigit():
        parts = [p for p in pointer.split("/") if not p.isdigit()]
        if not parts:
            return None
        key = parts[-1]
    pat = re.compile(rf"^\s*{re.escape(key)}\s*:", re.MULTILINE)
    m = pat.search(text)
    if not m:
        return None
    return text.count("\n", 0, m.start()) + 1


def validate(kind: str, data, max_errors: int = 25) -> list:
    """Список jsonschema.ValidationError, отсортированный по пути."""
    v = validator(kind)
    errs = sorted(v.iter_errors(data), key=lambda e: list(map(str, e.absolute_path)))
    return errs[:max_errors]
