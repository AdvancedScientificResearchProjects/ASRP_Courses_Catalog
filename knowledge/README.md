# Knowledge corner — courses hub

This folder holds machine-readable knowledge about this repository. It follows the ASRP knowledge standard 1.2 for a content hub (`rules/knowledge-standard.md` §13 in asrp.memory).

The hub aggregates 15 course repositories as submodules. For each course, the corner records:
- the stated goal and the structure;
- what is written and what is only planned;
- claims about effects on health, abilities or results;
- the sources named;
- links to ASRP research.

The texts are the canon. This folder records what each text says, what it rests on, and how it links to other texts and to research.

**State: extracted.** 480 documents have a record. All batches are extracted: b70 (tarot modules 4–5) and x04, x06 and x07 (extrasensory modules 3–4) were merged on 2026-12-14. Ten files have no record and no finding that quotes them; `manifest.yaml` `not_extracted` lists each one.

## Contents

| | |
|---|---|
| Document records (`documents/`) | 480 (17 hub documents, 463 course documents) |
| Findings (`findings/`) | 8136, of which 647 are core and 7489 raw |
| Record status | proven 5184 · stated 2686 · open 266 · refuted 0 (every finding has been verified) |
| Basis | own-text 5289 · study-text 2623 · own-data 224 |
| Evidence level | E1 2695 · E0 5441 |
| Sources (`sources.yaml`) | 2083 after dedup, 2572 before (resolved 660 · probable 818 · unresolved 605) |
| Claims (`claims.yaml`) | 63 (58 hold · 5 open). The map is in `hub.md` |
| Runs (`runs/`) | 189 |

To check the corner, run `python3 tools/check_knowledge.py <this repo>` from asrp.memory. It reports 0 errors, both with and without `--corners` (research-hub, uap-reverse-engineering).

## How it was made

1. **Writers.** Per-batch agent runs recorded findings with verbatim quotes and `path:line` locators. They also recorded the sources each finding rests on, and one document record per file.
2. **Verifiers.** Independent runs, not the writers, checked each finding against its quote with a default-reject rule. A strict pass then promoted core findings. Every finding has been through this check; the last 59 (batch x01) were verified on 2026-12-14.
3. **Assembly** used `run/assemble.py`. A privacy sweep (latest: 2026-12-14) found no e-mails, phone numbers, prices or secrets. It found one first name in a folder name inside two source titles; it was replaced by a placeholder (the course path itself is unchanged in the course repository).
4. **Claims** (`claims.yaml`) were written by `agent:opus:run-courses-hub-0701` and `-0801`. The same author self-checked them (`-0702`, `-0802`); that is not independent. `agent:sonnet:redteam-courses-hub-1214` then verified every claim independently on 2026-12-14: 57 pass, 5 open. After the last four batches were merged, `agent:opus:run-courses-hub-0901` amended 7 tarot and extrasensory claims and added 1; `agent:sonnet:redteam-courses-hub-1214-r2` then checked those 8 independently the same day: 7 pass, 1 open (`c-extrasensory-labels-author-model`). In all, 58 claims pass and 5 are open.

## What `proven` means here

There are two separate axes:
- `record_status` says whether the **record** is right.
- `evidence_level` (E0–E4) says how strong the **claim** is.

For `own-text` and `own-data`, `proven` means only one thing: a verifier who is not the writer confirmed that the document says this. It does not mean the teaching is true. A retelling (`study-text`) is never `proven`. A `stated` finding is **not** unverified: all 2686 passed the mechanical and semantic check and stay `stated` by rule. 2555 are retellings, 75 are `own-data` and 56 are writer observations (such as internal inconsistencies) that their verifiers did not promote. `open` (266) means a finding failed verification or was set aside by its verifier.

## Known limits

- **Stated retellings.** 2555 findings retell a source the lesson names; the retold source was not opened, so they show what the course says, not what the source says.
- **Open claims.** 5 of 63 claims do not hold as worded; the narrower wording is in `verification.notes`.
- **Heads, not pins.** Course files were read at default-branch heads on 2026-12-13, not at the commits the hub pins. The hub's own September 2026 documents describe an older state. Compared with the pins on 2026-12-14: 372 of 463 course files are identical, 70 are new (`guide/` folders), 21 changed (mostly course `README.md`); 338 of 8136 findings rest on the new or changed text.
- **Prices.** No price is recorded. One course's source materials note that a price exists. `docs/MIGRATION_COST.md` measures cost as effort, not money.
- **Legal and people questions.** Copyright, the publishing blocker, named companies and public persons go to the owner as notes, not into this corner.
