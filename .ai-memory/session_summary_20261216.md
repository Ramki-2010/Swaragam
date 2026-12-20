> **HISTORICAL DOCUMENT -- DO NOT USE AS CURRENT STATE.** Superseded by
> `session_summary_20261220.md`. Content below is preserved unaltered.

# Session handoff — 2026-12-13 to 2026-12-16 (Q-003 Phases 1-D to 1-F, baseline check, Q-004 prep, L-056)

> **Handoff, not a source of truth.** It links to state and copies none. If it
> disagrees with `PROJECT_STATUS.md`, `PROJECT_STATUS.md` wins (CLAUDE.md §4a).
> When a newer `session_summary_*.md` exists, this one is historical.

## Read first, in this order
1. `CLAUDE.md` (rules), then `PROJECT_STATUS.md` (current state, Q-003 and Q-004 rows).
2. `docs/research/Q-003/PHASE_LOG.md` (sections Phase 1-D, 1-E, 1-F) and
   `docs/research/Q-003/RESEARCH_PLAN.md` (pre-registrations).
3. `docs/research/Q-004/LICENCE_PREP.md` (licence facts, open conflict, ADR-022 skeleton).

## What this period did (commits; see `git log 4582e76^..HEAD`)
- Phase 1-D decision recorded, Phase 1-E designed, scripted, run and recorded.
- Python 3.14 baseline re-check (canonical LOO and aggregation); result in the
  PROJECT_STATUS "Verified on 3.14.7" bullet.
- Phase 1-F pre-registered (`7604e00`), scripted (`2408e88`), run, recorded
  (`ae6c35e`): verdict in PHASE_LOG, not repeated here.
- Q-004 licence prep drafted (`79f4666`); no decision, `adr.md` untouched.
- L-056 input checks added to `scripts/sandbox_loo_v131_canonical.py` (`df091b7`).

## Environment and data needed
- Interpreter: `D:\Swaragam\my_virtual_env_swarag\Scripts\python.exe` (CLAUDE.md §9);
  `PYTHONIOENCODING=utf-8`; no `scipy.stats` (blocked, recorded in PROJECT_STATUS).
- Features: `pcd_results/features_v12/` (gitignored). Phase outputs:
  `Q003 Bhairavi Diagnosis results/run_*` (gitignored). Neither is in git.
- Sandbox scripts follow `scripts/sandbox_q003_phase1*.py`; they refuse a dirty tree.

## Open decisions (researcher-owned; nothing here is authorised)
- Any successor Q-003 phase (none authorised; see PHASE_LOG "Decision").
- Q-004: public vs private artifact, commercial use, contacting dataset authors,
  which Saraga licence governs. See LICENCE_PREP section 4.
- Mohanam/kamas label question; BUG-010 reopening; Phase 1-B correction note.
- Add L-056 checks to `scripts/aggregate_all_v12.py` (not done).

## Working conventions the user set
- Update every affected document in the same change; do not ask per document.
- Commit explicit paths; push only when asked; never `--no-verify`.
