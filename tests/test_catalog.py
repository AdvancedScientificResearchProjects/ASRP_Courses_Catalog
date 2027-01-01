"""Content and determinism rules of the generated catalog (BRIEF: hard content rules, owner decisions 2026-12-19;
the price rule was changed by the owner on 2026-12-29: public website prices are shown)."""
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
from conftest import REPO, real_built

ROR = "https://ror.org/03v7hjb52"
BANNED = ["proven", "peer-reviewed", "approved", "validated", "clinically", "mit-level", "guaranteed",
          "доказано", "рецензир", "одобрено", "гарантир"]
# English words as whole words; Russian entries are stems (any ending)
BANNED_RE = re.compile(r"\b(" + "|".join(re.escape(w) + (r"\w*" if re.match(r"[а-я]", w) else r"\b") for w in BANNED) + ")", re.I)
# money anywhere: a currency sign, code or word (prices are allowed only where a course price is rendered)
MONEY = re.compile(r"[$€₽£₸¥]|\b(USD|EUR|RUB|KZT|UAH)\b|доллар\w*|\bdollars?\b|\b\d[\d\s,.]*\s*(руб|тенге|грн)", re.I)
PRICE_EN = re.compile(r"(?<![\d,.])(\d{1,3}(?:,\d{3})*) USD(?!\w)")
PRICE_RU = re.compile(r"(?<![\d\u00a0])(\d{1,3}(?:\u00a0\d{3})*)\u00a0доллар(?:а|ов)?\u00a0США(?!\w)")
PRICE_EXTRAS = re.compile(r"\bdiscount|\binstal?lment|\bpromo|\bold price|скидк|рассрочк|промокод|стар\w+ цен", re.I)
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


# ------------------------------------------------------------------ prices (owner decision 2026-12-29)
def raw_prices(root: Path) -> dict:
    """{slug: price record or None}, read straight from the course files, not through the generator's reader."""
    import yaml
    out = {}
    for p in sorted((root / "data" / "courses").glob("*.yaml")):
        out[p.stem] = yaml.safe_load(p.read_text(encoding="utf-8")).get("price")
    return out


def shown(text: str, lang: str) -> list[int]:
    """Every amount rendered as a course price in the text."""
    return [int(re.sub(r"\D", "", x)) for x in (PRICE_RU if lang == "ru" else PRICE_EN).findall(text)]


def course_line(text: str, slug: str) -> str:
    """The list entry of a course (README and course index: "- **[", llms.txt: "- [")."""
    entry = re.compile(rf"- (\*\*)?\[[^\]]*\]\((\S*/)?{re.escape(slug)}(\.ru)?\.md\)(\*\* — |: )")
    lines = [ln for ln in text.splitlines() if entry.match(ln)]
    assert len(lines) == 1, (slug, lines)
    return lines[0]


def price_places(root: Path):
    """(file, lang, slug, line): every line on which a course price may stand."""
    raw = raw_prices(root)
    for slug in raw:
        for lang in ("en", "ru"):
            card = root / build_pages.md(f"docs/courses/{slug}", lang)
            label = "**Цена:** " if lang == "ru" else "**Price:** "
            lines = [ln for ln in card.read_text(encoding="utf-8").splitlines() if ln.startswith(label)]
            assert len(lines) == 1, (card.name, lines)
            yield card, lang, slug, lines[0]
            for stem in ("README", "docs/courses/README"):
                p = root / build_pages.md(stem, lang)
                yield p, lang, slug, course_line(p.read_text(encoding="utf-8"), slug)
        yield root / "llms.txt", "en", slug, course_line((root / "llms.txt").read_text(encoding="utf-8"), slug)


        if raw[slug]:
            lines = [ln for ln in (root / "llms.txt").read_text(encoding="utf-8").splitlines()
                     if ln.startswith("  - [") and f"/courses/{slug}.ru.md) — " in ln]
            assert len(lines) == 1
            rec = raw[slug]
            assert rec["source"] in lines[0] and rec["price_as_of"] in lines[0]
            yield root / "llms.txt", "ru", slug, lines[0]


def test_readiness_requires_a_real_calendar_date():
    for d, valid in [("2026-02-29", False), ("2024-02-29", True), ("2027-13-04", False)]:
        record = {"readiness": {"state": "ready", "lessons_ready": 2, "as_of": d}}
        assert bool(catalog._readiness(record, "sample", "on-sale", [])) == valid


def test_price_records_are_complete(built_root):
    m = catalog.load(built_root)
    assert not [w for w in m["warnings"] if "price" in w]
    raw = raw_prices(built_root)
    assert any(raw.values()), "no course with a price: the price rules are not exercised"
    for slug, p in raw.items():
        c = m["by_slug"][slug]
        if p is None:
            assert c["price"] is None
            continue
        assert set(p) == {"amount", "currency", "price_as_of", "source"}, slug
        assert c["status"] == "on-sale" and p["source"] in (c["url_en"], c["url_ru"]), slug
        assert c["price"] == {"amount": p["amount"], "currency": p["currency"], "as_of": p["price_as_of"], "source": p["source"]}


