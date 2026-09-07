"""Обнаружение структуры курса.

Переваривает три реальные конвенции сразу (§0.2–0.3 спеки):
  * embedded-systems  — двуязычность внутри `content.md`, легаси module.yaml;
  * extrasensory      — `content.md` (легаси) + `contents/{ru,en}.md` (публикуемое);
  * uap-reverse-engineering — modules/ + плоские lectures/ и labs/.
"""

from __future__ import annotations

import dataclasses
import os
import re
from pathlib import Path

import yaml

PREFIX_RE = re.compile(r"^(\d{2,3})-(.+)$")
FLAT_DOC_RE = re.compile(
    r"^(?:(LAB|A|EXAM|P|R)-)?(\d{2,3})-(.+)\.md$", re.IGNORECASE
)
LANGS = ("ru", "en", "ua", "es", "de", "fr", "kz")

#: каталоги, которые линтер не обходит (§D «Область по умолчанию»)
EXCLUDED_DIRS = {
    ".git",
    ".github",
    ".arcanum",
    ".asrp",
    "dist",
    "platform",
    "templates",
    "node_modules",
    "__pycache__",
    ".venv",
}

TRACK_KINDS = ("lectures", "labs", "assignments", "exams", "projects", "readings")

TRACK_DOC_TYPE = {
    "lectures": "lecture",
    "labs": "lab",
    "assignments": "assignment",
    "exams": "exam",
    "projects": "project",
    "readings": "reading",
}


@dataclasses.dataclass
class YamlDoc:
    """Загруженный sidecar-YAML. `error` != None => файл не парсится."""

    rel: str
    data: dict | None = None
    error: str | None = None
    exists: bool = True


@dataclasses.dataclass
class Entity:
    """Модуль / урок / домашка — сущность с sidecar-YAML и каталогом."""

    kind: str  # module | lesson | homework
    dir_rel: str  # путь каталога относительно корня курса
    yaml: YamlDoc
    parent: "Entity | None" = None
    children: list["Entity"] = dataclasses.field(default_factory=list)

    @property
    def dir_name(self) -> str:
        return os.path.basename(self.dir_rel)

    @property
    def prefix(self) -> int | None:
        m = PREFIX_RE.match(self.dir_name)
        return int(m.group(1)) if m else None

    @property
    def dir_slug(self) -> str | None:
        m = PREFIX_RE.match(self.dir_name)
        return m.group(2) if m else None

    @property
    def data(self) -> dict:
        return self.yaml.data if isinstance(self.yaml.data, dict) else {}

    @property
    def status(self) -> str:
        return str(self.data.get("status") or "draft")

    @property
    def index(self) -> int | None:
        v = self.data.get("index")
        return v if isinstance(v, int) else None

    @property
    def title_text(self) -> str:
        t = self.data.get("title")
        if isinstance(t, str):
            return t
        if isinstance(t, dict):
            return " / ".join(str(v) for v in t.values())
        return ""


@dataclasses.dataclass
class FlatDoc:
    """Плоский документ tracks/** (или его легаси-расположение lectures/, labs/…)."""

    kind: str  # lecture | lab | assignment | exam | project | reading
    rel: str
    front_matter: dict | None = None
    fm_error: str | None = None
    legacy_location: bool = False


@dataclasses.dataclass
class Course:
    root: Path
    slug: str
    course_yaml: YamlDoc
    arcanum_yaml: YamlDoc
    modules: list[Entity] = dataclasses.field(default_factory=list)
    flat_docs: list[FlatDoc] = dataclasses.field(default_factory=list)
    submodules: list[str] = dataclasses.field(default_factory=list)
    md_files: list[str] = dataclasses.field(default_factory=list)

    # ---- удобные обходы -------------------------------------------------
    def lessons(self) -> list[Entity]:
        return [l for m in self.modules for l in m.children if l.kind == "lesson"]

    def homeworks(self) -> list[Entity]:
        return [
            h
            for m in self.modules
            for l in m.children
            for h in l.children
            if h.kind == "homework"
        ]

    def entities(self) -> list[Entity]:
        out: list[Entity] = []
        for m in self.modules:
            out.append(m)
            for l in m.children:
                out.append(l)
                out.extend(l.children)
        return out

    def abs(self, rel: str) -> Path:
        return self.root / rel

    def read_text(self, rel: str) -> str:
        p = self.abs(rel)
        try:
            return p.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return ""

    def content_files(self, ent: Entity) -> list[str]:
        """Все представления контента сущности: content.md и contents/<lang>.md."""
        out = []
        d = self.abs(ent.dir_rel)
        if (d / "content.md").is_file():
            out.append(f"{ent.dir_rel}/content.md")
        cdir = d / "contents"
        if cdir.is_dir():
            for lang in LANGS:
                if (cdir / f"{lang}.md").is_file():
                    out.append(f"{ent.dir_rel}/contents/{lang}.md")
        return out

    def is_in_submodule(self, rel: str) -> str | None:
        for sm in self.submodules:
            if rel == sm or rel.startswith(sm.rstrip("/") + "/"):
                return sm
        return None

    def submodule_initialized(self, sm: str) -> bool:
        p = self.abs(sm)
        if not p.is_dir():
            return False
        return any(p.iterdir())


# ---------------------------------------------------------------------------


ROOT_DOCS = ("README.md", "SYLLABUS.md", "CALENDAR.md", "COURSE_CALENDAR.md", "SUMMARY.md")

#: каталоги вне области по умолчанию §D, но внутри которых проверяются
#: ссылки / бинарники / front-matter
LINKS_ONLY_PREFIXES = ("knowledge/", "docs/")


