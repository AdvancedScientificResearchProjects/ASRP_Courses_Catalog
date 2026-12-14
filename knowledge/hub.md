# Hub map — courses hub corner / Карта хаба — уголок хаба курсов

This page covers what the hub documents and the 15 course repositories say as a body, what that rests on, and how they meet ASRP research. The registry is `knowledge/claims.yaml`: **62 claims, 392 members**.

- Writers: `agent:opus:run-courses-hub-0701` wrote 8 hub claims, kept unchanged (2026-12-13). `agent:opus:run-courses-hub-0801` wrote the other 54 (2026-12-14). These include 9 old hub claims rewritten on the course base. One old claim, which said course text was unread, was removed.
- Self-check: the same author checked every claim against its members (`run-courses-hub-0702`, `-0802`). That self-check is not independent and is kept under `verification.self_check`.
- Independent verification (2026-12-14, `agent:sonnet:redteam-courses-hub-1214`, not the writer): every claim was read against its members, all 376 local member quotes were machine-checked at their locators, and members were opened in the course files. Result: 57 claims hold as worded. 5 claims do not hold as worded and are marked **[open]**. The narrower wording that does hold is in their `verification.notes`. The checker confirmed 4 of the writers' own 4 failures and added `c-platform-identity-unfinished`.
- Sample of 40 core findings across 12 courses (ai-agents, artifacts, breathing-practices and body-building have no core findings): every quote stands at its locator and no `proven` rests on `study-text`. Weak spots: `f-b62-rtosev-cautions` says "every entry" but quotes three entries, and in `f-b46es-calendar-16-weeks` the quote is the heading while the per-week content is in the table below it.
- Every number is computed from `knowledge/` files on 2026-12-14.

How to read a claim:
1. Open `claims.yaml` and take its `members` (`courses-hub:f-…`).
2. Find each finding in `findings/<document>.yaml` and read its `quote` at its `locator`.
3. `notes_en` gives the kind, the courses, the documents, the strength, the basis, the member statuses and the counter-evidence.

A claim marked "rests only on stated findings" has no member that an independent verifier confirmed. The hub never says whether a teaching is true. It says what the courses say and what that rests on.

Здесь записано, что документы хаба и 15 репозиториев курсов говорят вместе, на что это опирается и как связано с исследованиями ASRP. В реестре 62 утверждения. После независимой проверки (2026-12-14) 57 держатся в своей формулировке, 5 помечены **[open]**. Самопроверка автора **не независимая**, она сохранена в `verification.self_check`. Хаб не оценивает, истинно ли учение. Он фиксирует, что говорят курсы и на что это опирается.

## Known gaps / Известные пробелы

Read every claim with these gaps in mind.

1. **Four batches were not extracted.** Together they hold 45 files, listed path by path in `manifest.yaml` `not_extracted`.
   - b70: tarot module 4 lesson 2 and module 5 (interpretation method, coding and repeatability, reading ethics).
   - x04: extrasensory module 3. This covers the homework of lesson 1 and all of lessons 2–3.
   - x06 and x07: extrasensory module 4, from the Russian text and homework of lesson 1 through lesson 5. The nutrition lesson is among them.
   - b68 delivered tarot guide pages that no finding quotes.
2. **About a third of findings are `stated`** (2593 of 7799). Their verifier did not finish, so a stated finding is **unverified**. A retelling (`study-text`) is never `proven` either. Claims say when they rest on stated findings. 3 claims rest only on stated findings, and 3 more rest on them for a key part.
3. **Course files were read at default-branch heads on 2026-12-13, not at the commits the hub pins.** The hub's own documents of September 2026 describe an older state (`c-hub-snapshots-predate-course-reads`). A count in a course claim is a count at the head that was read.
4. **Privacy sweep.** The sweep of 2026-12-14 checked for e-mails, phone numbers, private names, prices and secrets. It found no e-mail, phone number, price or secret. One first name inside a folder name in two source titles was replaced by a placeholder.
   - One course's source materials note that a course price exists. The price is not recorded.
   - A historical company contract sum appears in a public talk retold in the UAP course. It is not a course price.

Пробелы:
- Не извлечены батчи b70 (tarot, модули 4–5), x04, x06 и x07 (extrasensory, модули 3–4), всего 45 файлов.
- Около трети находок (2593 из 7799) — stated, то есть не проверены.
- Файлы курсов прочитаны на головах веток по умолчанию 2026-12-13, а не на коммитах, закреплённых в хабе.
- Проверка на персональные данные, цены и секреты ничего не нашла.

## Corpus at a glance / Корпус в цифрах