def test_incomplete_price_is_dropped_with_a_warning():
    url = "https://arcanum12th.education/en/courses/x"
    good = {"amount": 1000, "currency": "USD", "price_as_of": "2026-12-29", "source": url}
    W: list = []
    assert catalog._price({"price": good}, "x", "on-sale", (url, None), W) and not W
    bad = [{**good, "amount": "1,000"}, {**good, "amount": 0}, {**good, "amount": True}, {**good, "currency": "EUR"},
           {**good, "price_as_of": "2026-02-29"}, {**good, "price_as_of": None}, {**good, "source": None}, {**good, "source": "https://example.org"}, 1000]
    for i, p in enumerate(bad, 1):
        assert catalog._price({"price": p}, "x", "on-sale", (url, None), W) is None, p
        assert len(W) == i, p
    assert catalog._price({"price": good}, "x", "in-development", (None, None), W) is None and len(W) == len(bad) + 1


def test_every_shown_price_equals_the_data(built_root):
    raw = raw_prices(built_root)
    status = {c["slug"]: c["status"] for c in catalog.load(built_root)["courses"]}
    for p, lang, slug, line in price_places(built_root):
        rec = raw[slug]
        assert shown(line, lang) == ([rec["amount"]] if rec else []), (p.name, slug, line)
        if rec is None and status[slug] == "on-sale":
            assert ("см. сайт школы" if lang == "ru" else "see the school website") in line, (p.name, slug, line)


def test_prices_carry_their_date_once_per_page(built_root):
    raw = raw_prices(built_root)
    note = {"en": "the website is authoritative", "ru": "верна цена на сайте"}
    for lang in ("en", "ru"):
        for slug, rec in raw.items():
            text = (built_root / build_pages.md(f"docs/courses/{slug}", lang)).read_text(encoding="utf-8")
            assert text.count(note[lang]) == (1 if rec else 0), (slug, lang)
            if rec:
                line = next(ln for ln in text.splitlines() if note[lang] in ln)
                assert rec["price_as_of"] in line and shown(line, lang) == [rec["amount"]], (slug, line)
        pages = [build_pages.md("README", lang), build_pages.md("docs/courses/README", lang)] + (["llms.txt"] if lang == "en" else [])
        for page in pages:
            lines = [ln for ln in (built_root / page).read_text(encoding="utf-8").splitlines() if note[lang] in ln]
            assert len(lines) == 1, (page, lines)
            assert all(r["price_as_of"] in lines[0] for r in raw.values() if r), (page, lines)


def test_money_only_where_a_course_price_is_rendered(built_root):
    allowed: dict = {}
    for p, lang, _, line in price_places(built_root):
        allowed.setdefault(p, {})[line] = lang
    ts, bad = titles(built_root), []
    for p in outputs(built_root):
        if p.name in ("LICENSE", "LICENSE-CODE", "NOTICE"):
            continue
        text = p.read_text(encoding="utf-8")
        if p.name == "catalog.jsonld":      # offers are compared with the data in their own test
            data = json.loads(text)
            for n in data["@graph"]:
                for e in n.get("itemListElement", []):
                    e["item"].pop("offers", None)
            text = json.dumps(data, ensure_ascii=False)
        rest = []
        for ln in text.splitlines():
            if ln in allowed.get(p, {}):    # one price at most, and nothing else about money on the line
                ln = (PRICE_RU if allowed[p][ln] == "ru" else PRICE_EN).sub(" ", ln, count=1)
            rest.append(ln)
        bad += [f"{p.relative_to(built_root)}: {mm.group(0)!r}" for mm in MONEY.finditer(strip_titles("\n".join(rest), ts))]
    assert not bad, "\n".join(bad)


def test_no_discounts_or_old_prices_on_course_pages(built_root):
    pages = [p for p in outputs(built_root) if p.parent.name == "courses" or p.suffix == ".svg"
             or p.name in ("README.md", "README.ru.md", "llms.txt", "catalog.jsonld")]
    assert pages
    for p in pages:
        assert not PRICE_EXTRAS.search(strip_titles(p.read_text(encoding="utf-8"), titles(built_root))), p


def test_english_and_russian_pages_show_the_same_prices(built_root):
    stems = ["README", "docs/courses/README"] + [f"docs/courses/{s}" for s in raw_prices(built_root)]
    total = 0
    for stem in stems:
        en, ru = (shown((built_root / build_pages.md(stem, lang)).read_text(encoding="utf-8"), lang) for lang in ("en", "ru"))
        assert en == ru, stem
        total += len(en)
    assert total == 3 * sum(1 for p in raw_prices(built_root).values() if p)      # README, index, own card


def test_russian_price_wording():
    def ru(n):
        return build_pages.price_text({"price": {"amount": n, "currency": "USD"}}, "ru").replace("\u00a0", " ")
    assert [ru(n) for n in (3740, 3374, 3001, 990, 12011)] == [
        "3 740 долларов США", "3 374 доллара США", "3 001 доллар США", "990 долларов США", "12 011 долларов США"]


