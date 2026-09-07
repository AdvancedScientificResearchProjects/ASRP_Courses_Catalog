"""CRS0xx: валидация настоящими JSON Schema, а не регекспами по строкам."""

from __future__ import annotations

import json

import pytest
import yaml

from courselint import schemas_loader
from courselint.engine import Options, run


def codes(res):
    return {rf.code for rf in res.findings}


def by_code(res, code):
    return [rf for rf in res.findings if rf.code == code]


def test_all_schemas_are_loadable_and_cross_refs_resolve():
    for kind in schemas_loader.SCHEMA_FILES:
        v = schemas_loader.validator(kind)
        v.check_schema(v.schema)
    # $ref course.schema.json#/$defs/i18nShort реально разрешается
    errs = schemas_loader.validate("lesson", {"title": "плоская строка"})
    assert any("title" in "/".join(map(str, e.absolute_path)) for e in errs)


def test_minimal_fixture_is_schema_clean(minimal):
    res = run(minimal, Options(select=["CRS001", "CRS002", "CRS003", "CRS006", "CRS010", "CRS011"]))
    assert not res.findings, [ (f.code, f.finding.path, f.finding.message) for f in res.findings ]
    assert res.exit_code() == 0


def test_yaml_is_parsed_not_regexed(minimal):
    """Ключ в блочном скаляре не считается полем — регексп по строкам ошибся бы."""
    p = minimal / "course.yaml"
    data = yaml.safe_load(p.read_text(encoding="utf-8"))
    data["description"]["ru"] = "Многострочное описание:\nkind: fake\nstatus: fake\n"
    p.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    res = run(minimal, Options(select=["CRS001"]))
    assert not res.findings


def test_enum_and_pattern_violations_are_caught(minimal):
    p = minimal / "course.yaml"
    data = yaml.safe_load(p.read_text(encoding="utf-8"))
    data["status"] = "in-progress"  # не из enum
    data["slug"] = "Minimal_Fixture"  # не по pattern
    data["languages"] = ["ru", "ru"]  # не uniqueItems
    p.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    res = run(minimal, Options(select=["CRS001"]))
    msgs = " ".join(rf.finding.message for rf in by_code(res, "CRS001"))
    assert "status" in msgs and "slug" in msgs and "languages" in msgs


def test_conditional_requirements_depend_on_status(minimal):
    """§B.3: порог обязательности полей зависит от status — механизм «не всё красное»."""
    lp = minimal / "modules/01-intro/lessons/01-first/lesson.yaml"
    data = yaml.safe_load(lp.read_text(encoding="utf-8"))
    res = run(minimal, Options(select=["CRS003"]))
    assert not res.findings, "draft не требует description/objectives"

    data["status"] = "review"
    lp.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    res = run(minimal, Options(select=["CRS003"]))
    msgs = " ".join(rf.finding.message for rf in by_code(res, "CRS003"))
    for field in ("description", "duration_minutes", "objectives"):
        assert field in msgs


def test_placeholder_id_and_v1_detection(minimal):
    p = minimal / "course.yaml"
    data = yaml.safe_load(p.read_text(encoding="utf-8"))
    data["id"] = "pending-platform-course-id"
    data["schema_version"] = 1
    p.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    res = run(minimal, Options(select=["CRS010", "CRS005"]))
    assert codes(res) == {"CRS010", "CRS005"}


def test_unparsable_yaml_is_blocking_exit_2(minimal):
    (minimal / "course.yaml").write_text("title: [unclosed\n", encoding="utf-8")
    res = run(minimal, Options(select=["CRS001"]))
    assert res.blocking and res.exit_code() == 2


def test_front_matter_in_entity_content_is_flagged(minimal):
    p = minimal / "modules/01-intro/lessons/01-first/content.md"
    p.write_text("---\ntitle: дубль\n---\n\n# Первый урок\n\nтекст\n", encoding="utf-8")
    res = run(minimal, Options(select=["CRS011"]))
    assert len(by_code(res, "CRS011")) == 1


@pytest.mark.parametrize("fmt", ["json", "sarif", "github"])
def test_machine_formats_are_wellformed(minimal, fmt):
    from courselint import report

    (minimal / "course.yaml").write_text(
        (minimal / "course.yaml").read_text(encoding="utf-8").replace("kind: practice", "kind: bogus"),
        encoding="utf-8",
    )
    res = run(minimal, Options(select=["CRS001"]))
    out = report.render(res, fmt)
    assert out
    if fmt == "sarif":
        doc = json.loads(out)
        assert doc["version"] == "2.1.0"
        assert doc["runs"][0]["results"][0]["ruleId"] == "CRS001"
        assert doc["runs"][0]["tool"]["driver"]["rules"][0]["id"] == "CRS001"
    elif fmt == "json":
        doc = json.loads(out)
        assert doc["summary"]["errors"] >= 1
        assert doc["findings"][0]["fingerprint"]
    else:
        assert out.startswith("::error ")


def test_baseline_suppresses_exit_code(minimal, tmp_path):
    from courselint import baseline

    (minimal / "course.yaml").write_text(
        (minimal / "course.yaml").read_text(encoding="utf-8").replace("kind: practice", "kind: bogus"),
        encoding="utf-8",
    )
    res = run(minimal, Options(select=["CRS001"]))
    assert res.exit_code() == 1
    bfile = tmp_path / "baseline.json"
    baseline.dump(res, bfile)
    res2 = run(minimal, Options(select=["CRS001"]), baseline=baseline.load(bfile))
    assert res2.exit_code() == 0
    assert all(rf.baselined for rf in res2.findings)