| | |
|---|---|
| Documents with a record | 463 (17 hub documents · 446 course documents) |
| Findings | 7799 (core 606) · proven 4949 · stated 2593 · open 257 · refuted 0 |
| Basis | own-text 5073 · study-text 2502 · own-data 224 |
| Evidence levels | E0 5154 · E1 2645 · none higher |
| Sources | 2015 (resolved 648 · probable 801 · unresolved 566), 2496 before dedup |
| Runs | 180 |
| Claims | 62 (57 hold · 5 open) · 12 link to research corners (research-hub, uap-reverse-engineering) |

| Course | Docs | Findings | Core | Core proven |
|---|---|---|---|---|
| extrasensory | 105 | 2257 | 155 | 146 |
| uap-reverse-engineering | 61 | 1139 | 71 | 39 |
| embedded-systems | 39 | 365 | 29 | 29 |
| ai-agents | 20 | 363 | 0 | 0 |
| communication-protocols | 32 | 357 | 88 | 61 |
| microelectronics | 20 | 338 | 4 | 4 |
| artifacts | 18 | 329 | 0 | 0 |
| lucid-dreams | 19 | 315 | 40 | 24 |
| breathing-practices | 24 | 313 | 0 | 0 |
| robotics | 20 | 300 | 37 | 26 |
| security-ssh-debugging | 21 | 282 | 43 | 24 |
| body-building | 15 | 276 | 0 | 0 |
| rtos-embedded-os | 19 | 267 | 27 | 17 |
| finsler-geometry | 20 | 248 | 54 | 26 |
| tarot | 13 | 202 | 35 | 14 |
| hub documents | 17 | 448 | 23 | 18 |

Extrasensory and UAP hold 43% of all findings. Four courses (ai-agents, artifacts, breathing-practices, body-building) have no core findings yet, so their claims rest on raw findings.

## Themes and claims / Темы и утверждения

### 1. The hub itself / Сам хаб
- `c-hub-aggregates-fifteen-courses`: the README and the passport agree. The hub aggregates 15 course repositories as submodules.
- `c-hub-passport-consistent`: status active, INTERNAL, mounted at `sources/courses-hub`. The wording is the same in both files.
- `c-hub-labels-private-and-internal-unrelated` **[open]**: the claimed "tension" between *private* and *INTERNAL* does not hold. The two labels describe different things: repository visibility and data class.
- `c-local-hook-is-the-only-gate`: validation is a local pre-commit hook. The pull-request workflow is written but parked, because Actions is down across the organisation.
- `c-hub-docs-state-own-limits`, `c-spec-body-lags-banner`, `c-spec-restates-inventory-figures-with-shifts`, `c-metadata-in-sidecar-yaml`: the format documents state their own limits. The spec's body lags its banner.
- `c-format-work-rests-on-three-of-fifteen`: the format spec measures 3 courses. Later hub documents widen the base to 15 courses and to 5 courses, but the spec was not rewritten.
- `c-hub-docs-make-no-effect-claims`: no hub document claims an effect of any course. The review prompts ask auditors to check the courses' empirical claims and to treat a chance result as normal.

### 2. What is written and what is planned / Написано и запланировано
- `c-everything-is-draft`: every course is a draft. The hub counts and the course files agree. No file says review or published. The extrasensory `course.yaml` carries no status field at its head, so its draft rests on the September hub count.
- `c-platform-identity-unfinished` **[open]**: the claim "no course is shown as published" is too wide. The `course.yaml` files carry an empty remote_id and the UAP course keeps a placeholder id, and the guides say nothing in the repository shows the publishing workflow has been run. But the September inventory counts an empty remote_id in only 19 YAML files (all of UAP and one of extrasensory), so embedded-systems and extrasensory had platform ids on their module and lesson files. A platform copy of them is likely.
- `c-readiness-no-course-ready` **[open]**: the readiness rating finds no course at 90 on either scale, and it admits its scripts are lost. The "19 of 33 units" figure is not in any member.
- `c-hub-snapshots-predate-course-reads`: the September counts (extrasensory 7 modules and 24 lessons, UAP 12 lessons) differ from the course guides read now (9 and 40, and 14).
- `c-embedded-lessons-written-assessment-planned`, `c-embedded-rigour-vs-own-indexes`: embedded has 52 lessons written. Its labs and exams are only promised, and its indexes disagree on the lesson count (52, 26 and 27).
- `c-uap-structure-unfinished`: 14 weeks are promised but there are 8 lecture files. The source registry calls itself "a working queue".
- `c-aiagents-context-lags-lessons`, `c-robotics-safety-rule-parameters-open`, `c-rtos-guarantees-need-measurement`: context files lag behind the lessons. Safety parameters are undecided, and materials named as sources are missing.