def test_jsonld_offers_match_the_data(built_root):
    raw = raw_prices(built_root)
    graph = json.loads((built_root / "docs/data/catalog.jsonld").read_text(encoding="utf-8"))["@graph"]
    courses = [e["item"] for n in graph if n.get("@type") == "ItemList" for e in n["itemListElement"]]
    assert {c["identifier"] for c in courses} == set(raw)
    for c in courses:
        rec = raw[c["identifier"]]
        if rec is None:
            assert "offers" not in c, c["identifier"]
            continue
        o = c["offers"]
        assert set(o) == {"@type", "price", "priceCurrency", "url", "description"}, c["identifier"]
        assert (o["@type"], o["price"], o["priceCurrency"], o["url"]) == ("Offer", rec["amount"], rec["currency"], rec["source"])
        assert rec["price_as_of"] in o["description"]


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


# ------------------------------------------------------------------ external review P2b: course type per course
def test_format_kind_is_derived_from_the_counts():
    def c(lessons, modules, status="on-sale"):
        return {"status": status, "format": {"lessons": (lessons, "site"), "modules": (modules, "site")}}
    assert catalog.format_kind(c(1, 1)) == "intro-lesson"
    assert catalog.format_kind(c(0, 1)) == "intro-lesson"
    assert catalog.format_kind(c(6, 1)) == "short-course"
    assert catalog.format_kind(c(52, 15)) == "programme"
    assert catalog.format_kind(c(0, 4)) == "programme"            # modules announced, lessons not listed yet
    assert catalog.format_kind(c(None, None)) == "unknown"
    assert catalog.format_kind(c(14, 6, "in-development")) == "in-development"
    assert catalog.format_kind({**c(1, 1), "format_type": "programme"}) == "programme"   # explicit override wins


def test_course_type_on_card_readme_llms_and_jsonld(built_root):
    m = catalog.load(built_root)
    llms = (built_root / "llms.txt").read_text(encoding="utf-8")
    ld = json.loads((built_root / "docs/data/catalog.jsonld").read_text(encoding="utf-8"))
    lst = next(n for n in ld["@graph"] if n.get("@type") == "ItemList")
    by_id = {e["item"]["identifier"]: e["item"] for e in lst["itemListElement"]}
    for lang in ("en", "ru"):
        readme = (built_root / build_pages.md("README", lang)).read_text(encoding="utf-8")
        for c in m["courses"]:
            label = build_pages.format_label(c, lang)
            card = (built_root / build_pages.md(f"docs/courses/{c['slug']}", lang)).read_text(encoding="utf-8")
            assert f"**{build_pages.L[lang]['fmt_type']}:** {label}" in card, c["slug"]
            line = next(ln for ln in readme.splitlines() if f"docs/courses/{c['slug']}" in ln and ln.startswith("- **["))
            assert label in line, (c["slug"], line)
    for c in m["courses"]:
        assert f"Type: {build_pages.format_label(c, 'en')}." in llms, c["slug"]
        node = by_id[c["slug"]]
        assert node["learningResourceType"] == build_pages.format_label(c, "en")
        for wrong in ("courseWorkload", "numberOfCredits", "hasCourseInstance", "timeRequired", "courseMode"):
            assert wrong not in node, (c["slug"], wrong)
        kind = catalog.format_kind(c)
        if kind == "intro-lesson":
            assert "programme" not in build_pages.format_label(c, "en").lower()
        if c["status"] != "on-sale":        # no size for a course not on sale
            assert not re.search(r"\d", build_pages.format_label(c, "en")), c["slug"]


# ------------------------------------------------------------------ external review P1c: program source
def test_program_block_states_its_source(built_root):
    m = catalog.load(built_root)
    for c in m["courses"]:
        if c["status"] != "on-sale" or not c["program"]["items"]:
            continue
        for lang in ("en", "ru"):
            card = (built_root / build_pages.md(f"docs/courses/{c['slug']}", lang)).read_text(encoding="utf-8")
            sec = card.split(f"## {build_pages.L[lang]['program_h']}\n", 1)[1].split("\n## ", 1)[0]
            note = next(ln for ln in sec.splitlines() if ln.startswith("*"))
            if c["program"]["source"].startswith("site"):
                assert note.startswith("*Per the school's published programme" if lang == "en"
                                       else "*По опубликованной программе школы"), (c["slug"], note)
            else:
                assert note.startswith("*Per the course repository draft (in development, may change)" if lang == "en"
                                       else "*По черновику репозитория курса (в разработке, может измениться)"), (c["slug"], note)


