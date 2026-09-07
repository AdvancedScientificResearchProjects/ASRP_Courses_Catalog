"""Автофиксы. Пока реализован CRS901 (обёртка легаси-служебных блоков)."""

from __future__ import annotations

from pathlib import Path

from .model import discover

try:
    from .blocks import wrap_legacy_blocks
except ImportError:  # слой служебных блоков ещё не реализован
    wrap_legacy_blocks = None

FIXABLE_HERE = ("CRS901",) if wrap_legacy_blocks else ()


def apply_fixes(course_dir, only: list[str] | None = None, dry_run: bool = False) -> dict:
    codes = [c for c in FIXABLE_HERE if not only or any(c.startswith(p) for p in only)]
    changed: dict[str, set[str]] = {}
    if "CRS901" not in codes:
        return changed
    course = discover(course_dir)
    root = Path(course.root)
    targets = list(course.md_files)
    for rel in targets:
        text = course.read_text(rel)
        if not text:
            continue
        new, wrapped = wrap_legacy_blocks(text)
        if wrapped and new != text:
            changed.setdefault(rel, set()).add("CRS901")
            if not dry_run:
                (root / rel).write_text(new, encoding="utf-8")
    return changed
