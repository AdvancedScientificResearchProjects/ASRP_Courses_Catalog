"""Content and determinism rules of the generated catalog (BRIEF: hard content rules, owner decisions 2026-12-19)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import build_all
import build_knowledge_map
import build_pages
import build_visuals
import catalog
import check_links
from catalog import short

ROR = "https://ror.org/03v7hjb52"
BANNED = ["proven", "peer-reviewed", "approved", "validated", "clinically", "mit-level", "guaranteed",
          "доказано", "рецензир", "одобрено", "гарантир"]
# English words as whole words; Russian entries are stems (any ending)
BANNED_RE = re.compile(r"\b(" + "|".join(re.escape(w) + (r"\w*" if re.match(r"[а-я]", w) else r"\b") for w in BANNED) + ")", re.I)
PRICE = re.compile(r"[$€₽£₸¥]|\b(USD|EUR|RUB|KZT|UAH)\b|\b\d[\d\s,.]*\s*(руб|тенге|грн)|\bprice\b|\bцен[аы]\b", re.I)
STUDENTS = re.compile(r"\b\d[\d\s,.]*\s*(students?|learners?|enrolled|participants?|студент\w*|учени\w*|слушател\w*|участник\w*)", re.I)


def outputs(root: Path) -> list[Path]:
    files = build_pages.render(catalog.load(root)).keys()
    out = [root / f for f in files]
    out += sorted((root / "docs" / "assets").rglob("*.svg"))   # visuals/ and knowledge-map/
    return out


def titles(root: Path) -> list[str]:
    m = catalog.load(root)
    t = []
    for c in m["courses"]:
        t += [c["title_en"], c["title_ru"], short(c, "en"), short(c, "ru")]
    return sorted(set(t), key=len, reverse=True)


def strip_titles(text: str, ts: list[str]) -> str:
    from html import unescape
    text = unescape(text)
    for t in ts:
        text = text.replace(t, " ")
    return text


def test_check_clean_after_build(built_root):
    assert build_visuals.main(["--root", str(built_root), "--check"]) == 0
    assert build_knowledge_map.main(["--root", str(built_root), "--check"]) == 0
    assert build_pages.main(["--root", str(built_root), "--check"]) == 0


def test_build_is_deterministic(fixture_root):
    before = {p: p.read_bytes() for p in outputs(fixture_root)}
    assert build_all.main(["--root", str(fixture_root)]) == 0
    after = {p: p.read_bytes() for p in outputs(fixture_root)}
    assert before == after


def test_links_resolve(built_root):
    errors, _, n = check_links.check(built_root)
    assert not errors, "\n".join(errors)
    assert n > 0


def test_no_banned_words_outside_titles(built_root):
    ts = titles(built_root)
    bad = []
    for p in outputs(built_root):
        text = strip_titles(p.read_text(encoding="utf-8"), ts)
        for mm in BANNED_RE.finditer(text):
            i = mm.start()
            bad.append(f"{p.relative_to(built_root)}: {mm.group(0)!r} … {text[max(0, i - 60):i + 40]!r}")
    assert not bad, "\n".join(bad)


def test_banned_word_check_sees_titles(fixture_root):
    """The fixture title carries 'Proven' / 'доказано': it must appear only as the quoted site title."""
    card = (fixture_root / "docs/courses/fx-cards.md").read_text(encoding="utf-8")
    assert "Proven" in card
    assert not BANNED_RE.search(strip_titles(card, titles(fixture_root)))


def test_no_prices_or_currency(built_root):
    bad = []
    for p in outputs(built_root):
        if p.name in ("LICENSE", "LICENSE-CODE", "NOTICE"):
            continue
        text = strip_titles(p.read_text(encoding="utf-8"), titles(built_root))
        for mm in PRICE.finditer(text):
            if p.name in ("AGENTS.md", "SECURITY.md", "SECURITY.ru.md", "llms.txt") and mm.group(0).lower().startswith(("price", "цен")):
                continue  # the rule "no prices" itself
            bad.append(f"{p.relative_to(built_root)}: {mm.group(0)!r}")
    assert not bad, "\n".join(bad)


def test_no_student_counts(built_root):
    bad = [f"{p.relative_to(built_root)}: {mm.group(0)!r}" for p in outputs(built_root)
           for mm in STUDENTS.finditer(p.read_text(encoding="utf-8"))]
    assert not bad, "\n".join(bad)


def test_every_card_has_its_frame_under_the_title(built_root):
    m = catalog.load(built_root)
    for c in m["courses"]:
        for lang in ("en", "ru"):
            page = built_root / build_pages.md(f"docs/courses/{c['slug']}", lang)
            lines = page.read_text(encoding="utf-8").splitlines()
            h1 = next(i for i, ln in enumerate(lines) if ln.startswith("# "))
            assert lines[h1][2:] == c[f"title_{lang}"], page
            head = "\n".join(lines[h1:h1 + 10])
            for f in c["frames"]:
                text = m["frames"][f][lang]
                core = text.split(". ", 1)[-1] if ". " in text else text
                assert core[:40] in head, f"{page.name}: frame {f} missing under the title"
            if c[f"caveat_{lang}"]:
                assert c[f"caveat_{lang}"] in head, f"{page.name}: caveat missing under the title"


def test_buy_link_only_when_on_sale(built_root):
    m = catalog.load(built_root)
    for c in m["courses"]:
        text = (built_root / f"docs/courses/{c['slug']}.md").read_text(encoding="utf-8")
        if c["status"] == "on-sale" and c["url_en"]:
            assert c["url_en"] in text
        if c["status"] != "on-sale":
            assert "arcanum12th.education/en/courses" not in text
            assert "In development, not on sale" in text


def test_no_lord_honorific(built_root):
    for p in outputs(built_root):
        assert not re.search(r"\bLord\b|\bЛорд\b", p.read_text(encoding="utf-8")), p


def test_jsonld_parses_and_names_the_organisation(built_root):
    data = json.loads((built_root / "docs/data/catalog.jsonld").read_text(encoding="utf-8"))
    graph = data["@graph"]
    org = [n for n in graph if n.get("@type") == "Organization"]
    assert org and org[0]["@id"] == ROR and org[0]["alternateName"] == "ASRP"
    lst = next(n for n in graph if n.get("@type") == "ItemList")
    courses = [e["item"] for e in lst["itemListElement"]]
    assert len(courses) == lst["numberOfItems"] == len(catalog.load(built_root)["courses"])
    for c in courses:
        assert c["@type"] == "Course"
        assert c["provider"]["@id"] == ROR
        assert "offers" not in c and "price" not in json.dumps(c).lower()


def test_citation_version_from_metadata(built_root):
    m = catalog.load(built_root)
    cff = (built_root / "CITATION.cff").read_text(encoding="utf-8")
    assert f'version: "{m["version"]}"' in cff
    assert f"date-released: {m['date']}" in cff


def test_svgs_self_contained_and_phone_width(built_root):
    for p in sorted((built_root / "docs/assets").rglob("*.svg")):
        s = p.read_text(encoding="utf-8")
        assert "<image" not in s and "@import" not in s and "url(http" not in s and "@font-face" not in s, p
        assert not re.search(r'(?:xlink:)?href="(?!#)', s), p
        if "-mobile" in p.name:
            w = int(re.search(r'<svg[^>]*\bwidth="(\d+)"', s).group(1))
            assert w <= 600, p


def test_motion_only_in_desktop_hero_and_guarded(built_root):
    """At most one CSS effect, desktop hero only, behind prefers-reduced-motion; no SMIL, no script; still = base."""
    for p in sorted((built_root / "docs/assets").rglob("*.svg")):
        s = p.read_text(encoding="utf-8")
        assert "<script" not in s and "<animate" not in s and "<set " not in s, p
        if "@keyframes" in s or "animation:" in s:
            assert re.fullmatch(r"hero-banner\.(en|ru)\.svg", p.name), p
            assert "@media (prefers-reduced-motion:no-preference)" in s, p
            assert s.count("@keyframes") == 1, p
            assert all('opacity="0"' in el for el in re.findall(r'<[^>]*class="devpulse"[^>]*>', s)), p


def test_private_items_have_no_url(built_root):
    m = catalog.load(built_root)
    for c in m["courses"]:
        for h in c["hub"]:
            if not h["public"]:
                assert h["url"] is None
    for p in outputs(built_root):
        s = p.read_text(encoding="utf-8")
        assert "ASRP_All_Memory/" not in s or p.name == "project.yaml", p
        assert "](private/" not in s and "](../../private" not in s, p


def test_knowledge_map_in_readme(built_root):
    for lang in ("en", "ru"):
        readme = (built_root / build_pages.md("README", lang)).read_text(encoding="utf-8")
        assert f"docs/assets/knowledge-map/knowledge-map.{lang}.svg" in readme
        assert f"docs/assets/knowledge-map/knowledge-map-mobile.{lang}.svg" in readme


def test_dev_course_card_hides_outcome_and_format_findings(built_root):
    m = catalog.load(built_root)
    for c in m["courses"]:
        if c["status"] == "on-sale":
            continue
        for lang in ("en", "ru"):
            card = (built_root / build_pages.md(f"docs/courses/{c['slug']}", lang)).read_text(encoding="utf-8")
            for f in m["knowledge"].get(c["slug"]) or []:
                if build_pages.DEV_HIDDEN.search(f["en"]):
                    assert f[lang] not in card, f["id"]


HUB_STUDIES = "https://github.com/AdvancedScientificResearchProjects/ASRP_Research_Hub/blob/main/docs/studies/"


def test_private_study_links_only_its_hub_stub_page(built_root):
    m = catalog.load(built_root)
    for c in m["courses"]:
        for h in c["hub"]:
            if h["public"]:
                continue
            for lang in ("en", "ru"):
                card = (built_root / build_pages.md(f"docs/courses/{c['slug']}", lang)).read_text(encoding="utf-8")
                title = h["title_ru"] if lang == "ru" else h["title"]
                line = next(ln for ln in card.splitlines() if title in ln and ln.startswith("- "))
                urls = re.findall(r"\]\(([^)]+)\)", line)
                if h["page"]:
                    assert urls == [f"{HUB_STUDIES}{h['slug']}{'.ru' if lang == 'ru' else ''}.md"], line
                else:
                    assert urls == [], line


def test_generated_by_markers(built_root):
    assert "generated by tools/build_pages.py" in (built_root / "llms.txt").read_text(encoding="utf-8")
    assert (built_root / "CITATION.cff").read_text(encoding="utf-8").startswith("# generated by tools/build_pages.py")
    for p in sorted((built_root / "docs/assets").rglob("*.svg")):
        assert "generated by tools/" in p.read_text(encoding="utf-8"), p


def test_jsonld_dataset_and_no_isrelatedto(built_root):
    text = (built_root / "docs/data/catalog.jsonld").read_text(encoding="utf-8")
    graph = json.loads(text)["@graph"]
    ds = [n for n in graph if n.get("@type") == "Dataset"]
    assert len(ds) == 1
    assert "isRelatedTo" not in text


def test_citation_names_the_ror_without_breaking_cff_120(built_root):
    import yaml
    cff = (built_root / "CITATION.cff").read_text(encoding="utf-8")
    assert ROR in cff
    allowed = {"address", "alias", "city", "country", "date-end", "date-start", "email", "fax", "location", "name",
               "orcid", "post-code", "region", "tel", "website"}       # CFF 1.2.0 entity keys (additionalProperties: false)
    for a in yaml.safe_load(cff)["authors"]:
        assert set(a) <= allowed, a


def test_llms_link_text_is_the_short_name(built_root):
    m = catalog.load(built_root)
    llms = (built_root / "llms.txt").read_text(encoding="utf-8")
    for c in m["courses"]:
        assert f"- [{short(c, 'en')}](" in llms, c["slug"]


def test_open_gaps_follow_metadata(built_root):
    import yaml
    m = catalog.load(built_root)
    gaps = (m["meta"].get("catalog") or {}).get("open_gaps") or []
    proj = yaml.safe_load((built_root / ".asrp/project.yaml").read_text(encoding="utf-8"))
    assert (proj["repository_standard"]["open_gaps"] or []) == gaps