# ------------------------------------------------------------------ external review P1d: warnings kept apart
def test_health_warnings_are_kept_apart_by_source(built_root):
    m = catalog.load(built_root)
    llms = (built_root / "llms.txt").read_text(encoding="utf-8")
    assessed = re.compile(r"school (has |had )?(assessed|evaluated|screened|reviewed)|school'?s? (clinical|risk|safety) "
                          r"(assessment|review)|assessed by the school|школа (оценила|проверила)", re.I)
    seen = 0
    for c in m["courses"]:
        parts = {x["kind"]: x for x in c["caveat_parts"]}
        if not parts:
            continue
        seen += 1
        for lang in ("en", "ru"):
            t = build_pages.L[lang]
            card = (built_root / build_pages.md(f"docs/courses/{c['slug']}", lang)).read_text(encoding="utf-8")
            lines = card.splitlines()
            h1 = next(i for i, ln in enumerate(lines) if ln.startswith("# "))
            head = lines[h1:h1 + 12]
            order = []
            for k in catalog.CAVEAT_KINDS:
                if k == "disclaimer" and ("health" in c["frames"] or k in parts) or k in parts:
                    ln = next(x for x in head if f"**{t['cav_lbl'][k]}:**" in x)
                    order.append(head.index(ln))
                    if k in parts:
                        assert parts[k][lang] in ln, (c["slug"], k)
            assert order == sorted(order), c["slug"]
            if "health" in c["frames"]:   # the catalog's disclaimer carries the health frame, shown once
                dis = next(x for x in head if f"**{t['cav_lbl']['disclaimer']}:**" in x)
                assert m["frames"]["health"][lang] in dis
                assert sum(m["frames"]["health"][lang] in x for x in head) == 1
            for x in parts.values():
                assert not assessed.search(x[lang]), (c["slug"], x[lang])
        block = llms.split(f"- [{short(c, 'en')}](", 1)[1].split("\n- [", 1)[0]
        for k in parts:
            ln = next(x for x in block.splitlines() if x.startswith(f"  - {build_pages.L['en']['cav_lbl'][k]}: "))
            assert parts[k]["en"] in ln, (c["slug"], k)
        assert "Note:" not in block or c["caveat_en"]
    assert seen, "no course with caveat_parts: the P1d structure is not exercised"


def test_lucid_dreams_card_separates_programme_disclaimer_precautions(built_root):
    m = catalog.load(built_root)
    if "lucid-dreams" not in m["by_slug"]:
        return
    c = m["by_slug"]["lucid-dreams"]
    assert [x["kind"] for x in c["caveat_parts"]] == list(catalog.CAVEAT_KINDS)
    assert not c["caveat_en"] and not c["caveat_ru"]       # nothing left in an unlabelled Note line
    prog = next(x for x in c["caveat_parts"] if x["kind"] == "programme")["en"]
    assert "medical advice" not in prog and "doctor" not in prog
    pre = next(x for x in c["caveat_parts"] if x["kind"] == "precautions")["en"]
    assert "site" not in pre and "school" not in pre


# ------------------------------------------------------------------ external review P1a: JSON-LD roles
def test_jsonld_school_brand_and_provider_roles(built_root):
    m = catalog.load(built_root)
    g = json.loads((built_root / "docs" / "data" / "catalog.jsonld").read_text(encoding="utf-8"))["@graph"]
    school_url = m["school"]["url"].rstrip("/")
    schools = [n for n in g if n.get("@type") == "EducationalOrganization"]
    assert len(schools) == 1
    school = schools[0]
    assert school["url"] == school_url and school["name"] == m["school"]["name"]
    assert school["parentOrganization"] == {"@id": ROR}
    org = next(n for n in g if n.get("@type") == "Organization" and n.get("@id") == ROR)
    assert org["brand"] == {"@id": school["@id"]}
    courses = [x["item"] for n in g if n.get("@type") == "ItemList" for x in n["itemListElement"]]
    assert courses
    for c in courses:
        assert c["provider"]["@id"] == ROR, c["identifier"]          # the legal provider stays ASRP LLC
        assert c["publisher"] == {"@id": school["@id"]}, c["identifier"]
        assert "brand" not in c                                      # not a schema.org Course property
    for c in courses:        # an offer stands only on a course; test_jsonld_offers_match_the_data checks its content
        c.pop("offers", None)
    text = json.dumps(g)
    for wrong in ('"offers"', '"price"', '"priceCurrency"', '"Offer"'):
        assert wrong not in text


