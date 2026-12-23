# Session handoff -- 2026-12-23 (next dataset version: pre-registration drafted)

> **Handoff, not a source of truth.** It links to state and copies none. If it
> disagrees with `PROJECT_STATUS.md`, `PROJECT_STATUS.md` wins (CLAUDE.md §4a).
> When a newer `session_summary_*.md` exists, this one is historical.

## Read first, in this order
1. `CLAUDE.md`, then `PROJECT_STATUS.md` (Q-003 and Q-004 rows).
2. `docs/research/DATASET-NEXT/PRE_REGISTRATION.md` (draft, **not approved**) and
   `PLAN_DRAFT.md`.
3. `adr.md` ADR-022 and `docs/research/Q-004/LICENCE_PREP.md` (s.14 for clip origins).
4. Earlier handoff: `.ai-memory/session_summary_20261220.md` (environment, data
   locations, Q-004 history).

## What changed since the previous handoff
- The researcher answered the four origin questions and chose option A for planning
  (LICENCE_PREP s.14; PLAN_DRAFT s.4).
- Option A pre-registration drafted; its four arms were then tested **in memory** at the
  researcher's request (PRE_REGISTRATION s.12-13, `scripts/sandbox_dataset_next_removal_test.py`).
  No manifest or feature directory exists; no seed file changed.
- Correction to the previous handoff: `scripts/aggregate_all_v12.py` **does** have L-056
  checks (its "still has no" line was out of date).

## Next step (researcher's)
The four decisions in PRE_REGISTRATION section 11. Nothing is built or run before them.

## Still open
See the previous handoff's "Open decisions": Dunya terms, MTG/UPF position, legal advice
before commercial use, the Vaak request (not sent), BUG-010, the Phase 1-B correction note.

## Conventions the user set
- Update every affected document in the same change; do not ask per document.
- Commit explicit paths; push only when asked; never `--no-verify`.
- Do not read `review_board_archive/` (denied by auto-mode rules and ADR-021).
