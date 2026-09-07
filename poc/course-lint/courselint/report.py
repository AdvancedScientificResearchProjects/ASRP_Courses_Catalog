"""Вывод: text | json (§F.3) | sarif (SARIF 2.1.0) | github."""

from __future__ import annotations

import json
import subprocess

from . import RULES_VERSION, __version__, registry
from .engine import Result

_MARK = {registry.ERROR: "E", registry.WARN: "W", registry.NOTE: "N"}
_COLOR = {registry.ERROR: "\033[31m", registry.WARN: "\033[33m", registry.NOTE: "\033[36m"}
_RESET = "\033[0m"


def _git_commit(root) -> str:
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        return out.stdout.strip() if out.returncode == 0 else ""
    except Exception:
        return ""


def render_text(res: Result, color: bool = True, show_baselined: bool = False) -> str:
    lines: list[str] = []
    cur_path = None
    shown = 0
    for rf in res.findings:
        if rf.baselined and not show_baselined:
            continue
        shown += 1
        f = rf.finding
        if f.path != cur_path:
            cur_path = f.path
            lines.append("")
            lines.append(f.path or "<course>")
        loc = f":{f.line}" if f.line else ""
        mark = _MARK[rf.level]
        if color:
            mark = f"{_COLOR[rf.level]}{mark}{_RESET}"
        fix = " [fixable]" if rf.fixable else ""
        base = " [baseline]" if rf.baselined else ""
        lines.append(f"  {mark} {f.code}{loc} {f.message}{fix}{base}")
        if f.suggestion:
            lines.append(f"      → {f.suggestion}")
        for rel in f.related[:4]:
            lines.append(f"      · {rel}")
    baselined = sum(1 for rf in res.findings if rf.baselined)
    lines.append("")
    lines.append(
        f"{res.course.slug}: {res.errors} error, {res.warnings} warn, "
        f"{res.fixable} fixable, {baselined} baselined, "
        f"{len(res.course.md_files)} md-файлов, {res.duration_ms} ms"
    )
    if shown == 0:
        lines.insert(0, "нет срабатываний")
    return "\n".join(lines).lstrip("\n")


def render_json(res: Result) -> str:
    doc = {
        "tool": {"name": "course-lint", "version": __version__, "rules_version": RULES_VERSION},
        "course": {
            "slug": res.course.slug,
            "dir": str(res.course.root),
            "commit": _git_commit(res.course.root),
        },
        "summary": {
            "errors": res.errors,
            "warnings": res.warnings,
            "fixable": res.fixable,
            "baselined": sum(1 for rf in res.findings if rf.baselined),
            "files": len(res.course.md_files),
            "duration_ms": res.duration_ms,
        },
        "findings": [
            {
                "code": rf.code,
                "level": rf.level,
                "fixable": rf.fixable,
                "baselined": rf.baselined,
                "path": rf.finding.path,
                "line": rf.finding.line,
                "col": rf.finding.col,
                "message": rf.finding.message,
                "suggestion": rf.finding.suggestion,
                "related": rf.finding.related,
                "fingerprint": rf.finding.fingerprint(),
            }
            for rf in res.findings
        ],
    }
    return json.dumps(doc, ensure_ascii=False, indent=2)


_SARIF_LEVEL = {registry.ERROR: "error", registry.WARN: "warning", registry.NOTE: "note"}


def render_sarif(res: Result) -> str:
    used = sorted({rf.code for rf in res.findings})
    rules = []
    for code in used:
        try:
            r = registry.get(code)
            title = (r.title or code).strip().splitlines()[0]
            fixable, default_level = r.fixable, _SARIF_LEVEL.get(r.level, "warning")
        except KeyError:
            title, fixable, default_level = code, False, "warning"
        rules.append(
            {
                "id": code,
                "name": code,
                "shortDescription": {"text": title},
                "fullDescription": {"text": title},
                "defaultConfiguration": {"level": default_level},
                "properties": {"fixable": fixable, "tags": ["course-format", code[:4]]},
                "helpUri": "https://asrp.tech/docs/course-format-spec#" + code.lower(),
            }
        )
    results = []
    for rf in res.findings:
        if rf.baselined:
            continue
        f = rf.finding
        region = {"startLine": f.line or 1}
        if f.col:
            region["startColumn"] = f.col
        results.append(
            {
                "ruleId": rf.code,
                "level": _SARIF_LEVEL[rf.level],
                "message": {"text": f.message},
                "locations": [
                    {
                        "physicalLocation": {
                            "artifactLocation": {
                                "uri": f.path or "course.yaml",
                                "uriBaseId": "%SRCROOT%",
                            },
                            "region": region,
                        }
                    }
                ],
                "partialFingerprints": {"courseLint/v1": f.fingerprint()},
                "properties": {"fixable": rf.fixable, "suggestion": f.suggestion},
            }
        )
    doc = {
        "$schema": "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/master/Schemata/sarif-schema-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "course-lint",
                        "version": __version__,
                        "semanticVersion": __version__,
                        "informationUri": "https://asrp.tech/docs/course-format-spec",
                        "rules": rules,
                    }
                },
                "originalUriBaseIds": {"%SRCROOT%": {"uri": res.course.root.as_uri() + "/"}},
                "invocations": [
                    {
                        "executionSuccessful": not res.blocking,
                        "workingDirectory": {"uri": res.course.root.as_uri() + "/"},
                    }
                ],
                "results": results,
            }
        ],
    }
    return json.dumps(doc, ensure_ascii=False, indent=2)


def render_github(res: Result) -> str:
    out = []
    for rf in res.findings:
        if rf.baselined:
            continue
        f = rf.finding
        kind = "error" if rf.level == registry.ERROR else "warning"
        loc = f"file={f.path}" if f.path else ""
        if f.line:
            loc += f",line={f.line}"
        msg = f.message.replace("\n", " ")
        out.append(f"::{kind} {loc}::{f.code} {msg}")
    return "\n".join(out)


def render(res: Result, fmt: str, color: bool = True) -> str:
    if fmt == "json":
        return render_json(res)
    if fmt == "sarif":
        return render_sarif(res)
    if fmt == "github":
        return render_github(res)
    return render_text(res, color=color)