# ------------------------------------------------------------------ external review P1b: research-link caveat
def test_research_link_caveat_everywhere(built_root):
    m = catalog.load(built_root)
    cav = build_knowledge_map.LINK_CAVEAT
    linked = [c for c in m["courses"] if c["hub"] or c["hub_publications"]]
    assert linked, "no course with a research link: the P1b caveat is not exercised"
    for lang in ("en", "ru"):
        for suf in ("", "-mobile"):
            svg = (built_root / build_knowledge_map.OUT_REL / f"{build_knowledge_map.NAME}{suf}.{lang}.svg").read_text(encoding="utf-8")
            title = re.search(r"<title[^>]*>(.*?)</title>", svg, re.S).group(1)
            desc = re.search(r"<desc[^>]*>(.*?)</desc>", svg, re.S).group(1)
            from html import unescape
            assert cav[lang] in unescape(title)
            # the caveat sits on every description row that names a research link, and in the closing note
            for c in linked:
                row = next(ln for ln in unescape(desc).splitlines() if ln.startswith(short(c, lang) + " ("))
                assert cav[lang] in row, (lang, c["slug"])
        readme = (built_root / build_pages.md("README", lang)).read_text(encoding="utf-8")
        sec = readme.split(f"## {build_knowledge_map.T[lang]['readme_h']}\n", 1)[1].split("\n## ", 1)[0]
        alt = re.search(r'<img [^>]*knowledge-map[^>]*alt="([^"]*)"', sec).group(1)
        from html import unescape
        assert cav[lang] in unescape(alt)
        caption = next(ln for ln in sec.splitlines() if ln.startswith("*") and cav[lang] in ln)
        for c in linked:
            if "esoteric" in c["frames"]:
                assert short(c, lang) in caption, (lang, c["slug"])
    llms = (built_root / "llms.txt").read_text(encoding="utf-8")
    g = json.loads((built_root / "docs" / "data" / "catalog.jsonld").read_text(encoding="utf-8"))["@graph"]
    by_id = {x["item"]["identifier"]: x["item"] for n in g if n.get("@type") == "ItemList" for x in n["itemListElement"]}
    for c in linked:
        block = llms.split(f"- [{short(c, 'en')}](", 1)[1].split("\n- [", 1)[0]
        ln = next(x for x in block.splitlines() if x.startswith("  - Related ASRP research"))
        assert cav["en"] in ln, c["slug"]
        ments = by_id[c["slug"]]["mentions"]
        assert len(ments) == len(c["hub"]) + len(c["hub_publications"])
        for x in ments:
            assert cav["en"] in x["description"], c["slug"]
            assert not BANNED_RE.search(x["description"])
            assert not re.search(r"\b(supports?|confirms?|proves?)\b(?! the course)", x["description"].replace(cav["en"], ""))
    for c in m["courses"]:
        if not (c["hub"] or c["hub_publications"]):
            assert "mentions" not in by_id[c["slug"]]


# ------------------------------------------------------------------ fact check 2026-12-21: as-of date stays visible
def test_site_check_date_visible(built_root):
    m = catalog.load(built_root)
    dates = build_pages.site_dates(m)
    assert dates
    llms = (built_root / "llms.txt").read_text(encoding="utf-8")
    for lang in ("en", "ru"):
        readme = (built_root / build_pages.md("README", lang)).read_text(encoding="utf-8")
        assert build_pages.L[lang]["list_asof"](", ".join(dates)) in readme
    for c in m["courses"]:
        if c["status"] != "on-sale":
            continue
        d = build_pages.site_date(c)
        assert f"on sale (school website, as of {d})" in llms, c["slug"]
        card = (built_root / build_pages.md(f"docs/courses/{c['slug']}", "en")).read_text(encoding="utf-8")
        assert f"**Status (as of {d}):**" in card, c["slug"]


_JUDGMENT = re.compile(r"not confirmed|myth|не подтвержд|миф", re.I)


def test_programme_part_holds_no_catalog_judgment(built_root):
    """'In the course itself' reports the course; the catalog's own verdicts go under its note (red team F1)."""
    m = catalog.load(built_root)
    for c in m["courses"]:
        for x in c["caveat_parts"]:
            if x["kind"] == "programme":
                for lang in ("en", "ru"):
                    assert not _JUDGMENT.search(x[lang]), (c["slug"], lang, x[lang])
        for lang in ("en", "ru"):
            card = (built_root / build_pages.md(f"docs/courses/{c['slug']}", lang)).read_text(encoding="utf-8")
            ln = next((y for y in card.splitlines() if y.startswith(f"**{build_pages.L[lang]['cav_lbl']['programme']}:**")), "")
            assert not _JUDGMENT.search(ln), (c["slug"], lang, ln)
    if "extrasensory" in m["by_slug"]:
        assert "programme" not in {x["kind"] for x in m["by_slug"]["extrasensory"]["caveat_parts"]}


def test_readme_programme_source_line_is_true_per_course(built_root):
    """README names every course whose programme is not from the site (red team F2)."""
    m = catalog.load(built_root)
    if not build_pages.site_dates(m):
        return
    for lang in ("en", "ru"):
        readme = (built_root / build_pages.md("README", lang)).read_text(encoding="utf-8")
        line = next(x for x in readme.splitlines() if x.startswith("*") and build_pages.site_dates(m)[0] in x)
        assert "programmes as on" not in line and "и программы — как" not in line
        draft, none = build_pages.programme_sources(m, lang)
        for c in m["courses"]:
            name = short(c, lang)
            kind = build_pages.programme_source(c)
            if kind == "site":
                continue
            assert name in line, (lang, c["slug"], kind, line)
        assert ("(repository draft)" in line or "(черновик репозитория)" in line) == bool(draft)
        assert ("(not published)" in line or "(не опубликована)" in line) == bool(none)


