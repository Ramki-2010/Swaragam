> **HISTORICAL DOCUMENT -- DO NOT USE AS CURRENT STATE.** Superseded by
> `session_summary_20261224.md`. Content below is preserved unaltered.

# Session handoff -- 2026-12-23 (69-clip next dataset version built)

> **Handoff, not a source of truth.** It links to state and copies none. If it
> disagrees with `PROJECT_STATUS.md`, `PROJECT_STATUS.md` wins (CLAUDE.md §4a).
> When a newer `session_summary_*.md` exists, this one is historical.

## Read first, in this order
1. `CLAUDE.md`, then `PROJECT_STATUS.md` (Q-003 and Q-004 rows).
2. `docs/research/DATASET-NEXT/PRE_REGISTRATION.md` (approved, built and run; s.13-14) and
   `PLAN_DRAFT.md`.
3. `adr.md` ADR-022 and `docs/research/Q-004/LICENCE_PREP.md` (s.14 for clip origins).
4. Earlier handoff: `.ai-memory/session_summary_20261220.md` (environment, data
   locations, Q-004 history).

## What changed since the previous handoff
- The researcher answered the four origin questions and chose option A for planning
  (LICENCE_PREP s.14; PLAN_DRAFT s.4).
- Option A pre-registration drafted; its four arms were then tested **in memory** at the
  researcher's request (PRE_REGISTRATION s.12-13, `scripts/sandbox_dataset_next_removal_test.py`).
  No seed file changed.
- The 69-clip version was then approved, built and run (PRE_REGISTRATION s.14). v1.3.2
  stays canonical. `pcd_results/features_next/` is gitignored: rebuild with
  `scripts/build_dataset_next.py --saraga-zip <zip>` (also needs the 2026-12-20 re-extractions).
- Correction to the previous handoff: `scripts/aggregate_all_v12.py` **does** have L-056
  checks (its "still has no" line was out of date).

## Next step (researcher's)
Decide whether the 69-clip version replaces v1.3.2 as the canonical reference (needs an ADR,
PRE_REGISTRATION s.7) and give it a name. Not to be decided on the accuracy figure.

## Still open
See the previous handoff's "Open decisions": Dunya terms, MTG/UPF position, legal advice
before commercial use, the Vaak request (not sent), BUG-010, the Phase 1-B correction note.

## Conventions the user set
- Update every affected document in the same change; do not ask per document.
- Commit explicit paths; push only when asked; never `--no-verify`.
- Do not read `review_board_archive/` (denied by auto-mode rules and ADR-021).
