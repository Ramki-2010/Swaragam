# Session handoff -- 2026-12-29 (ADR-023 accepted as v1.5.0; no models built)

> **HISTORICAL since 2027-01-01.** Current handoff: `.ai-memory/session_summary_20270101.md`.

> **Handoff, not a source of truth.** It links to state and copies none. If it
> disagrees with `PROJECT_STATUS.md`, `PROJECT_STATUS.md` wins (CLAUDE.md §4a).
> When a newer `session_summary_*.md` exists, this one is historical.

## Read first
1. `CLAUDE.md`, then `PROJECT_STATUS.md`.
2. ADR-023 (`adr.md`), then `docs/research/TONIC/ACTION_BOARD.md` item 12.
3. Previous handoff: `.ai-memory/session_summary_20261228.md`.

## What happened
- The researcher accepted ADR-023 as v1.5.0, with no model build and no push.

## Open before models are built
- The grid guard in `scripts/s72_features.py` allows 0.1 cents off the grid, but steady notes need steps that agree to
  3 decimals. In a one-off in-memory check on 2026-12-28 (not in a script), adding 0.05-cent jitter to one clip passed the
  guard and cut its steady notes from 194 to 0. The 69 clips are on the grid, so no recorded result is affected.
  Not fixed; changing the function needs approval.
- **Closed later the same day (researcher approved).** Even 0.0004 cents of jitter lost notes (194 to 113 on that clip). The
  guard now allows rounding error only (1e-9 cents) and `scripts/sandbox_s72_verify.py` has both jitter cases. The features of
  all 69 clips are unchanged. Pitch from another tracker must be snapped to the grid first, as `like_ours` in
  `scripts/sandbox_external_common.py` does.

## Next, each needing approval
Build the v1.5.0 models with their own stamp and folder; then, optionally, the home beta.
