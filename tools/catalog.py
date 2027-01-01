#!/usr/bin/env python3
"""Load and normalise the catalog data: metadata.yaml + data/courses/<slug>.yaml (+ knowledge/ when present).

One reader for every generator (build_pages.py, build_visuals.py, check_links.py), so a field is interpreted once.
The reader is defensive: a missing optional field becomes empty, a field written in another accepted shape
(scalar or {value, source}; string or {en, ru}) is normalised, and every deviation from the data contract is
collected in model["warnings"] instead of failing silently. A missing required field (slug, title) stops the build.

Never reads private/ (the closed module).
"""
from __future__ import annotations

import re
from datetime import date
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ORG_GH = "https://github.com/AdvancedScientificResearchProjects"
ROR = "https://ror.org/03v7hjb52"
FORMAT_KEYS = ("lessons", "modules", "weeks", "languages", "level", "accreditation_diploma")
READINESS = ("ready", "being-written")   # how far the programme of a course on sale is written
STATUSES = ("on-sale", "in-development")
CURRENCIES = ("USD",)          # currencies a course price may be given in (the school website's price)
FRAMES = ("esoteric", "health", "research", "technical")
# Warnings of a body / health course, kept apart (external review P1d): what the course itself contains (school
# programme, course materials), the catalog's own medical disclaimer, and general precautions that come from the
# catalog, not from the school. Nothing here may suggest that the school made a clinical risk assessment.
CAVEAT_KINDS = ("programme", "note", "disclaimer", "precautions")
# Course format type, derived from the format counts (external review P2b): a one-lesson course is not shown as
# equal to a large programme. Order of the checks matters; see format_kind().
FORMAT_KINDS = ("intro-lesson", "short-course", "programme", "unknown", "in-development")
SHORT_COURSE_MAX_LESSONS = 10


def _g(d, *keys, default=None):
    """First present, non-empty value among keys (dotted paths allowed)."""
    for k in keys:
        cur = d
        for part in k.split("."):
            cur = cur.get(part) if isinstance(cur, dict) else None
        if cur not in (None, "", [], {}):
            return cur
    return default


def _bi(x, lang: str) -> str:
    """A bilingual item: {en, ru} / {name_en, name_ru} / {title_en, ...} or a plain string."""
    if isinstance(x, dict):
        return str(_g(x, lang, f"name_{lang}", f"title_{lang}", f"text_{lang}", "en", "name", "title", default="")).strip()
    return str(x or "").strip()


def flat(s) -> str:
    return " ".join(str(s or "").split())


def _list(x) -> list:
    if x is None:
        return []
    return x if isinstance(x, list) else [x]



def brand(entry: dict, school: str) -> dict:
    """The school's name as the school writes it (its own repository ASRP_Arcanum12th_Documents: "Arcanum12th" 41
    times, never "Arcanum 12th"). The ecosystem roles are copied from the research hub, which also writes
    "Arcanum 12th"; the pages print the school's spelling (audit 2026-12-20 F11)."""
    spaced = re.compile(r"\b" + r"\s*".join(re.escape(p) for p in re.findall(r"[A-Za-z]+|\d+\w*", school)) + r"\b")
    return {k: (spaced.sub(school, v) if isinstance(v, str) and k.startswith("role") else v) for k, v in entry.items()}

