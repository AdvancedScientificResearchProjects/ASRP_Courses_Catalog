"""--baseline: findings из baseline не влияют на exit code (§F.4).

Ключ — `code|path|sha256(message)[:16]`, как в спеке «code+path+message-hash».
"""

from __future__ import annotations

import json
from pathlib import Path

from . import RULES_VERSION, __version__
from .engine import Result

BASELINE_VERSION = 1


def load(path: str | Path) -> set[str]:
    p = Path(path)
    if not p.is_file():
        return set()
    doc = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(doc, dict) and "fingerprints" in doc:
        return set(doc["fingerprints"])
    # допускаем полный lint-report как baseline
    if isinstance(doc, dict) and "findings" in doc:
        return {
            f["fingerprint"]
            for f in doc["findings"]
            if isinstance(f, dict) and f.get("fingerprint")
        }
    raise ValueError(f"{p}: не похоже на baseline-файл")


def dump(res: Result, path: str | Path) -> int:
    fps = sorted({rf.finding.fingerprint() for rf in res.findings})
    doc = {
        "baseline_version": BASELINE_VERSION,
        "tool": {"name": "course-lint", "version": __version__, "rules_version": RULES_VERSION},
        "course": res.course.slug,
        "counts": {"total": len(fps), "errors": res.errors, "warnings": res.warnings},
        "fingerprints": fps,
    }
    Path(path).write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(fps)
