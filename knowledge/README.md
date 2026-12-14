# Knowledge corner — courses hub

This folder holds machine-readable knowledge about this repository. It follows the ASRP knowledge standard 1.2 for a content hub (`rules/knowledge-standard.md` §13 in asrp.memory).

The hub aggregates 15 course repositories as submodules. For each course, the corner records:
- the stated goal and the structure;
- what is written and what is only planned;
- claims about effects on health, abilities or results;
- the sources named;
- links to ASRP research.

The texts are the canon. This folder records what each text says, what it rests on, and how it links to other texts and to research.

**State: mostly extracted.** 463 documents have a record. Four batches (45 course files) were not extracted: b70 (tarot modules 4–5), and x04, x06 and x07 (extrasensory modules 3–4). `manifest.yaml` `not_extracted` lists each file.

## Contents

| | |
|---|---|
| Document records (`documents/`) | 463 (17 hub documents, 446 course documents) |
| Findings (`findings/`) | 7799, of which 606 are core and 7193 raw |
| Record status | proven 4949 · stated 2593 · open 257 · refuted 0 |
| Basis | own-text 5073 · study-text 2502 · own-data 224 |
| Evidence level | E1 2645 · E0 5154 |
| Sources (`sources.yaml`) | 2015 after dedup, 2496 before (resolved 648 · probable 801 · unresolved 566) |
| Claims (`claims.yaml`) | 62 (57 hold · 5 open). The map is in `hub.md` |
| Runs (`runs/`) | 180 |

To check the corner, run `python3 tools/check_knowledge.py <this repo>` from asrp.memory. It reports 0 errors, both with and without `--corners` (research-hub, uap-reverse-engineering).

## How it was made

1. **Writers.** Per-batch agent runs recorded findings with verbatim quotes and `path:line` locators. They also recorded the sources each finding rests on, and one document record per file.
2. **Verifiers.** Independent runs, not the writers, checked each finding against its quote with a default-reject rule. A strict pass then promoted core findings. Findings whose verifier did not finish stay `stated`.
3. **Assembly** used `run/assemble.py`. A privacy sweep (latest: 2026-12-14) found no e-mails, phone numbers, prices or secrets. It found one first name in a folder name inside two source titles; it was replaced by a placeholder (the course path itself is unchanged in the course repository).
4. **Claims** (`claims.yaml`) were written by `agent:opus:run-courses-hub-0701` and `-0801`. The same author self-checked them (`-0702`, `-0802`); that is not independent. `agent:sonnet:redteam-courses-hub-1214` then verified every claim independently on 2026-12-14: 57 pass, 5 open.

## What `proven` means here

There are two separate axes:
- `record_status` says whether the **record** is right.
- `evidence_level` (E0–E4) says how strong the **claim** is.

For `own-text` and `own-data`, `proven` means only one thing: a verifier who is not the writer confirmed that the document says this. It does not mean the teaching is true. A retelling (`study-text`) is never `proven`. A `stated` finding is unverified.

## Known limits

- **Unextracted batches.** b70, x04, x06 and x07 were not extracted (see above). Claims about tarot and extrasensory may miss what those lessons say.
- **Unverified findings.** About a third of the findings are `stated`, because their verifier did not finish.
- **Heads, not pins.** Course files were read at default-branch heads on 2026-12-13, not at the commits the hub pins. The hub's own September 2026 documents describe an older state.
- **Prices.** No price is recorded. One course's source materials note that a price exists. `docs/MIGRATION_COST.md` measures cost as effort, not money.
- **Legal and people questions.** Copyright, the publishing blocker, named companies and public persons go to the owner as notes, not into this corner.
