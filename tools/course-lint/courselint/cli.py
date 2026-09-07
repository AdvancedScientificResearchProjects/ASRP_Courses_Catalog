"""CLI (подмножество §F.1: `lint`, `fix`, `rules`)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__, baseline as baseline_mod, registry, report
from .engine import Options, run
from .rules import load_all  # noqa: F401  (регистрирует правила)

EXIT_OK = 0
EXIT_FINDINGS = 1
EXIT_BLOCKED = 2
EXIT_ENV = 3
EXIT_FIXED = 4


def _csv(val: str | None) -> list[str] | None:
    if not val:
        return None
    return [x.strip() for x in val.split(",") if x.strip()]


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="course-lint", description="Линтер курсов ASRP (docs/COURSE_FORMAT_SPEC.md)"
    )
    p.add_argument("--version", action="version", version=f"course-lint {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    lint = sub.add_parser("lint", help="проверить курс")
    lint.add_argument("--course", default=".", help="каталог курса")
    lint.add_argument(
        "--format", default="text", choices=["text", "json", "sarif", "github"], dest="fmt"
    )
    lint.add_argument("--select", help="только эти правила/префиксы: CRS2,CRS501")
    lint.add_argument("--ignore", help="исключить правила/префиксы")
    lint.add_argument("--strict", action="store_true", help="W -> E, требует submodules")
    lint.add_argument("--require-submodules", action="store_true")
    lint.add_argument("--baseline", help="файл baseline: его findings не влияют на exit")
    lint.add_argument("--write-baseline", help="записать текущие findings как baseline")
    lint.add_argument("--show-baselined", action="store_true")
    lint.add_argument("--max-warnings", type=int, default=None)
    lint.add_argument("--no-color", action="store_true")

    fix = sub.add_parser("fix", help="применить автофиксы")
    fix.add_argument("--course", default=".")
    fix.add_argument("--rules", help="какие правила фиксить (по умолчанию все доступные)")
    fix.add_argument("--dry-run", action="store_true")

    r = sub.add_parser("rules", help="список реализованных правил")
    r.add_argument("--format", default="text", choices=["text", "json"], dest="fmt")
    return p


def cmd_lint(args) -> int:
    course_dir = Path(args.course)
    if not course_dir.is_dir():
        print(f"course-lint: нет каталога курса: {course_dir}", file=sys.stderr)
        return EXIT_ENV
    if not (course_dir / "course.yaml").is_file():
        print(
            f"course-lint: {course_dir} не похож на курс (нет course.yaml)",
            file=sys.stderr,
        )
        return EXIT_ENV

    base = None
    if args.baseline:
        try:
            base = baseline_mod.load(args.baseline)
        except (OSError, ValueError) as exc:
            print(f"course-lint: baseline: {exc}", file=sys.stderr)
            return EXIT_ENV

    opts = Options(
        strict=args.strict,
        select=_csv(args.select),
        ignore=_csv(args.ignore),
        require_submodules=args.require_submodules or args.strict,
    )
    res = run(course_dir, opts, baseline=base)

    if args.write_baseline:
        n = baseline_mod.dump(res, args.write_baseline)
        print(f"baseline: {n} записей → {args.write_baseline}", file=sys.stderr)

    color = sys.stdout.isatty() and not args.no_color
    if args.fmt == "text":
        print(report.render_text(res, color=color, show_baselined=args.show_baselined))
    else:
        print(report.render(res, args.fmt))

    code = res.exit_code()
    if code == EXIT_OK and args.max_warnings is not None and res.warnings > args.max_warnings:
        code = EXIT_FINDINGS
    return code


def cmd_fix(args) -> int:
    from .fixes import apply_fixes

    course_dir = Path(args.course)
    if not (course_dir / "course.yaml").is_file():
        print(f"course-lint: {course_dir} не похож на курс", file=sys.stderr)
        return EXIT_ENV
    only = _csv(args.rules)
    changed = apply_fixes(course_dir, only=only, dry_run=args.dry_run)
    if not changed:
        print("автофиксить нечего")
        return EXIT_OK
    verb = "будет изменён" if args.dry_run else "изменён"
    for rel, codes in sorted(changed.items()):
        print(f"{verb}: {rel}  ({', '.join(sorted(codes))})")
    return EXIT_OK if args.dry_run else EXIT_FIXED


def cmd_rules(args) -> int:
    rules = registry.all_rules()
    if args.fmt == "json":
        import json

        print(
            json.dumps(
                [
                    {
                        "code": r.code,
                        "level": r.level,
                        "fixable": r.fixable,
                        "title": (r.title or "").strip().splitlines()[0],
                    }
                    for r in rules
                ],
                ensure_ascii=False,
                indent=2,
            )
        )
        return EXIT_OK
    print(f"реализовано правил: {len(rules)}")
    for r in rules:
        title = (r.title or "").strip().splitlines()[0]
        print(f"  {r.code}  {r.level:<5} {'fix' if r.fixable else '   '}  {title}")
    return EXIT_OK


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "lint":
        return cmd_lint(args)
    if args.cmd == "fix":
        return cmd_fix(args)
    if args.cmd == "rules":
        return cmd_rules(args)
    return EXIT_ENV


if __name__ == "__main__":
    raise SystemExit(main())
