# Session handoff -- 2026-12-28 (S72: margin rule run, margins kept, ADR-023 proposed)

> **HISTORICAL DOCUMENT -- superseded by `session_summary_20261229.md`.**
>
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
  refining ADR-002. ADR-023 was written later the same day, as PROPOSED.
- The researcher chose a shift-based margin rule and its numbers; it was committed before any S72 margin was looked at.
- Departure from the 2026-12-26 handoff: S72 changes no cached clip file, so `FEATURE_VERSION` should not be bumped;
  a separate model stamp and model folder are proposed instead.

## Later the same day
- The rule commits were pushed. The margin script was written, committed and run once; results in `MARGIN_RULE.md` section 9.
  The rule did not do what was expected of it; see L-061.

## Next, each needing approval
Margins decided (0.001 / 0.003 kept, chosen after the Rule C result) and ADR-023 written as PROPOSED; `scripts/s72_features.py`
passed `scripts/sandbox_s72_verify.py`. Then: accept or reject ADR-023; then models; then, optionally, the home beta.