### 3. Shared template / Общий шаблон
- `c-courses-share-scaffold-template`: ten courses come from one scaffold. Identical sentences for the module goal and result survive in at least six of them. The lesson texts are each course's own.
- `c-courses-share-showcase-guide`: a common guide/ layer quotes the course files by path and line and passes no verdict. Its no-loss pages give commands but no run result.
- `c-courses-template-safety-rules-out-of-place`: one safety block is copied into every course. So technical courses ban medical promises, and tarot and artifacts ban unauthorised access. This claim rests only on stated findings.
- `c-courses-leave-audience-unstated` **[open]**: five courses say their audience or level is not stated, and embedded gives conflicting signals. The wording "no course" is too wide.

### 4. Evidence and sources / Доказательства и источники
- `c-course-evidence-postures-differ`: extrasensory, UAP and tarot use their own evidence ladders. Embedded is source-first. About nine courses name no evidence class; they give each source a use and a caution instead.
- `c-courses-every-source-carries-caution`: the source registers pair every reference with an intended use and a limiting caution.
- `c-courses-school-media-context-not-evidence`: seven courses say ASRP school and media material is context or language, not evidence.
- `c-commproto-standards-first-claims-unmeasured`: standards come first, and 5 of 38 sources are case studies. Some lesson claims ("most often") still carry no data.
- `c-bodybuilding-cites-reviews-with-caveats`: where body-building cites, it cites reviews by register code. One DOI is mixed up, and one citation is stretched beyond its source. This claim rests only on stated findings.
- `c-finsler-rigour-with-open-checks`, `c-micro-measure-first-low-voltage`, `c-aiagents-bounded-loop-and-limits`, `c-security-defensive-boundary`: the technical courses teach bounded, checkable practice and name their limits. Examples: a reasoning trace is not truth, a simulation is not proof, a threat model is not permission.

### 5. Effect claims on health, abilities or results / Заявления об эффектах
- `c-effect-claims-sit-in-five-courses`: effect claims sit in body-building, breathing, extrasensory, lucid-dreams and artifacts. The technical courses and Finsler claim learner skills only. Tarot claims a benefit from reflection without evidence.
- `c-safety-rules-vs-lesson-wording`: body-building bans promises about posture or injury-free training, and its lessons make both. Lucid promises no result, yet says its plan "sharply raises your chances".
- `c-lessons-firmer-than-own-briefs`: the closing lessons of two courses are firmer than their own research briefs. In lucid-dreams this concerns nightmares and motor transfer; in body-building, the plan called "evidence-based".
- `c-titles-promise-beyond-lessons`: the extrasensory and lucid titles promise a "Body Food System" based on genetics and the microbiome. The lucid title also promises VR training. The lessons do not carry either.
- `c-bodybuilding-boundary-and-red-flags` / `c-bodybuilding-lessons-unsourced-effects`: there is a clear medical boundary and a red-flag list. Beside them, six lessons repeat "weights won't make a woman massive" and claims about shape, tone and posture, without a source.
- `c-breathing-promising-not-treatment` / `c-breathing-unsourced-mechanisms` / `c-breathing-inherited-energy-fragment`: breathing words its evidence carefully ("may support regulation", healthy volunteers, not medicine). Some lessons state textbook mechanisms without a citation. A fragment inherited from extrasensory speaks of "energy gain" with no measure.
- `c-lucid-modest-and-sleep-first`: lucid is modest. No technique works for everyone, MILD works on about 15–20% of nights, and sleep comes first.
- `c-artifacts-cultural-function-not-effect` / `c-artifacts-tradition-claims-untested`: amulets are treated as cultural objects with no proven force. One lesson still retells the tradition that an amulet acts on physiology, and it offers no test.

### 6. Extrasensory / Экстрасенсорика
- `c-extrasensory-title-vs-honest-frame`: the title promises "unlocking low-activity brain areas". The lessons say there are no scientifically confirmed cases and that no gift is promised.
- `c-extrasensory-labels-author-model`: castes, chakras, subtle bodies and the elements are labelled as the author's model. A six-level evidence ladder is used in lessons and homework.
- `c-extrasensory-teaches-cosmology-in-own-voice`: beside the labels, lessons assert several things without sources: a living Earth "meant literally", caste sub-levels, allies from past lives, and a first channel that opens under pressure.
- `c-extrasensory-health-boundary-firm`: the course keeps a firm health boundary. Biofield healing is tagged unsupported, complaints go to a doctor, and a retold blinded therapeutic-touch test scored at chance.
- `c-extrasensory-unsourced-body-mechanisms`: some lessons explain panic, blood and sugar effects without a source. One step is labelled the author's own. The members on mechanisms are stated.
- `c-extrasensory-blind-tests-chance-baseline`: perception drills are blind and scored against chance (20% for Zener cards). No run result is recorded.
- `c-extrasensory-library-dwarfs-course-text`, `c-extrasensory-psi-library-meets-research`: the course stores a large psi library. The course's own lesson and the research hub agree that psi is unestablished.

