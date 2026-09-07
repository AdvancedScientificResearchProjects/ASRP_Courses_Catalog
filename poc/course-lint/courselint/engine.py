"""Прогон правил: контекст, сборка findings, severity, baseline."""

from __future__ import annotations

import dataclasses
import time

from . import registry
from .model import Course, discover
from .rules import load_all as _load_rules


@dataclasses.dataclass
class Options:
    strict: bool = False
    select: list[str] | None = None
    ignore: list[str] | None = None
    require_submodules: bool = False
    content_profile: str = "minimal"


@dataclasses.dataclass
class Context:
    course: Course
    opts: Options
    _cache: dict = dataclasses.field(default_factory=dict)

    def cached(self, key, factory):
        if key not in self._cache:
            self._cache[key] = factory()
        return self._cache[key]


@dataclasses.dataclass
class ResolvedFinding:
    finding: registry.Finding
    level: str
    fixable: bool
    baselined: bool = False

    @property
    def code(self) -> str:
        return self.finding.code


@dataclasses.dataclass
class Result:
    course: Course
    findings: list[ResolvedFinding]
    duration_ms: int
    blocking: bool = False  # exit 2: course.yaml/arcanum.yaml не парсятся, битые маркеры

    @property
    def errors(self) -> int:
        return sum(1 for f in self.findings if f.level == registry.ERROR and not f.baselined)

    @property
    def warnings(self) -> int:
        return sum(1 for f in self.findings if f.level == registry.WARN and not f.baselined)

    @property
    def fixable(self) -> int:
        return sum(1 for f in self.findings if f.fixable and not f.baselined)

    def exit_code(self) -> int:
        if self.blocking:
            return 2
        return 1 if self.errors else 0


def run(course_dir, opts: Options | None = None, baseline: set[str] | None = None) -> Result:
    _load_rules()
    opts = opts or Options()
    started = time.time()
    course = discover(course_dir)
    ctx = Context(course=course, opts=opts)

    # blocking: корневые yaml не парсятся (exit 2, §F.2)
    blocking = bool(course.course_yaml.error) or bool(course.arcanum_yaml.error)

    resolved: list[ResolvedFinding] = []
    for rule in registry.selected_rules(opts.select, opts.ignore):
        try:
            raw = list(rule.check(ctx) or [])
        except Exception as exc:  # правило не должно валить весь прогон
            raw = [
                registry.Finding(
                    code=rule.code,
                    message=f"internal rule error: {type(exc).__name__}: {exc}",
                    level=registry.ERROR,
                )
            ]
        for f in raw:
            lvl = registry.effective_level(rule, f, opts.strict)
            fixable = rule.fixable if f.fixable is None else f.fixable
            rf = ResolvedFinding(finding=f, level=lvl, fixable=fixable)
            if baseline and f.fingerprint() in baseline:
                rf.baselined = True
            resolved.append(rf)
            if f.code == "CRS902":
                blocking = True

    resolved.sort(key=lambda r: (r.finding.path, r.finding.line or 0, r.code))
    return Result(
        course=course,
        findings=resolved,
        duration_ms=int((time.time() - started) * 1000),
        blocking=blocking,
    )
