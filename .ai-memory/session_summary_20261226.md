# Session handoff -- 2026-12-26 (dataset v1.4.0 built; first test on unseen recordings)

> **HISTORICAL DOCUMENT -- DO NOT USE AS CURRENT STATE.** Newer handoff: `session_summary_20261228.md`.

> **Handoff, not a source of truth.** It links to state and copies none. If it
> disagrees with `PROJECT_STATUS.md`, `PROJECT_STATUS.md` wins (CLAUDE.md §4a).
> When a newer `session_summary_*.md` exists, this one is historical.

## Read first, in this order
1. `CLAUDE.md`, then `PROJECT_STATUS.md` (Known Limitations, Priority Plan).
2. `docs/research/TONIC/ACTION_BOARD.md`: every open correction and its status.
3. `docs/research/TONIC/PRE_REGISTRATION.md` s.7 (68 clips) and s.8 (69 clips),
   `DRONE_METHOD.md` s.5-6 (ear method and result), `CORRECTED_VERSION_DRAFT.md`.
4. `docs/research/TONIC/FRAGILITY_TEST.md`, `BINS_TEST.md`, `UNSEEN_TEST.md`, in that order: why results
   wobble, the fix tested, and the test on 62 unseen recordings.
5. Earlier handoff: `.ai-memory/session_summary_20261224.md`.

## What changed since the previous handoff
- Review Board run of 2026-12-23 archived and entered in `docs/review-board/PROVENANCE.md`.
- The listening page measures a sung Sa and saves by itself; the last clip's Sa is set.
- Sa test repeated on all 69 clips, rules committed first.
- Dataset v1.4.0 approved, built and scored once (`CORRECTED_VERSION_DRAFT.md`); results proved fragile to
  tiny Sa changes (L-060).
- Cause tested: `docs/research/TONIC/FRAGILITY_TEST.md`, BUG-024. Fix tested: `BINS_TEST.md`.
- Public raga dataset downloaded; fix confirmed and models tested on 62 unseen recordings: `docs/research/TONIC/UNSEEN_TEST.md`.
- No production code, frozen cache or baseline changed.

## Start here in the next session
**Proposed, not yet approved:** draft the proposal to adopt the spread histogram (S72). The researcher was asked and has not
answered; ask before starting. If approved, it is a draft only, and it should cover:
- an ADR (it changes ADR-002's histogram), a new feature version in `scripts/feature_constants.py`, and what happens to v1.3.2;
- new UNKNOWN margins, by a rule written first and set on our 69 clips only. **Never tune on the 62** recordings of
  `UNSEEN_TEST.md`: they are no longer unseen;
- that S72 is steadier, not shown to be more accurate.

Other open leads, none authorised: Bhairavi is weak on new recordings too, mostly taken for Abhogi, cause not
established; wrong names for ragas outside our seven are not measured on the new data (34 Carnatic ragas there are unscored).

## Later the same day: home beta (a separate session)
- Researcher authorised a working beta app, home testing first. Step 1 (recogniser) built and checked:
  `docs/research/TONIC/BETA.md`.
- Step 2 (local server, `scripts/beta_server.py`) built the same day; not yet tried from a phone.
- Next, not started: the Android app from the prototype canvas, consent and saving of
  takes. The canvas lives outside the repository (a private Claude artifact).

## Data and environment
- Interpreter and versions: `CLAUDE.md` §9. Outputs: `Tonic results/` (gitignored).
- Public raga dataset: `datasets/raga_recognition_features/features.zip` (gitignored; source and MD5 in
  `UNSEEN_TEST.md` s.1). Nothing from it goes into the repository (ADR-022).
- **Two sessions share this folder.** At 23:52 the app session had uncommitted work: `scripts/beta_recognize.py`,
  `scripts/beta_server.py`, `scripts/sandbox_beta_server_checks.py`. Leave them to it, commit by explicit path, and
  note that test scripts which require a fully clean tree will stop until it commits.
- `archive.zip` on `G:` was not opened; whether it is the same public dataset is not established.
- The drive with the Saraga zip (`G:`) was not connected; outside Sa values were read from the
  drone run's saved output. `sandbox_tonic_test.py` without `--ear` still needs that drive.

## Open, researcher's
- Whether to adopt the steadier histogram (S72): needs an ADR, a new feature version and new margins.
- Whether v1.4.0 should ever replace v1.3.2: needs an ADR and a decision on the UNKNOWN margins.
- Not authorised: app fix, more Abhogi data, any baseline change.