# Owner decision 2026-12-21: Artifacts and Breathing Practices show the programme as on the school website (one
# module, "Introduction"); the course repository draft topics appear nowhere in the public output or data.
DRAFT_TOPICS = {
    "artifacts": ["The artifact as a system", "Material, symbol and design", "Production and documentation",
                  "Magical machines and wearables", "Evaluation, ethics and operation", "Материал, символ и дизайн",
                  "Производство и документация", "Магические машины и носимые устройства",
                  "Оценка, этика и эксплуатация"],
    "breathing-practices": ["Physiology and baseline", "Safety and contraindications", "Slow breathing and rhythm",
                            "HRV and biofeedback", "Integration and practice", "Физиология и исходный уровень",
                            "Безопасность и противопоказания", "Медленное дыхание и ритм",
                            "ВСР и биологическая обратная связь", "Интеграция и практика"],
}


def test_no_repository_draft_topics_for_artifacts_and_breathing(built_root):
    m = catalog.load(built_root)
    for slug, topics in DRAFT_TOPICS.items():
        c = m["by_slug"].get(slug)
        if not c:
            continue
        assert c["program"]["source"].startswith("site"), slug
        assert [(it["en"], it["ru"]) for it in c["program"]["items"]] == [("Introduction", "Вступление")], slug
        assert "in development" in c["program_note_en"] and "в разработке" in c["program_note_ru"], slug
        files = outputs(built_root) + [built_root / "data" / "courses" / f"{slug}.yaml"]
        files += sorted((built_root / "knowledge").glob("*.yaml"))
        for f in files:
            text = f.read_text(encoding="utf-8").lower()
            for t in topics:
                assert t.lower() not in text, (slug, t, f.relative_to(built_root).as_posix())
        for lang in ("en", "ru"):
            card = (built_root / "docs" / "courses" / f"{slug}{'.ru' if lang == 'ru' else ''}.md").read_text(encoding="utf-8")
            assert build_pages.L[lang]["prog_site"] in card and build_pages.L[lang]["prog_draft"] not in card


def test_license_files_are_the_official_texts(built_root):
    """LICENSE is the vendored CC BY 4.0 legal code byte for byte (nothing prepended); LICENSE-CODE the MIT text."""
    lic = build_pages.LICENSE_DIR
    cc = (lic / "CC-BY-4.0.txt").read_bytes()
    assert cc.startswith(b"Attribution 4.0 International\n") and b"Creative Commons may be contacted at" in cc
    assert (built_root / "LICENSE").read_bytes() == cc
    mit = (built_root / "LICENSE-CODE").read_text(encoding="utf-8")
    assert mit.startswith("MIT License\n\nCopyright (c) 2023-2026 Advanced Scientific Research Projects LLC\n\nPermission")
    tmpl = (lic / "MIT.txt").read_text(encoding="utf-8")
    assert mit == tmpl.replace("[year]", "2023-2026").replace("[fullname]", "Advanced Scientific Research Projects LLC")
    notice = (built_root / "NOTICE").read_text(encoding="utf-8")
    assert "CC BY 4.0" in notice and "tools/ and tests/" in notice and "MIT" in notice
    assert "commercial product" in notice
    assert "license: CC-BY-4.0" in (built_root / "CITATION.cff").read_text(encoding="utf-8")


def test_readme_header_family_standard(built_root):
    """Family README header (as the research hub, press, school, patents): language switch, H1, lead, then one centred
    <picture> of the hero card (phone twin by media query, desktop SVG at width 100%) with a folded figure description.
    Inside the card: picture LEFT, text RIGHT (kicker, title, subtitle, chips), "ASRP" top right in cyan; every chip
    carries an icon. Phone twin: picture on top, the same text below (the hub's phone hero)."""
    from style import PHONE_MEDIA
    svg_attr = re.compile(r'<text x="([\d.]+)" y="([\d.]+)"[^>]*>([^<]*)</text>')
    for lang in ("en", "ru"):
        readme = (built_root / build_pages.md("README", lang)).read_text(encoding="utf-8")
        head = readme[:readme.index("<!-- asrp.memory:passport -->")]
        assert head.lstrip().startswith("**"), "language switch first"
        assert re.search(r"^# .+$", head, re.M), "H1 title"
        pic = re.search(r'<div align="center">\n<picture><source media="([^"]+)" srcset="docs/assets/visuals/'
                        rf'hero-banner-mobile\.{lang}\.svg"><img src="docs/assets/visuals/hero-banner\.{lang}\.svg" '
                        r'width="100%" alt="[^"]+"></picture>\n\n<details><summary>[^<]+</summary>.*?</details>\n\n?</div>',
                        head, re.S)
        assert pic, f"hero <picture> block ({lang})"
        assert pic.group(1) == PHONE_MEDIA
        assert head.index("# ") < head.index(re.search(r"^\*\*[^*]+\*\*$", head[head.index("# "):], re.M).group(0)) < pic.start()
        vis = built_root / "docs" / "assets" / "visuals"
        desk = (vis / f"hero-banner.{lang}.svg").read_text(encoding="utf-8")
        w = float(re.search(r'viewBox="0 0 ([\d.]+) ', desk).group(1))
        texts = svg_attr.findall(desk)
        brand = [t for t in texts if t[2] == "ASRP"]
        assert brand and float(brand[0][0]) > w * 0.9 and float(brand[0][1]) < 60, "ASRP mark top right"
        title = [t for t in texts if t[2] == build_visuals.T[lang]["title"]]
        assert title and float(title[0][0]) >= build_visuals.HERO_TEXT_X > w / 2, "title in the right column"
        art = re.findall(r'<circle cx="([\d.]+)" cy="[\d.]+" r="6\.5"', desk)   # course dots
        assert art and max(float(x) for x in art) < build_visuals.HERO_ART_X1 < build_visuals.HERO_TEXT_X, "picture left"
        pills = re.findall(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="30" rx="15"', desk)
        assert 2 <= len(pills) <= 4 and all(float(x) >= build_visuals.HERO_TEXT_X for x, _, _ in pills), "2-4 chips, right"
        for x, y, wd in pills:   # an icon inside every chip (circle or line within its left mark slot)
            x, y = float(x), float(y)
            marks = [float(cx) for cx, cy in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)"', desk)
                     if x < float(cx) < x + 30 and y < float(cy) < y + 30]
            assert marks, f"chip at {x},{y} has no icon ({lang})"
        phone = (vis / f"hero-banner-mobile.{lang}.svg").read_text(encoding="utf-8")
        pt = svg_attr.findall(phone)
        ty = [float(t[1]) for t in pt if t[2] == build_visuals.T[lang]["title"]]
        dots = [float(y) for y in re.findall(r'<circle cx="[\d.]+" cy="([\d.]+)" r="6\.5"', phone)]
        assert ty and dots and max(dots) < ty[0], "phone: picture on top, text below"