def load(root: Path = ROOT) -> dict:
    root = Path(root)
    W: list[str] = []
    meta = yaml.safe_load((root / "metadata.yaml").read_text(encoding="utf-8")) or {}
    cat = meta.get("catalog") or {}
    org = meta.get("organization") or {}
    school = meta.get("school") or {}
    if not isinstance(org, dict):
        org = {"name": str(org)}
    if not isinstance(school, dict):
        school = {"name": str(school)}
    repo = _g(cat, "repo", "name", "repository", default=_g(meta, "id", default="ASRP_Courses_Catalog"))
    if not re.match(r"^[A-Za-z0-9_.-]+$", str(repo)) or " " in str(repo):
        repo = "ASRP_Courses_Catalog"
    m = {
        "root": root,
        "meta": meta,
        "repo": repo,
        "title_en": _g(cat, "title_en", "name_en", default=_g(meta, "title_en", "title", default="ASRP Courses Catalog")),
        "title_ru": _g(cat, "title_ru", "name_ru", default=_g(meta, "title_ru", default="Каталог курсов ASRP")),
        "version": str(_g(cat, "version", default=_g(meta, "version", default="1.0"))),
        "date": str(_g(cat, "date", "date_released", "released", default=_g(meta, "date", "date_released", "last_updated", default=""))),
        "status": str(_g(cat, "status", default=_g(meta, "status", default="active"))),
        "visibility": str(_g(cat, "visibility", default=_g(meta, "visibility", default="public"))),
        "org": {
            "id": _g(org, "id", "@id", "ror", default=ROR),
            "name": _g(org, "name", "legal_name", default="Advanced Scientific Research Projects LLC"),
            "legal": _g(org, "legalName", "legal_name", "name", default="Advanced Scientific Research Projects LLC"),
            "alt": _g(org, "alternate_name", "alternateName", "alt", "short", default="ASRP"),
            "url": _g(org, "url", "website", default="https://asrp.tech"),
            "email": _g(org, "email", default="info@asrp.tech"),
        },
        "school": {"name": _g(school, "name", default="Arcanum12th"),
                   "url": _g(school, "url", "website", default="https://arcanum12th.education")},
        "ecosystem": [brand(e, _g(school, "name", default="Arcanum12th")) for e in _list(meta.get("ecosystem"))
                      if isinstance(e, dict) and e.get("public") and e.get("repo")],
        "warnings": W,
    }
    if str(m["org"]["id"]) != ROR:
        W.append(f"metadata.yaml organization id {m['org']['id']!r} is not {ROR}; JSON-LD uses {ROR}")
        m["org"]["id"] = ROR
    # frames: {esoteric: {en, ru}} or {esoteric: {text_en, text_ru}} or a list of {id, en, ru}
    fr = meta.get("frames") or {}
    if isinstance(fr, list):
        fr = {f.get("id"): f for f in fr if isinstance(f, dict)}
    m["frames"] = {k: {"en": _bi(v, "en"), "ru": _bi(v, "ru")} for k, v in fr.items() if v}
    for k in FRAMES:
        if k not in m["frames"]:
            W.append(f"metadata.yaml frames has no {k!r}; a built-in cautious text is used")
    m["frames"] = {**DEFAULT_FRAMES, **m["frames"]}

    # groups
    groups = []
    for gi, g in enumerate(_list(meta.get("groups") or meta.get("course_groups"))):
        if isinstance(g, str):
            g = {"id": g}
        gid = str(g.get("id") or g.get("slug") or f"group-{gi + 1}")
        groups.append({"id": gid, "en": _bi(g, "en") or gid, "ru": _bi(g, "ru") or gid,
                       "listed": [str(c) for c in _list(g.get("courses"))], "courses": []})
    by_gid = {g["id"]: g for g in groups}

    # course list: courses: [slug] or [{slug, file}]; order: [slug]
    slugs = []
    for c in _list(meta.get("courses")):
        s = c if isinstance(c, str) else (c.get("slug") or Path(str(c.get("file") or c.get("path") or "")).stem)
        if s:
            slugs.append(str(s))
    files = sorted((root / "data" / "courses").glob("*.yaml"))
    on_disk = [p.stem for p in files]
    if not slugs:
        slugs = on_disk
        if slugs:
            W.append("metadata.yaml has no courses list; data/courses/*.yaml used in file order")
    for s in on_disk:
        if s not in slugs:
            W.append(f"data/courses/{s}.yaml is not listed in metadata.yaml courses; skipped")
    order = [str(s) for s in _list(meta.get("order") or meta.get("course_order"))]
    if order:
        slugs = [s for s in order if s in slugs] + [s for s in slugs if s not in order]

    courses = []
    for s in slugs:
        p = root / "data" / "courses" / f"{s}.yaml"
        if not p.is_file():
            W.append(f"course {s!r} listed in metadata.yaml but data/courses/{s}.yaml is missing; skipped")
            continue
        raw = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        courses.append(course(raw, s, W))
    by_slug = {c["slug"]: c for c in courses}

    for c in courses:
        gid = c["group"]
        if gid not in by_gid:
            listed = [g for g in groups if c["slug"] in g["listed"]]
            if listed:
                gid = c["group"] = listed[0]["id"]
            else:
                W.append(f"{c['slug']}: group {gid!r} is not in metadata.yaml groups; an 'other' group is used")
                if "other" not in by_gid:
                    by_gid["other"] = {"id": "other", "en": "Other", "ru": "Другое", "listed": [], "courses": []}
                    groups.append(by_gid["other"])
                gid = c["group"] = "other"
        by_gid[gid]["courses"].append(c)
        c["group_obj"] = by_gid[gid]
    m["groups"] = [g for g in groups if g["courses"]]
    # reading order: group by group, keeping the course order inside a group
    m["courses"] = [c for g in m["groups"] for c in g["courses"]]
    m["by_slug"] = by_slug
    m["paths"] = _paths(meta, m["courses"], W)

    # related courses: drop links to unknown courses; make links symmetric for figures
    for c in courses:
        keep = []
        for r in c["related"]:
            if r["slug"] not in by_slug:
                W.append(f"{c['slug']}: related course {r['slug']!r} is not in the catalog; dropped")
                continue
            if r["slug"] == c["slug"]:
                continue
            keep.append(r)
        c["related"] = keep
    pairs = {}
    for c in courses:
        for r in c["related"]:
            key = tuple(sorted((c["slug"], r["slug"])))
            pairs.setdefault(key, set()).update(r["via"])
    m["pairs"] = {k: sorted(v) for k, v in sorted(pairs.items())}

    # concepts shared by >= 2 courses (by concept id)
    cmap: dict[str, dict] = {}
    for c in m["courses"]:
        for k in c["concepts"]:
            e = cmap.setdefault(k["id"], {"id": k["id"], "en": k["en"], "ru": k["ru"], "courses": []})
            if c["slug"] not in e["courses"]:
                e["courses"].append(c["slug"])
    m["shared"] = sorted((e for e in cmap.values() if len(e["courses"]) > 1),
                         key=lambda e: (-len(e["courses"]), e["en"].lower()))
    m["concept_index"] = cmap
    m["knowledge"] = load_knowledge(root, m, W)
    return m


