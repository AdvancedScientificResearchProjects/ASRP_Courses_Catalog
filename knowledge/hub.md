# Hub map — courses hub corner / Карта хаба — уголок хаба курсов

This page covers what the extracted hub documents say as a body, what that rests on, and how it meets ASRP research. The registry is `knowledge/claims.yaml`: 18 hub claims, writer `agent:opus:run-courses-hub-0701`. The same author self-checked every claim against its members (`run-courses-hub-0702`, 2026-12-13), so this check is **not independent**. 17 claims hold. 1 claim does not hold as worded and is marked **[open]**; the narrower wording that holds is in its `verification.notes`. Every number is computed from `knowledge/` files on 2026-12-13.

**Scope warning.** Only 5 of the hub's 17 inventoried files are extracted: README.md, metadata.yaml, .pre-commit-config.yaml, docs/COURSE_FORMAT_INVENTORY.md and docs/COURSE_FORMAT_SPEC.md. **No course repository is extracted yet.** So this map can say what the hub's own documents report about three courses. It cannot say what any course teaches or claims about health, abilities or results.

Здесь записано, что извлечённые документы хаба говорят вместе, на что это опирается и как связано с исследованиями ASRP. Извлечено 5 из 17 файлов хаба. Ни один репозиторий курса ещё не извлечён, поэтому о содержании курсов и их заявлениях о здоровье, способностях или результатах здесь сказать ничего нельзя.

## Corpus at a glance / Корпус в цифрах

| | |
|---|---|
| Documents with a record | 5 (genres: reference 4 · research-report 1) |
| Not extracted | 12 hub documents, 3 archive copies, 15 course repositories (`manifest.yaml`) |
| Findings | 80 (core 0) · proven 62 · stated 12 · open 6 |
| Basis | own-data 35 · own-text 32 · study-text 13 |
| Evidence levels | E1 53 · E0 27 · none higher |
| Sources | 18 (resolved 4 · probable 8 · unresolved 6). Psi works are named by file name only |
| Hub claims | 18 (17 hold · 1 open). 3 claims link to research corners |

## Themes and claims / Темы и утверждения

### 1. What the hub is / Что такое хаб
- `c-hub-aggregates-fifteen-courses`: README and passport agree. The hub aggregates 15 course repositories as submodules. `.gitmodules` holds 15.
- `c-hub-passport-consistent`: status active, INTERNAL, mounted at `sources/courses-hub`, word for word in both files.
- `c-hub-labels-private-and-internal-unrelated` **[open]**: the "tension" between *private* and *INTERNAL* does not hold. The README gives both labels, and they describe different things (repository visibility and data class).
- `c-local-hook-is-the-only-gate`: validation is a local pre-commit hook running course-kit, because CI is down. It skips courses that are not checked out and v1 courses. On 2026-09-06 course-kit did not apply its schemas.

### 2. Written versus planned / Написано и запланировано
- `c-everything-is-draft`: all 88 status fields in the three inspected courses say *draft*. The 85 module and lesson files plus 3 course.yaml reconcile with the spec's 88. The spec is itself a draft, and its prototype linter is quarantined.
- `c-embedded-lessons-written-assessment-planned`: embedded-systems has its 52 lessons written and fully indexed. Its syllabus promises 24 graded labs, problem sets, a midterm and an oral exam, but those folders hold only a README. Tests and capstone labs do sit inside the lessons.
- `c-platform-identity-unfinished`: the uap course still uses the placeholder `pending-platform-course-id`, and 19 YAML files have an empty `remote_id`.
- `c-metadata-in-sidecar-yaml`: there is no front-matter in about 500 Markdown files. Identity lives in sidecar YAML by design.

### 3. What the courses rest on / На что опираются курсы
- `c-course-evidence-postures-differ`: embedded declares a source-first posture and a level. Extrasensory lessons name lecture videos and raw transcripts as their sources, and 15 of 24 lessons carry an "author's system" disclaimer. Uap keeps one primary PDF (a 2018 anti-gravity talk). The spec plans an `evidence_policy` field (source_first / author_model / mixed).
- `c-extrasensory-library-dwarfs-course-text`: the extrasensory lessons take 660 KB. The repository is 454 MB, of which 447 MB is 78 PDFs, and 197 MB sits in `private-only` folders with distribution limits. Only one of 79 PDFs is in Git LFS.
- `c-extrasensory-effect-traces-unread`: the only effect-related traces are a truncated disclaimer and a truncated "scientific context" note (sleep, hydration, breathing, oxygenation and stable attention). The lessons themselves are unread.
- `c-hub-docs-make-no-effect-claims`: none of the five documents claims an effect of a course on health, abilities or results.

### 4. Links to research / Связи с исследованиями
- `c-extrasensory-psi-library-meets-research`: the course stores primary psi literature (Rhine 1934, Bem and Honorton 1994, Jahn 1982, Puthoff and Targ 1976, three remote-viewing evaluations). `research-hub:c-percipient-and-psi-style-reports-unestablished` and `research-hub:c-anomalous-anticipation-psi-effects-contested` place such reports at hypothesis generation, with the literature contested. This is a topic link only: how the lessons use the library is unknown.
- `c-uap-course-frames-material-as-claims`: the lecture titles say "Claims" and "Hypotheses". `uap-reverse-engineering:p-archives-record-not-validate` records archive material the same way, as claims without validation.
- One document link: the inventory → `research-hub:c-percipient-and-psi-style-reports-unestablished` (`same_topic`, thematic).

### 5. How the documents treat themselves / Как документы относятся к себе
- `c-hub-docs-state-own-limits` is a **strength**. The documents name their scope (three of 15 courses, one date). They call the spec a draft and quarantine its prototype, admit two wrong premises, keep subjective lint rules as warnings, and list the history-rewrite risk of the LFS plan.
- `c-spec-body-lags-banner`: the spec's banner corrects it, but the body still has three navigation conventions, lab, exam and project tracks, and the bilingual mode that the banner removes.
- `c-spec-restates-inventory-figures-with-shifts`: the spec repeats the inventory's figures, but lesson sizes turn into medians or approximations (extrasensory "~16 KB" against an average of 18.3 KB).
- `c-format-work-rests-on-three-of-fifteen`: the spec is titled for all ASRP courses but is built on three of them.

## What holds solidly / Что держится твёрдо
- The hub's identity (15 courses, submodules, passport) is consistent across files.
- The inventory's counts are internally consistent and reconcile with the spec (88 drafts, 79 PDFs, about 500 Markdown files, 0 front-matter).
- The documents disclose their own limits and dates. Nothing in them overclaims about course effects.

## What stays open / Что остаётся открытым
- Every per-course question the corner exists for: goals, structure, effect claims and sources for all 15 courses (70 core batches and 25 optional batches are not extracted).
- Whether the counts of 2026-09-06 still hold at today's pins (metadata says last_updated 2026-11-19).
- Six findings failed verification. They include the uap title mismatch and the "Sources section" counts, each with a narrower wording in its verification notes.
- The owner's fork N-10 (arcanum12th-native or manual platform editing) decides whether the spec matters. It is recorded only as a stated open fork.

## Not expressible / Не выражается схемой
Claim kind, strength, basis, counter, status and evidence level have no slot in `claims.yaml`, so they are kept in `notes_en/ru`. The schema has no place for "self-checked by the writer", so that is said here and in each claim's `verification.verified_by`.