def test_publishing_routing_page(built_root):
    """ASRP publishing routing standard: docs/agents/PUBLISHING(.ru).md, linked from AGENTS.md, CLAUDE.md and README."""
    en = (built_root / "docs/agents/PUBLISHING.md").read_text(encoding="utf-8")
    ru = (built_root / "docs/agents/PUBLISHING.ru.md").read_text(encoding="utf-8")
    assert "| Material | Public | Closed module | Nowhere |" in en
    assert "| Материал | Публично | Закрытый модуль | Никуда |" in ru
    for dest in ("**Public**", "**Closed module**", "**Nowhere**"):
        assert dest in en
    for dest in ("**Публично**", "**Закрытый модуль**", "**Никуда**"):
        assert dest in ru
    sens = catalog.load(built_root)["repo"] + "_Sensitive"
    assert sens in en and sens in ru
    assert "| Student data: names, contacts, progress, payments | nowhere |" in en
    assert "| Lesson content, exercises, homework, lecture transcripts | closed module |" in en
    link = "(docs/agents/PUBLISHING.md)"
    agents = (built_root / "AGENTS.md").read_text(encoding="utf-8")
    assert link in agents and "before adding or moving anything" in agents
    claude = (built_root / "CLAUDE.md").read_text(encoding="utf-8")
    assert link in claude and "before adding or moving anything" in claude
    assert link in (built_root / "README.md").read_text(encoding="utf-8")
    assert "(docs/agents/PUBLISHING.ru.md)" in (built_root / "README.ru.md").read_text(encoding="utf-8")


# ------------------------------------------------------------------ owner decision 2026-12-21: UAP is a research course
UAP_CAVEAT = {"en": "Claims about UAP propulsion, materials and origin are hypotheses, not established facts; the course "
                    "does not confirm that any such technology exists.",
              "ru": "Утверждения о движителях, материалах и происхождении UAP — гипотезы, а не установленные факты; курс "
                    "не подтверждает, что такие технологии существуют."}


def test_uap_course_is_research_framed():
    """UAP Reverse Engineering: frame `research` (not esoteric), the hypotheses caveat on card EN/RU, llms.txt and
    JSON-LD, still in development with no buy link and no programme, and no banned word outside the title."""
    if not real_built():
        import pytest
        pytest.skip("real catalog not built")
    m = catalog.load(REPO)
    c = next(x for x in m["courses"] if x["slug"] == "uap-reverse-engineering")
    assert c["frames"] == ["research"] and "esoteric" not in c["frames"]
    assert c["status"] == "in-development" and not c["url_en"] and not c["url_ru"]
    assert "research" in m["frames"] and m["frames"]["research"]["en"] and m["frames"]["research"]["ru"]
    ts = titles(REPO)
    for lang in ("en", "ru"):
        assert UAP_CAVEAT[lang] in c["caveat_" + lang]
        card = (REPO / build_pages.md("docs/courses/uap-reverse-engineering", lang)).read_text(encoding="utf-8")
        head = card.split("\n## ", 1)[0]
        assert UAP_CAVEAT[lang] in head
        assert build_pages.L[lang]["frame_label"]["research"] in head
        assert build_pages.L[lang]["frame_label"]["esoteric"] not in card
        assert not re.search(r"esoteric|эзотер", card, re.I)
        assert not BANNED_RE.search(strip_titles(card, ts))
    llms = (REPO / "llms.txt").read_text(encoding="utf-8")
    block = llms.split(f"- [{short(c, 'en')}](", 1)[1].split("\n- [", 1)[0]
    assert UAP_CAVEAT["en"] in block and not re.search(r"esoteric|practice and tradition", block, re.I)
    g = json.loads((REPO / "docs" / "data" / "catalog.jsonld").read_text(encoding="utf-8"))["@graph"]
    item = next(x["item"] for n in g if n.get("@type") == "ItemList" for x in n["itemListElement"]
                if x["item"]["identifier"] == c["slug"])
    blob = json.dumps(item, ensure_ascii=False)
    assert UAP_CAVEAT["en"] in blob and not re.search(r"esoteric|practice and tradition", blob, re.I)
    for lang in ("en", "ru"):
        svgs = sorted((REPO / "docs/assets/visuals").glob(f"*uap-reverse-engineering*.{lang}.svg"))
        assert svgs
        for p in svgs:
            text = p.read_text(encoding="utf-8")
            assert "Practice and tradition" not in text and "Практика и традиция" not in text, p.name


