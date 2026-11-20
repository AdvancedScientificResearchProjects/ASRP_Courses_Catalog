# asrp.courses-hub

<!-- asrp.memory:passport -->
> **Passport / Паспорт:** `asrp.courses-hub` · status `active` · classification `INTERNAL` · mounted in [asrp.memory](https://github.com/AdvancedScientificResearchProjects/asrp.memory) at `sources/courses-hub` · machine-readable: [`metadata.yaml`](./metadata.yaml)

Хаб курсов ASRP / школы 12thArcanum — агрегатор course-репозиториев организации как git submodules,
по образцу `asrp.research-hub` (один хаб-репо вместо 15 отдельных submodule-записей в `asrp.memory`).

Подключается к `asrp.memory` субмодулем под `sources/courses-hub/`.

## Структура

```
asrp.courses-hub/
└── courses/
    ├── ai-agents/                → ai-agents-course
    ├── artifacts/                → artifacts-course
    ├── body-building/            → body-building-course
    ├── breathing-practices/      → breathing-practices-course
    ├── communication-protocols/  → communication-protocols-telemetry-course
    ├── embedded-systems/         → embedded-systems-programming-course
    ├── extrasensory/             → ASRP_Arcanum12th_Extrasensory_Course   (⚠️ ~284 MB, update=none)
    ├── finsler-geometry/         → finsler-geometry-course
    ├── lucid-dreams/              → lucid-dreams-course
    ├── microelectronics/         → microelectronics-course
    ├── robotics/                  → robotics-course
    ├── rtos-embedded-os/          → rtos-embedded-os-course
    ├── security-ssh-debugging/    → security-ssh-debugging-course
    ├── tarot/                      → tarot-course
    └── uap-reverse-engineering/    → ASRP_UAP_Reverse_Engineering_Course
```

Все 15 репо — приватные, подключены gitlink-техникой с `update = none` (без клонирования байтов);
инициализация точечная: `git submodule update --init courses/<slug>`.

## Вне этого хаба (осознанно, см. `docs/06-inventory.md` в `asrp.memory`)
- `TARO` (справочник по картам таро) и `asrp-courses` (агрегатор-каталог, статус контент/тулинг не
  выяснен) — остаются отдельными записями в `asrp.memory` `.gitmodules`, не входят в этот хаб.

## Validation hooks

Course directories are validated with `course-kit` (CourseKit engine, install from git — see course-kit's `docs/author-guide.md`):

```bash
pip install "coursekit @ git+https://github.com/AdvancedScientificResearchProjects/course-kit.git"
pip install pre-commit && pre-commit install
```

- `scripts/validate-changed-courses.sh <paths...>` checks each `courses/<slug>` touched by the paths. It skips courses that are not checked out (`git submodule update --init courses/<slug>`) and v1 courses (no `schema_version: 2`), and fails on any `course-kit validate` error.
- `.pre-commit-config.yaml` runs it on commit for changed `courses/` paths.
- `docs/ci/validate.yml` is a parked GitHub Actions version of the same check; move it to `.github/workflows/` once the token has the `workflow` scope. CI is currently down org-wide, so the local hook is the gate.
