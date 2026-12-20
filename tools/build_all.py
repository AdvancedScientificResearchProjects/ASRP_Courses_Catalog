#!/usr/bin/env python3
"""Run every generator in order, then the link check.

    python3 tools/build_all.py                 # build_visuals -> build_knowledge_map -> build_pages -> check_links
    python3 tools/build_all.py --check         # the same with --check: exit 1 if anything is stale or broken
    python3 tools/build_all.py --root PATH     # another catalog root (the tests use a fixture)

Figures come first: the pages embed the figures' text descriptions from the SVGs.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_knowledge_map  # noqa: E402
import build_pages  # noqa: E402
import build_visuals  # noqa: E402
import catalog  # noqa: E402
import check_links  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--root", default=str(catalog.ROOT))
    a = ap.parse_args(argv)
    args = ["--root", a.root] + (["--check"] if a.check else [])
    rc = 0
    for name, fn in (("build_visuals", build_visuals.main), ("build_knowledge_map", build_knowledge_map.main),
                     ("build_pages", build_pages.main)):
        print(f"== {name}{' --check' if a.check else ''}")
        r = fn(args)
        rc |= r
        if r and not a.check:
            return r
    print("== check_links")
    rc |= check_links.main(["--root", a.root])
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