def test_frame_label_names_only_the_course_own_frames(built_root):
    """Knowledge-map description rows (README text list, figure desc): each course's ◆ frame label names only frames
    it has (UAP: hypotheses; never practice or medical wording it does not carry)."""
    from html import unescape
    m = catalog.load(built_root)
    for lang in ("en", "ru"):
        w = build_knowledge_map.T[lang]["frame_w"]
        readme = (built_root / build_pages.md("README", lang)).read_text(encoding="utf-8")
        svg = unescape((built_root / "docs/assets/knowledge-map" / f"knowledge-map.{lang}.svg").read_text(encoding="utf-8"))
        for c in m["courses"]:
            for text in (readme, svg):
                row = next((ln for ln in text.splitlines() if ln.lstrip("- ").startswith(short(c, lang) + " (")
                            and build_knowledge_map.T[lang]["d_mem"] in ln), None)
                if row is None:
                    continue
                head = row.split("):", 1)[0]
                for f, word in w.items():
                    if f not in c["frames"]:
                        assert f"{build_knowledge_map.T[lang]['frame_k']}: " not in head or word not in head.split(
                            build_knowledge_map.T[lang]["frame_k"] + ": ", 1)[1], (lang, c["slug"], f)
                if any(f in c["frames"] for f in build_knowledge_map.CAVEAT):
                    assert build_knowledge_map.frame_label(c, lang) in head, (lang, c["slug"])


# ------------------------------------------------------------------ owner decisions 2026-12-29: diploma, readiness, contours
def test_a_course_ends_in_accreditation_and_a_diploma_not_a_certificate(built_root):
    word = re.compile(r"\bcertificates?\b|сертификат", re.I)
    for p in outputs(built_root):
        if p.name.startswith("CHANGELOG") or p.name in ("AGENTS.md", "LICENSE", "LICENSE-CODE"):
            continue
        assert not word.search(p.read_text(encoding="utf-8")), p
    for c in catalog.load(built_root)["courses"]:
        value, source = c["format"]["accreditation_diploma"]
        assert (value, source) == (True if c["status"] == "on-sale" else "planned", "school-rule"), c["slug"]
        for lang in ("en", "ru"):
            t = build_pages.L[lang]
            card = (built_root / build_pages.md(f"docs/courses/{c['slug']}", lang)).read_text(encoding="utf-8")
            wanted = t["diploma_yes"] if value is True else t["diploma_planned"]
            assert f"| {t['fk']['accreditation_diploma']} | {wanted} | {t['src_rule']} |" in card, c["slug"]


def test_readiness_is_stated_for_every_course_on_sale():
    m = catalog.load(REPO)
    assert not [w for w in m["warnings"] if "readiness" in w or "paths" in w]
    ready = {c["slug"] for c in m["courses"] if c["readiness"] and c["readiness"]["state"] == "ready"}
    assert ready == {"embedded-systems", "extrasensory", "lucid-dreams", "tarot"}
    for c in m["courses"]:
        assert bool(c["readiness"]) == (c["status"] == "on-sale"), c["slug"]


def test_every_course_links_its_contours_and_promises_no_role():
    m = catalog.load(REPO)
    for c in m["courses"]:
        mine = [x for x in m["paths"]["items"] if c["slug"] in x["courses"]]
        assert mine, c["slug"]
        for lang in ("en", "ru"):
            text = "\n".join(build_pages.after_course(m, c, lang))
            assert all(build_pages.path_link(m, x, lang) in text for x in mine), c["slug"]
            assert ("promises a role" if lang == "en" else "не обещают роли") in text, c["slug"]
    operator = next(x for x in m["paths"]["items"] if x["id"] == "contour-1")
    assert operator["courses"] == ["extrasensory", "artifacts"]
    assert "undecided" in operator["note_en"] and "не решено" in operator["note_ru"]