DEFAULT_FRAMES = {
    "esoteric": {"en": "A practice, tradition and the author's approach; not a scientifically confirmed method.",
                 "ru": "Практика, традиция и авторский подход; не научно подтверждённый метод."},
    "health": {"en": "Not medical advice. Check contraindications with a physician before any practice.",
               "ru": "Не медицинская рекомендация. Перед любой практикой проверьте противопоказания у врача."},
    "research": {"en": "An engineering and research course; the claims it studies are hypotheses, not established facts.",
                 "ru": "Инженерный и исследовательский курс; утверждения, которые он разбирает, — гипотезы, а не установленные факты."},
    "technical": {"en": "An educational course; the card describes the program and does not certify skills.",
                  "ru": "Учебный курс; карточка описывает программу и не удостоверяет навыки."},
}


# The card states a course's status once, on its Status line (and in the "at a glance" strip). A caveat that opens
# with the same words would say it a third time (visual review r5): the leading status sentence is dropped here,
# so every consumer (card, llms.txt, JSON-LD) gets the caveat without it.
_STATUS_LEAD = re.compile(r"^\s*(In development, not on sale|В разработке, не продаётся)\.\s*")


def _caveat(raw, lang: str, status: str) -> str:
    s = flat(raw.get("caveat_" + lang))
    return _STATUS_LEAD.sub("", s) if status != "on-sale" else s


