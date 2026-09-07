"""Реестр правил: код, severity, автофикс (§D спеки)."""

from __future__ import annotations

import dataclasses
import hashlib
from typing import Callable, Iterable

ERROR = "error"
WARN = "warn"
NOTE = "note"

_LEVEL_ORDER = {NOTE: 0, WARN: 1, ERROR: 2}


@dataclasses.dataclass
class Finding:
    code: str
    message: str
    path: str = ""
    line: int | None = None
    col: int | None = None
    level: str | None = None  # переопределяет severity правила
    fixable: bool | None = None
    suggestion: str = ""
    related: list[str] = dataclasses.field(default_factory=list)

    def fingerprint(self) -> str:
        """code+path+хеш сообщения — ключ для --baseline (§F.4)."""
        h = hashlib.sha256(self.message.encode("utf-8")).hexdigest()[:16]
        return f"{self.code}|{self.path}|{h}"


@dataclasses.dataclass
class Rule:
    code: str
    level: str
    fixable: bool
    title: str
    check: Callable[..., Iterable[Finding]]
    fix: Callable[..., int] | None = None


_RULES: dict[str, Rule] = {}


def rule(code: str, level: str, fixable: bool = False, title: str = ""):
    """Декоратор регистрации правила."""

    def deco(fn):
        if code in _RULES:
            raise RuntimeError(f"duplicate rule {code}")
        _RULES[code] = Rule(
            code=code, level=level, fixable=fixable, title=title or fn.__doc__ or "", check=fn
        )
        return fn

    return deco


def all_rules() -> list[Rule]:
    return [_RULES[c] for c in sorted(_RULES)]


def get(code: str) -> Rule:
    return _RULES[code]


def selected_rules(select: list[str] | None, ignore: list[str] | None) -> list[Rule]:
    """--select CRS2,CRS501 — префиксное совпадение; --ignore аналогично."""
    rules = all_rules()
    if select:
        rules = [r for r in rules if any(r.code.startswith(p) for p in select)]
    if ignore:
        rules = [r for r in rules if not any(r.code.startswith(p) for p in ignore)]
    return rules


def effective_level(rule_: Rule, finding: Finding, strict: bool) -> str:
    lvl = finding.level or rule_.level
    if strict and lvl == WARN:
        lvl = ERROR
    return lvl


def worst(levels: Iterable[str]) -> str:
    best = NOTE
    for lvl in levels:
        if _LEVEL_ORDER[lvl] > _LEVEL_ORDER[best]:
            best = lvl
    return best
