"""Сравнение двух представлений одной сущности (основа CRS910).

Задача: у урока extrasensory есть легаси `content.md` (двуязычный) и
публикуемые `contents/ru.md` + `contents/en.md`. README курса объявляет
`content.md` неисточником, но правки по внешнему ревью легли именно в него и
в `contents/ru.md` не попали. Побайтовое сравнение тут бесполезно: файлы
заведомо разные (в `content.md` заголовки вида «EN / RU», в `contents/ru.md` —
только RU). Поэтому сравниваются **смысловые единицы** одного языка.
"""

from __future__ import annotations

import dataclasses
import re
import subprocess

from .blocks import normalize

_MD_LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
_MD_EMPH = re.compile(r"[*_`~]+")
_MD_HEAD = re.compile(r"^\s{0,3}#{1,6}\s+", re.MULTILINE)
_MD_QUOTE = re.compile(r"^\s{0,3}>\s?", re.MULTILINE)
_MD_BULLET = re.compile(r"^\s*([-*+]|\d+[.)])\s+", re.MULTILINE)
_FENCE = re.compile(r"^```.*?^```", re.MULTILINE | re.DOTALL)
_TABLE_ROW = re.compile(r"^\s*\|.*\|\s*$", re.MULTILINE)
_PUNCT = re.compile(r"[^\w\s]", re.UNICODE)
_WS = re.compile(r"\s+")
_CYR = re.compile(r"[а-яёА-ЯЁ]")
_LAT = re.compile(r"[a-zA-Z]")

MIN_UNIT_CHARS = 60


@dataclasses.dataclass
class Divergence:
    only_left: list[str]
    only_right: list[str]
    shared: int

    @property
    def total(self) -> int:
        return self.shared + len(self.only_left) + len(self.only_right)


def cyrillic_ratio(s: str) -> float:
    cyr = len(_CYR.findall(s))
    lat = len(_LAT.findall(s))
    return cyr / (cyr + lat) if (cyr + lat) else 0.0


def _plain(text: str) -> str:
    text = _FENCE.sub(" ", text)
    text = _TABLE_ROW.sub(" ", text)
    text = _MD_LINK.sub(r"\1", text)
    text = _MD_HEAD.sub("", text)
    text = _MD_QUOTE.sub("", text)
    text = _MD_BULLET.sub("", text)
    text = _MD_EMPH.sub("", text)
    return text


def pick_lang_half(chunk: str, lang: str) -> str:
    """Из двуязычной единицы «EN / RU» оставить половину нужного языка.

    Без этого моноязычный `contents/ru.md` никогда не совпал бы с
    двуязычным `content.md`: любая пара выглядела бы как расхождение.
    """
    cyr, lat = len(_CYR.findall(chunk)), len(_LAT.findall(chunk))
    if not cyr or not lat:
        return chunk
    parts = re.split(r"\s+/\s+", chunk)
    if len(parts) < 2:
        return chunk
    want_cyr = lang == "ru"
    keep = [p for p in parts if (cyrillic_ratio(p) > 0.5) == want_cyr]
    if not keep:
        return chunk
    return " / ".join(keep)


def content_units(text: str, lang: str = "ru") -> dict[str, str]:
    """Нормализованные смысловые единицы языка `lang`: {fingerprint: excerpt}.

    Служебные блоки снимаются, разметка выпрямляется, единицы отбираются по
    плотности алфавита — так двуязычный `content.md` и моноязычный
    `contents/ru.md` становятся сравнимыми.
    """
    body = normalize(text)
    body = _plain(body)
    units: dict[str, str] = {}
    for chunk in re.split(r"\n\s*\n|(?<=[.!?])\s+(?=[«\"A-ZА-ЯЁ])", body):
        chunk = pick_lang_half(chunk.strip(), lang)
        if len(chunk) < MIN_UNIT_CHARS:
            continue
        ratio = cyrillic_ratio(chunk)
        if lang == "ru" and ratio < 0.5:
            continue
        if lang == "en" and ratio > 0.5:
            continue
        norm = _WS.sub(" ", _PUNCT.sub(" ", chunk.lower())).strip()
        norm = _WS.sub(" ", norm)
        if len(norm) < MIN_UNIT_CHARS:
            continue
        units.setdefault(norm, chunk[:160].replace("\n", " "))
    return units


def compare(left_text: str, right_text: str, lang: str = "ru") -> Divergence:
    a = content_units(left_text, lang)
    b = content_units(right_text, lang)
    only_a = [a[k] for k in a if k not in b]
    only_b = [b[k] for k in b if k not in a]
    shared = sum(1 for k in a if k in b)
    return Divergence(only_left=only_a, only_right=only_b, shared=shared)


def git_last_commit(root, rel: str) -> str:
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "log", "-1", "--format=%cs", "--", rel],
            capture_output=True,
            text=True,
            timeout=15,
        )
        return out.stdout.strip() if out.returncode == 0 else ""
    except Exception:
        return ""