def _caveat_parts(raw, slug: str, W: list) -> list:
    out = []
    for x in _list(raw.get("caveat_parts")):
        if not isinstance(x, dict) or str(x.get("kind")) not in CAVEAT_KINDS:
            W.append(f"{slug}: caveat part {x!r} has no kind among {CAVEAT_KINDS}; dropped")
            continue
        out.append({"kind": str(x["kind"]), "en": flat(x.get("en")), "ru": flat(x.get("ru")) or flat(x.get("en"))})
    return sorted(out, key=lambda x: CAVEAT_KINDS.index(x["kind"]))


def format_kind(c: dict) -> str:
    """intro-lesson | short-course | programme | unknown | in-development, from status and format counts.

    An optional per-course `format_type` (one of FORMAT_KINDS) overrides the derivation."""
    if c.get("format_type") in FORMAT_KINDS:
        return c["format_type"]
    if c["status"] != "on-sale":
        return "in-development"
    lessons = (c["format"].get("lessons") or (None,))[0] or 0
    modules = (c["format"].get("modules") or (None,))[0] or 0
    if lessons == 1 or (modules == 1 and lessons <= 1):
        return "intro-lesson"
    if 1 < lessons <= SHORT_COURSE_MAX_LESSONS and modules <= 2:
        return "short-course"
    if modules >= 2 or lessons > SHORT_COURSE_MAX_LESSONS:
        return "programme"
    return "unknown"


def _valid_date(value: str) -> bool:
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def _price(raw: dict, slug: str, status: str, urls: tuple, W: list) -> dict | None:
    """The public price on the school website: {amount, currency, as_of, source}, or None (owner decision 2026-12-29).

    A price without its date or its source page is not shown: it is dropped with a warning, never guessed."""
    x = raw.get("price")
    if x is None:
        return None
    if status != "on-sale":
        W.append(f"{slug}: price given for a course that is not on sale; dropped")
        return None
    x = x if isinstance(x, dict) else {"amount": x}
    amount, as_of = x.get("amount"), str(x.get("price_as_of") or "")
    ok = (type(amount) is int and amount > 0 and x.get("currency") in CURRENCIES
          and _valid_date(as_of) and x.get("source") and x["source"] in urls)
    if not ok:
        W.append(f"{slug}: price {x!r} needs a whole amount, a currency among {CURRENCIES}, price_as_of (ISO date) and "
                 "source (the course's page on the school website); dropped")
        return None
    return {"amount": amount, "currency": x["currency"], "as_of": as_of, "source": x["source"]}


def _readiness(raw: dict, slug: str, status: str, W: list) -> dict | None:
    """{state, lessons, as_of} of a course on sale, or None; an incomplete record is dropped with a warning."""
    x = raw.get("readiness")
    if x is None:
        return None
    x = x if isinstance(x, dict) else {"state": x}
    state, lessons, as_of = x.get("state"), x.get("lessons_ready"), str(x.get("as_of") or "")
    ok = (status == "on-sale" and state in READINESS and _valid_date(as_of)
          and (type(lessons) is int and lessons > 0 if state == "ready" else lessons is None))
    if not ok:
        W.append(f"{slug}: readiness {x!r} needs a course on sale, a state among {READINESS}, as_of (ISO date) and "
                 "lessons_ready for a ready programme only; dropped")
        return None
    return {"state": state, "lessons": lessons, "as_of": as_of}


