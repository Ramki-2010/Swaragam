> **HISTORICAL DOCUMENT -- DO NOT USE AS CURRENT STATE.** Superseded by
> `session_summary_20261226.md`. Content below is preserved unaltered.

# Session handoff -- 2026-12-24 (Sa found wrong; corrected Sa tested)

> **Handoff, not a source of truth.** It links to state and copies none. If it
> disagrees with `PROJECT_STATUS.md`, `PROJECT_STATUS.md` wins (CLAUDE.md §4a).
> When a newer `session_summary_*.md` exists, this one is historical.

## Read first, in this order
1. `CLAUDE.md`, then `PROJECT_STATUS.md` (Known Limitations, Priority Plan).
2. `docs/research/TONIC/ACTION_BOARD.md`: every open correction and its status.
3. `docs/research/TONIC/DRONE_METHOD.md`, `PRE_REGISTRATION.md` (s.7 results) and
   `CORRECTED_VERSION_DRAFT.md`.
4. `.ai-memory/bugs.md` BUG-020 to BUG-023, `lessons.md` L-059.
5. Earlier handoff: `.ai-memory/session_summary_20261223.md` (69-clip version).

## What changed since the previous handoff
- The question "more data or better algorithm" led to a check of Sa, which was wrong on many clips.
- Sa measured from the drone for the clips without an outside value; likely YouTube sources found
  for 17 clips (`docs/research/Q-004/LICENCE_PREP.md` s.15).
- Pre-registered in-memory test of correct Sa and a repaired gate: run and recorded.
- Parallel extraction added (`scripts/extract_parallel.py`), output byte-identical.
- No production code, frozen cache or baseline changed.

## Data and environment
- Interpreter and versions: `CLAUDE.md` §9. Outputs: `Tonic results/` (gitignored).
- Outside Sa values are read from the Saraga zip and the varnam yaml, never committed (ADR-022).
- Rebuild order: `sandbox_tonic_drone.py` features (dev, known, unknown), `develop`, `validate`, `apply`;
  then `sandbox_tonic_test.py`.

## Open, researcher's
- Set Sa by ear for one clip: `scripts/sandbox_tonic_listen.py`, then `--score`.
- Approve, change and name the corrected version (`CORRECTED_VERSION_DRAFT.md`).
- *Update 2026-12-26:* the Review Board run of 2026-12-23 now has an audit package and a ledger entry
  (`docs/review-board/PROVENANCE.md`, "2026-12-24 - tonic_first"). Its findings remain advisory (ADR-019).
- Not authorised: app fix, public benchmark download, more Abhogi data.
