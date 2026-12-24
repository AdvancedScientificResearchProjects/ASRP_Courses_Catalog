#!/usr/bin/env python3
"""Check every relative link and #anchor of the generated pages; guard against links to private repositories.

Adapted from ASRP_Research_Hub tools/check_links.py. Pages: README(.ru).md, docs/**/*.md, CHANGELOG(.ru).md,
SECURITY(.ru).md, AGENTS.md, CLAUDE.md. Rules:

  1. A relative link resolves to an existing file or folder inside the repository (private/ is never a target).
  2. A #anchor exists in the target page: GitHub heading slugs (with -1, -2 for repeats) or <a id="...">.
  3. README, CHANGELOG, SECURITY and every page under docs/ have a language twin (X.md / X.ru.md) and a language
     switch in their first lines.
  4. Private-link guard: a hyperlink to a repository of the organisation that is not known to be public (the
     catalog itself, metadata.yaml ecosystem entries with public: true, and the public repositories named in
     PUBLIC_REPOS) is an error: once the catalog is public such a link is a 404 for readers and crawlers.

    python3 tools/check_links.py [--root PATH]       # exit 1 on any error
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog  # noqa: E402

LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)|!\[[^\]]*\]\(([^)\s]+)\)|(?:src|href|srcset)=\"([^\"]+)\"")
HEAD = re.compile(r"^(#{1,6})\s+(.*?)\s*#*$")
AID = re.compile(r'<a id="([^"]+)"')
FENCE = re.compile(r"^\s*```")
PUBLIC_REPOS = {"asrp_research_hub", "asrp_arcanum12th_documents", "asrp_asrp.press_documents",
                "asrp_asrp.media_documents", "asrp_ecosystem_marketing", "asrp_all_memory"}
GH_REPO = re.compile(r"^https?://github\.com/AdvancedScientificResearchProjects/([^/#?]+)", re.I)


def gh_slug(h: str) -> str:
    h = re.sub(r"<[^>]+>", "", h)
    h = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h).replace("`", "").replace("*", "")
    return re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-")


_anchors: dict[Path, set[str]] = {}


def anchors(path: Path) -> set[str]:
    if path not in _anchors:
        seen, out, fence = {}, {""}, False
        for line in path.read_text(encoding="utf-8").splitlines():
            if FENCE.match(line):
                fence = not fence
                continue
            if fence:
                continue
            m = HEAD.match(line)
            if m:
                s = gh_slug(m.group(2))
                n = seen.get(s, 0)
                out.add(s if n == 0 else f"{s}-{n}")
                seen[s] = n + 1
            out.update(AID.findall(line))
        _anchors[path] = out
    return _anchors[path]


def pages(root: Path) -> list[Path]:
    names = ["README.md", "README.ru.md", "CHANGELOG.md", "CHANGELOG.ru.md", "SECURITY.md", "SECURITY.ru.md",
             "AGENTS.md", "CLAUDE.md"]
    out = [root / n for n in names] + sorted((root / "docs").rglob("*.md"))
    return [p for p in out if p.is_file()]


def check(root: Path) -> tuple[list[str], int, int]:
    root = root.resolve()
    m = catalog.load(root)
    public = set(PUBLIC_REPOS) | {m["repo"].lower()} | {e["repo"].lower() for e in m["ecosystem"]}
    errors, n_links, ps = [], 0, pages(root)
    for page in ps:
        rp = page.relative_to(root).as_posix()
        lines = page.read_text(encoding="utf-8").splitlines()
        if rp.startswith("docs/") or rp.split(".")[0] in ("README", "CHANGELOG", "SECURITY"):
            twin = page.with_name(page.name[:-6] + ".md") if page.name.endswith(".ru.md") else page.with_name(page.name[:-3] + ".ru.md")
            if not twin.exists():
                errors.append(f"{rp}: no language twin {twin.name}")
            if not any("English" in ln and "Русск" in ln for ln in lines[:5]):
                errors.append(f"{rp}: no language switch in the first lines")
        fence = False
        for i, line in enumerate(lines, 1):
            if FENCE.match(line):
                fence = not fence
            if fence or line.lstrip().startswith("<!--"):
                continue
            for mm in LINK.finditer(line):
                target = mm.group(1) or mm.group(2) or mm.group(3)
                n_links += 1
                g = GH_REPO.match(target)
                if g and g.group(1).lower().removesuffix(".git") not in public:
                    errors.append(f"{rp}:{i}: link to a repository not known to be public: {target}")
                    continue
                if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
                    continue
                path, _, anchor = target.partition("#")
                dest = (page.parent / unquote(path)).resolve() if path else page
                try:
                    drel = dest.relative_to(root).as_posix()
                except ValueError:
                    errors.append(f"{rp}:{i}: link leaves the repository: {target}")
                    continue
                if drel == "private" or drel.startswith("private/"):
                    errors.append(f"{rp}:{i}: link into the closed module: {target}")
                    continue
                if not dest.exists():
                    errors.append(f"{rp}:{i}: missing target: {target}")
                elif anchor and dest.suffix == ".md" and anchor not in anchors(dest):
                    errors.append(f"{rp}:{i}: missing anchor #{anchor} in {drel}")
    return errors, len(ps), n_links


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=str(catalog.ROOT), help="catalog root (default: this repository)")
    a = ap.parse_args(argv)
    errors, n_pages, n_links = check(Path(a.root))
    for e in errors:
        print(e)
    print(f"checked {n_pages} pages, {n_links} links: {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