def _paths(meta: dict, courses: list, W: list) -> dict:
    """The contours and roads of the marketing hub (metadata.yaml paths), each with the slugs of its courses."""
    raw = meta.get("paths") or {}
    items = []
    for x in _list(raw.get("items")):
        on_sale = x.get("courses") == "on-sale"
        slugs = [c["slug"] for c in courses if (c["status"] == "on-sale" if on_sale else c["slug"] in _list(x.get("courses")))]
        for s in ([] if on_sale else _list(x.get("courses"))):
            if s not in slugs:
                W.append(f"metadata.yaml paths {x.get('id')!r}: course {s!r} is not in the catalog; dropped")
        items.append({"id": str(x.get("id")), "en": flat(x["en"]), "ru": flat(x["ru"]), "courses": slugs, "every": on_sale,
                      "note_en": flat(x.get("note_en")), "note_ru": flat(x.get("note_ru"))})
    return {**{k: raw.get(k) for k in ("page_en", "page_ru", "school_en", "school_ru")}, "items": items}


def _strip_title(name: str) -> str:
    """Owner decision 3: author names as on the site, without the honorific 'Lord'."""
    return re.sub(r"^(Lord|Лорд)\s+", "", str(name).strip())


def course(raw: dict, slug: str, W: list) -> dict:
    s = str(raw.get("slug") or slug)
    if s != slug:
        W.append(f"data/courses/{slug}.yaml has slug {s!r}; the file name is used")
        s = slug
    t_en, t_ru = _g(raw, "title_en", "title.en"), _g(raw, "title_ru", "title.ru")
    if not t_en or not t_ru:
        sys.exit(f"catalog: data/courses/{slug}.yaml needs title_en and title_ru")
    site = raw.get("site") or {}
    if not isinstance(site, dict):
        site = {"url_en": str(site)}
    url_en, url_ru = _g(site, "url_en", "en", "url"), _g(site, "url_ru", "ru", "url")
    status = str(raw.get("status") or ("on-sale" if url_en else "in-development"))
    if status not in STATUSES:
        W.append(f"{slug}: status {status!r} is not one of {STATUSES}; shown as in-development")
        status = "in-development"
    if status == "in-development":
        url_en = url_ru = None       # owner decision 1: no buy link for a course not on sale
    elif not url_en:
        W.append(f"{slug}: on-sale but no site url; no buy link shown")
    frames = [str(f) for f in _list(raw.get("frame") or raw.get("frames"))]
    for f in frames:
        if f not in FRAMES:
            W.append(f"{slug}: frame {f!r} is not one of {FRAMES}")
    if not frames:
        W.append(f"{slug}: no frame; 'technical' used")
        frames = ["technical"]

    fmt = {}
    rawf = raw.get("format") or {}
    for k in FORMAT_KEYS:
        v = rawf.get(k)
        if isinstance(v, dict) and ("value" in v or "source" in v):
            val, src = v.get("value"), v.get("source")
        else:
            val, src = v, rawf.get(f"{k}_source")
        if val in (None, "", []):
            val, src = None, None          # kept: the card shows the field as "not stated" (missing stays visible)
        fmt[k] = (val, src)

    prog = raw.get("program") or {}
    if isinstance(prog, list):
        prog = {"items": prog}
    items = [{"en": _bi(i, "en"), "ru": _bi(i, "ru") or _bi(i, "en"),
              "translated": bool(isinstance(i, dict) and i.get("translated"))}
             for i in _list(prog.get("items") or prog.get("modules"))]
    psrc = str(prog.get("source") or ("site" if items else ""))

    concepts = []
    for k in _list(raw.get("concepts")):
        if isinstance(k, str):
            k = {"id": re.sub(r"[^a-z0-9]+", "-", k.lower()).strip("-"), "en": k, "ru": k}
        cid = str(k.get("id") or re.sub(r"[^a-z0-9]+", "-", _bi(k, "en").lower()).strip("-"))
        concepts.append({"id": cid, "en": _bi(k, "en") or cid, "ru": _bi(k, "ru") or _bi(k, "en") or cid})

    related = []
    for r in _list(raw.get("related_courses")):
        if isinstance(r, str):
            r = {"slug": r}
        related.append({"slug": str(r.get("slug")), "via": [str(v) for v in _list(r.get("via"))]})

    hub = []
    for h in _list(raw.get("hub_studies")):
        if not isinstance(h, dict):
            continue
        public = bool(h.get("public"))
        rel = str(h.get("relation") or "related")
        if rel not in ("explains", "related"):
            W.append(f"{slug}: hub study relation {rel!r} shown as 'related' (never supports/confirms)")
            rel = "related"
        hub.append({"slug": h.get("slug"), "title": _bi(h.get("title") or h.get("slug"), "en"),
                    "title_ru": _bi(h.get("title_ru") or h.get("title") or h.get("slug"), "ru"),
                    "relation": rel, "public": public, "url": h.get("url") if public else None,
                    # a private study may still have a public stub page on the Research Hub (name, family, status;
                    # no content): linked when the data says so, built from the slug, never a repository URL
                    "page": (not public and bool(h.get("hub_page")) and re.match(r"^[a-z0-9-]+$", str(h.get("slug") or ""))
                             and str(h.get("slug"))) or None})

    pubs = []
    for x in _list(raw.get("hub_publications")):
        if not (isinstance(x, dict) and x.get("public") and x.get("url_en")):
            continue                       # only public hub publication pages are linked
        rel = str(x.get("relation") or "related")
        if rel not in ("explains", "related"):
            W.append(f"{slug}: hub publication relation {rel!r} shown as 'related'")
            rel = "related"
        pubs.append({"id": str(x.get("id") or ""), "en": _bi(x, "en"), "ru": _bi(x, "ru") or _bi(x, "en"),
                     "date": str(x.get("date") or ""), "relation": rel,
                     "url_en": x["url_en"], "url_ru": x.get("url_ru") or x["url_en"]})

    def links(key):
        out = []
        for x in _list(raw.get(key)):
            if isinstance(x, dict) and x.get("url"):
                out.append({"title": _bi(x.get("title") or x["url"], "en"),
                            "title_ru": _bi(x.get("title_ru") or x.get("title") or x["url"], "ru"), "url": x["url"]})
        return out

    sources = []
    for x in _list(raw.get("sources")):
        if isinstance(x, str):
            x = {"citation": x}
        url = x.get("url")
        if url and str(url).lower().split("?")[0].endswith(".pdf"):
            W.append(f"{slug}: source url to a PDF dropped ({url})")
            url = None
        sources.append({"citation": flat(x.get("citation") or x.get("title")), "year": x.get("year"),
                        "url": url, "kind": x.get("kind") or "web"})

    authors = [_strip_title(a if isinstance(a, str) else (a or {}).get("name", "")) for a in _list(raw.get("authors"))]
    return {
        "slug": s, "status": status, "group": str(raw.get("group") or "other"), "frames": frames,
        "url_en": url_en, "url_ru": url_ru, "price": _price(raw, s, status, (url_en, url_ru), W),
        "readiness": _readiness(raw, s, status, W),
        "title_en": flat(t_en), "title_ru": flat(t_ru),
        "short_en": flat(_g(raw, "short_en", default="")), "short_ru": flat(_g(raw, "short_ru", default="")),
        "caveat_en": _caveat(raw, "en", status), "caveat_ru": _caveat(raw, "ru", status),
        "caveat_parts": _caveat_parts(raw, s, W),
        "format_type": str(raw.get("format_type") or "") or None,
        "summary_en": flat(raw.get("summary_en")), "summary_ru": flat(raw.get("summary_ru")),
        "audience_en": flat(raw.get("audience_en")), "audience_ru": flat(raw.get("audience_ru")),
        "authors": [a for a in authors if a],
        "format": fmt, "program": {"source": psrc, "items": items},
        "outcomes": [{"en": _bi(o, "en"), "ru": _bi(o, "ru") or _bi(o, "en")} for o in _list(raw.get("outcomes"))],
        "concepts": concepts, "sources": sources,
        "memory": [{"id": str(x.get("id")), "en": _bi(x, "en") or str(x.get("id")), "ru": _bi(x, "ru") or _bi(x, "en")}
                   for x in _list(raw.get("memory")) if isinstance(x, dict)],
        "hub": hub, "hub_publications": pubs,
        "program_note_en": flat(raw.get("program_note_en")), "program_note_ru": flat(raw.get("program_note_ru")),
        "translated_fields": [str(x) for x in _list(raw.get("translated_fields"))],
        "school_texts": links("school_texts"), "press_texts": links("press_texts"),
        "related": related, "provenance": raw.get("provenance") or {},
    }


