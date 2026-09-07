"""Модули правил. Импорт здесь = регистрация в реестре.

Список модулей растёт по мере реализации правил; отсутствующий модуль
не ломает прогон (пакет собирается инкрементально).
"""

from __future__ import annotations

import importlib

MODULES = (
    "schema_rules",
    "identity",
    "numbering",
    "links",
    "stubs",
    "service_blocks",
    "divergence",
    "metadata",
)

_LOADED = False


def load_all() -> None:
    global _LOADED
    if _LOADED:
        return
    _LOADED = True
    for name in MODULES:
        try:
            importlib.import_module(f"{__name__}.{name}")
        except ModuleNotFoundError as exc:  # модуль ещё не реализован
            if exc.name != f"{__name__}.{name}":
                raise


load_all()
