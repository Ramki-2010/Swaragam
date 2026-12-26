# Session handoff -- 2026-12-26 (Sa set for all 69 clips; dataset v1.4.0 built)

> **Handoff, not a source of truth.** It links to state and copies none. If it
> disagrees with `PROJECT_STATUS.md`, `PROJECT_STATUS.md` wins (CLAUDE.md §4a).
> When a newer `session_summary_*.md` exists, this one is historical.

## Read first, in this order
1. `CLAUDE.md`, then `PROJECT_STATUS.md` (Known Limitations, Priority Plan).
2. `docs/research/TONIC/ACTION_BOARD.md`: every open correction and its status.
3. `docs/research/TONIC/PRE_REGISTRATION.md` s.7 (68 clips) and s.8 (69 clips),
   `DRONE_METHOD.md` s.5-6 (ear method and result), `CORRECTED_VERSION_DRAFT.md`.
4. Earlier handoff: `.ai-memory/session_summary_20261224.md`.

## What changed since the previous handoff
- Review Board run of 2026-12-23 archived and entered in `docs/review-board/PROVENANCE.md`.
- The listening page measures a sung Sa and saves by itself; the last clip's Sa is set.
- Sa test repeated on all 69 clips, rules committed first.
- Dataset v1.4.0 approved, built and scored once (`CORRECTED_VERSION_DRAFT.md`); results proved fragile to
  tiny Sa changes (L-060).
- Cause tested: `docs/research/TONIC/FRAGILITY_TEST.md`, BUG-024. Fix tested: `BINS_TEST.md`.
- Public raga dataset downloaded; fix confirmed and models tested on 62 unseen recordings: `docs/research/TONIC/UNSEEN_TEST.md`.
- No production code, frozen cache or baseline changed.

## Later the same day: home beta
- Researcher authorised a working beta app, home testing first. Step 1 (recogniser) built and checked:
  `docs/research/TONIC/BETA.md`.
- Next, not started: a small local server, the Android app from the prototype canvas, consent and saving of
  takes. The canvas lives outside the repository (a private Claude artifact).

## Data and environment
- Interpreter and versions: `CLAUDE.md` §9. Outputs: `Tonic results/` (gitignored).
- The drive with the Saraga zip (`G:`) was not connected; outside Sa values were read from the
  drone run's saved output. `sandbox_tonic_test.py` without `--ear` still needs that drive.

## Open, researcher's
- Whether to adopt the steadier histogram (S72): needs an ADR, a new feature version and new margins.
- Whether v1.4.0 should ever replace v1.3.2: needs an ADR and a decision on the UNKNOWN margins.
- Not authorised: app fix, more Abhogi data, any baseline change.