### 7. UAP / НЛО
- `c-uap-course-frames-material-as-claims`: the material is treated as claims to be tested. A patent shows only that a mechanism was claimed. A positive result needs dummy-load, off-resonance and blind controls.
- `c-uap-ordinary-explanations-first`: base rates and ordinary physics come before any exotic model.
- `c-uap-null-verdict-rewarded`: a clean null or undecided dossier gets full marks.
- `c-uap-exotic-claims-graded-low`: testimony on element 115 and on time machines is graded L1. A related patent application was never granted. The claimed fuel load is about 22 orders of magnitude above real synthesis.
- `c-uap-ecp-hypothesis-only`: ASRP's percipient method is admitted only to generate hypotheses. It is never used as a diagnosis of a named person.

### 8. Lucid dreams, tarot / Осознанные сны, таро
- `c-lucid-quarantines-ecosystem-health-claims`: the course quarantines ASRP.media's health claims for the Banchenko algorithm. The research hub records that the algorithm's success rests on self-reports from 7 of 18 volunteers who completed, judged without EEG.
- `c-tarot-semiotic-not-divination`: Tarot is taught as a semiotic system. Prediction and health effects sit at level 4, and a spread "does not know the future".
- `c-tarot-projection-explains-hits` **[open]**: the module 3 lessons explain a "hit" by projection. But the research link belongs to the guide, not to module 3, and all course members sit in one document.

### 9. Courses and ASRP research / Курсы и исследования ASRP
- `c-courses-lean-on-asrp-studies-as-framework`: courses use ASRP research as a framework or context, not as proof. This claim rests only on stated findings.
  - UAP uses its study archives mostly to downgrade claims.
  - Extrasensory labels an ASRP article "not proof".
  - Lucid quarantines ASRP.media articles.
  - Breathing marks ASRP media "context only".
- There are many links from course documents to research corners (about 250), and nearly all are `same_topic` (thematic). Direct links exist only in UAP and extrasensory.
- 12 claims carry research members, always as `qualifies`, `same` or `explains`. Course findings that retell ASRP studies enter as `explains`, never as support (rule K22). The cross-references inside the ASRP ecosystem are not independent of each other (`research-hub:c-asrp-ecosystem-cross-references-not-independent`).

## What holds solidly / Что держится прочно
- Every course is a draft. The hub counts and the course files agree: 13 of 14 `course.yaml` at the heads read say `draft` and none says review or published (extrasensory dropped its status field in November). Whether a course is published is not settled: see `c-platform-identity-unfinished`.
- The UAP course's sceptical method: ordinary explanations first, a null verdict rewarded, exotic testimony graded L1. All of this is in proven own-text.
- The extrasensory course's firm health boundary, and its own lesson saying there are no confirmed ESP cases. Both are proven, and both sit beside a title that promises more.
- Body-building bans promises, and its lessons make them. The rule and the lessons are both proven own-text.
- The technical courses (embedded, RTOS, security, robotics, microelectronics, communication-protocols, Finsler) claim only learner skills and name their limits.
- The shared scaffold and guide layer: identical sentences were checked in six to seven courses.

## What stays open / Что остаётся открытым
- The 5 open claims above.
- Claims resting wholly or partly on stated findings: `c-courses-template-safety-rules-out-of-place`, `c-courses-lean-on-asrp-studies-as-framework`, `c-bodybuilding-cites-reviews-with-caveats`, `c-extrasensory-unsourced-body-mechanisms` (the mechanisms), and `c-lessons-firmer-than-own-briefs` (the brief side). These need an independent verifier.
- Whether tarot modules 4–5 and extrasensory modules 3–4 change any claim. They are not extracted (b70, x04, x06, x07). The extrasensory nutrition lesson is among them.
- Whether the course heads read on 2026-12-13 match the hub pins.
- Whether the studies the lessons cite say what the lessons say: Spoormaker 2006, Erlacher 2010, Rosa 1998, and the protein and volume meta-analyses. None was opened here.

## Not expressible / Невыразимо
- Whether any practice works. No course records its own outcome data. The blind drills and the 30-day plans have no logged results.
- Who teaches whom. Audience, authors and student data are absent, or left out by policy.
- Money and law. A course price exists in one course's source materials and is not recorded. Copyright and the publishing blocker are questions for the owner, not memory facts.