def short(c: dict, lang: str) -> str:
    """Display name for figures and tables: short_<lang> when given, else the site title up to its first ':' or dash
    (the full site title is always the heading of the card and is in the figure's text description)."""
    if c.get(f"short_{lang}"):
        return c[f"short_{lang}"]
    t = c[f"title_{lang}"]
    cut = re.split(r":\s| [—–-] ", t, maxsplit=1)[0].strip()
    return cut if 3 <= len(cut) < len(t) else t


# ------------------------------------------------------------------ knowledge corner (standard 1.2), optional
def _yaml(p: Path):
    try:
        return yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        return {}


def load_knowledge(root: Path, m: dict, W: list) -> dict:
    """{slug: [finding]} for findings that may be said outside (external ok|caveat). Never reads private/."""
    kdir = root / "knowledge"
    out = {c["slug"]: [] for c in m["courses"]}
    if not kdir.is_dir():
        return out
    findings = []
    for p in [kdir / "findings.yaml", *sorted((kdir / "findings").glob("*.yaml"))]:
        if p.is_file():
            findings += [f for f in _list(_yaml(p).get("findings")) if isinstance(f, dict)]
    docs = []
    for p in [kdir / "documents.yaml", *sorted((kdir / "documents").glob("*.yaml"))]:
        if p.is_file():
            d = _yaml(p)
            docs += _list(d.get("documents")) + _list(d.get("document"))
    slugs = sorted(out, key=len, reverse=True)
    by_doc: dict[str, str] = {}
    for d in docs:
        if not isinstance(d, dict):
            continue
        hit = next((s for s in slugs if re.search(rf"(^|[/_.-]){re.escape(s)}([/_.-]|$)", str(d.get("path", "")) + " " + str(d.get("id", "")))), None)
        if hit:
            for r in _list(d.get("rests_on")):
                fid = str((r or {}).get("finding", "")).split(":")[-1]
                by_doc.setdefault(fid, hit)
    for f in findings:
        fid = str(f.get("id", ""))
        slug = f.get("course") or by_doc.get(fid) or next(
            (s for s in slugs if fid == f"f-{s}" or fid.startswith(f"f-{s}-")), None)
        if slug not in out:
            continue
        if str(f.get("external", "no")) not in ("ok", "caveat"):
            continue                       # not to be said outside: not on a public card
        lvl = str(f.get("evidence_level", "E0"))
        if lvl not in ("E0", "E1", "E2", "E3", "E4"):
            W.append(f"knowledge finding {fid}: evidence_level {lvl!r} unknown; shown as E0")
            lvl = "E0"
        out[slug].append({"id": fid, "en": flat(f.get("claim_en")), "ru": flat(f.get("claim_ru")) or flat(f.get("claim_en")),
                          "level": lvl, "status": str(f.get("record_status", "stated")),
                          "type": str(f.get("type", "")), "external": str(f.get("external"))})
    for s in out:
        out[s].sort(key=lambda f: (f["level"], f["id"]))
    return out