def in_default_scope(rel: str) -> bool:
    """§D «Область по умолчанию» — где работают контентные правила."""
    if rel in ROOT_DOCS:
        return True
    return rel.startswith(("modules/", "tracks/", "threads/") + tuple(f"{k}/" for k in TRACK_KINDS))


def in_links_scope(rel: str) -> bool:
    return in_default_scope(rel) or rel.startswith(LINKS_ONLY_PREFIXES)


def load_yaml(root: Path, rel: str) -> YamlDoc:
    p = root / rel
    if not p.is_file():
        return YamlDoc(rel=rel, exists=False)
    try:
        raw = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return YamlDoc(rel=rel, error=f"cannot read: {exc}")
    try:
        data = yaml.safe_load(raw)
    except yaml.YAMLError as exc:
        return YamlDoc(rel=rel, error=str(exc).replace("\n", " "))
    if data is None:
        data = {}
    if not isinstance(data, dict):
        return YamlDoc(rel=rel, error=f"top level is {type(data).__name__}, expected mapping")
    return YamlDoc(rel=rel, data=data)


_FM_RE = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.DOTALL)


def split_front_matter(text: str) -> tuple[str | None, str]:
    """Возвращает (сырой YAML front-matter | None, тело)."""
    m = _FM_RE.match(text)
    if not m:
        return None, text
    return m.group(1), text[m.end() :]


def parse_front_matter(text: str) -> tuple[dict | None, str | None]:
    raw, _body = split_front_matter(text)
    if raw is None:
        return None, None
    try:
        data = yaml.safe_load(raw)
    except yaml.YAMLError as exc:
        return None, str(exc).replace("\n", " ")
    if data is None:
        return {}, None
    if not isinstance(data, dict):
        return None, f"front-matter is {type(data).__name__}, expected mapping"
    return data, None


def _read_gitmodules(root: Path) -> list[str]:
    p = root / ".gitmodules"
    if not p.is_file():
        return []
    paths = []
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if line.startswith("path"):
            _, _, val = line.partition("=")
            val = val.strip()
            if val:
                paths.append(val)
    return paths


def _walk_md(root: Path, submodules: list[str]) -> list[str]:
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = os.path.relpath(dirpath, root)
        rel_dir = "" if rel_dir == "." else rel_dir
        dirnames[:] = [
            d
            for d in dirnames
            if d not in EXCLUDED_DIRS
            and not (os.path.join(rel_dir, d).replace(os.sep, "/") in submodules)
        ]
        for fn in filenames:
            if fn.endswith(".md"):
                rel = os.path.join(rel_dir, fn).replace(os.sep, "/") if rel_dir else fn
                out.append(rel)
    return sorted(out)


def discover(course_dir: str | os.PathLike) -> Course:
    root = Path(course_dir).resolve()
    submodules = _read_gitmodules(root)
    course_yaml = load_yaml(root, "course.yaml")
    arcanum_yaml = load_yaml(root, "arcanum.yaml")

    slug = ""
    if isinstance(course_yaml.data, dict):
        slug = str(course_yaml.data.get("slug") or "")
    slug = slug or root.name

    content_root = "modules"
    for doc in (arcanum_yaml, course_yaml):
        if isinstance(doc.data, dict) and isinstance(doc.data.get("content_root"), str):
            content_root = doc.data["content_root"]
            break

    course = Course(
        root=root,
        slug=slug,
        course_yaml=course_yaml,
        arcanum_yaml=arcanum_yaml,
        submodules=submodules,
    )

    mroot = root / content_root
    if mroot.is_dir():
        for mdir in sorted(p for p in mroot.iterdir() if p.is_dir()):
            if mdir.name in EXCLUDED_DIRS:
                continue
            mrel = f"{content_root}/{mdir.name}"
            module = Entity(
                kind="module", dir_rel=mrel, yaml=load_yaml(root, f"{mrel}/module.yaml")
            )
            ldir = mdir / "lessons"
            if ldir.is_dir():
                for lsn in sorted(p for p in ldir.iterdir() if p.is_dir()):
                    lrel = f"{mrel}/lessons/{lsn.name}"
                    lesson = Entity(
                        kind="lesson",
                        dir_rel=lrel,
                        yaml=load_yaml(root, f"{lrel}/lesson.yaml"),
                        parent=module,
                    )
                    hdir = lsn / "homework"
                    if hdir.is_dir():
                        hrel = f"{lrel}/homework"
                        lesson.children.append(
                            Entity(
                                kind="homework",
                                dir_rel=hrel,
                                yaml=load_yaml(root, f"{hrel}/homework.yaml"),
                                parent=lesson,
                            )
                        )
                    module.children.append(lesson)
            course.modules.append(module)

    # плоские документы: канонический tracks/<kind>/ и легаси-корневые каталоги
    for kind_dir in TRACK_KINDS:
        for base, legacy in ((f"tracks/{kind_dir}", False), (kind_dir, True)):
            d = root / base
            if not d.is_dir():
                continue
            for f in sorted(d.glob("*.md")):
                if f.name in ("README.md",):
                    continue
                rel = f"{base}/{f.name}"
                fm, err = parse_front_matter(course.read_text(rel))
                course.flat_docs.append(
                    FlatDoc(
                        kind=TRACK_DOC_TYPE[kind_dir],
                        rel=rel,
                        front_matter=fm,
                        fm_error=err,
                        legacy_location=legacy,
                    )
                )

    course.md_files = _walk_md(root, submodules)
    return course
