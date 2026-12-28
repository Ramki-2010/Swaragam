# Session handoff -- 2026-12-28 (S72 proposal drafted; margin rule committed)

> **Handoff, not a source of truth.** It links to state and copies none. If it
> disagrees with `PROJECT_STATUS.md`, `PROJECT_STATUS.md` wins (CLAUDE.md §4a).
> When a newer `session_summary_*.md` exists, this one is historical.

## Read first
1. `CLAUDE.md`, then `PROJECT_STATUS.md`.
2. `docs/research/TONIC/ACTION_BOARD.md` item 12.
3. `docs/research/TONIC/BINS_TEST.md`, `UNSEEN_TEST.md`, then `MARGIN_RULE.md`.
4. Previous handoff: `.ai-memory/session_summary_20261226.md`.

## What happened
- A proposal to adopt the spread histogram (S72) was drafted in chat only: a new version beside v1.3.2, built on v1.4.0,
  refining ADR-002. **No ADR is written.**
- The researcher chose a shift-based margin rule and its numbers; it was committed before any S72 margin was looked at.
- Departure from the 2026-12-26 handoff: S72 changes no cached clip file, so `FEATURE_VERSION` should not be bumped;
  a separate model stamp and model folder are proposed instead.

## Next, each needing approval
Write and run the script for `MARGIN_RULE.md`; then decide ADR-023; then build models; then, optionally, the home beta.
