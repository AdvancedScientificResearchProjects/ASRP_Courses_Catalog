# Knowledge corner — courses hub

Machine-readable knowledge of this repository under the ASRP knowledge standard 1.2 (content hub; `rules/knowledge-standard.md` §13 in asrp.memory). The hub aggregates 15 course repositories as submodules. The corner is meant to record, per course, the stated goal, the structure, what is written and what is only planned, claims about effects on health, abilities or results, the sources named, and links to ASRP research. The texts are the canon. This folder records what each text says, what it rests on and how it links to other texts and to research.

**State: partial.** 5 of the hub's 17 inventoried files are extracted and verified (batches b01–b02). The 12 other hub documents and all 15 course repositories are not extracted yet; `manifest.yaml` `not_extracted` lists each of them with its batch range.

## Contents

| | |
|---|---|
| Document records (`documents/`) | 5 — README.md, metadata.yaml, .pre-commit-config.yaml, docs/COURSE_FORMAT_INVENTORY.md, docs/COURSE_FORMAT_SPEC.md |
| Findings (`findings/`) | 80, core 0 and raw 80 (the verifiers named core candidates but did not promote them) |
| Record status | proven 62 · stated 12 · open 6 |
| Basis | own-data 35 · own-text 32 · study-text 13 |
| Evidence level | E1 53 · E0 27 |
| Sources (`sources.yaml`) | 18 (resolved 4 · probable 8 · unresolved 6) |
| Hub claims (`claims.yaml`) | 18 (17 hold · 1 open). The map is in `hub.md` |
| Runs (`runs/`) | extract 2 · semantic 2 |

Check: `python3 tools/check_knowledge.py <this repo>` from asrp.memory. It gives 0 errors. Research ids resolve with `--corners` (research-hub, uap-reverse-engineering).

## How it was made

1. **Writers** (agent runs `run-courses-hub-b01`, `-b02`) recorded findings with verbatim quotes and `path:line` locators, the sources each finding rests on, and one document record per file.
2. **Independent verifiers** (`run-courses-hub-b01-verify`, `-b02-verify`, not the writers) checked each finding against its quote with a default-reject rule. Six findings failed. They are `open`, stay raw, and no document rests on them.
3. **Assembly** used `run/assemble.py` unchanged. Two manual steps followed: one `links_internal` to a hub file that has no record yet was moved to `links_other_hubs`, and `not_extracted` was curated by hand. Then a privacy sweep ran and found no personal data, prices or contract terms.
4. **Hub claims** (`claims.yaml`, writer `agent:opus:run-courses-hub-0701`) were self-checked against their members by the same author (`run-courses-hub-0702`). This is not an independent verification.

## What `proven` means here

There are two axes. `record_status` says whether the **record** is right. `evidence_level` (E0–E4) says how strong the **claim** is. For `own-text` and `own-data`, `proven` means only that a verifier who is not the writer confirmed the document says this. The inventory's counts were not re-measured against the course repositories. A retelling (`study-text`) is never `proven`.

## Known limits

- No course text is extracted yet. Nothing here records what any course teaches or claims about health, abilities or results. The hub documents themselves make no such claims (`c-hub-docs-make-no-effect-claims`).
- The inventory and the spec cover three of the 15 courses (embedded-systems, uap-reverse-engineering, extrasensory) at the pins of 2026-09-06. The pins may have moved since.
- No core findings yet. Promotion needs a strict verifier pass with the falsifiability fields filled.
- Prices: none appear in the extracted files. `docs/MIGRATION_COST.md` (not extracted) measures cost as effort in files and operations, not money. Course price data, if any course holds it, should be recorded only as the fact that a price exists.
- Legal: `docs/reviews/2026-09-07-copyright-audit.md` (not extracted) calls itself a blocker for publishing the hub. Copyright and distribution questions go to the owner as notes, not into this corner.
