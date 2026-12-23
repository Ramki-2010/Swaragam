> **HISTORICAL DOCUMENT -- DO NOT USE AS CURRENT STATE.** Superseded by
> `session_summary_20261223.md`. Content below is preserved unaltered.

# Session handoff -- 2026-12-20 (Q-004 decided; commercial-later design)

> **Handoff, not a source of truth.** It links to state and copies none. If it
> disagrees with `PROJECT_STATUS.md`, `PROJECT_STATUS.md` wins (CLAUDE.md §4a).
> When a newer `session_summary_*.md` exists, this one is historical.

## Read first, in this order
1. `CLAUDE.md`, then `PROJECT_STATUS.md` (Q-003 and Q-004 rows).
2. `adr.md` ADR-022 (decision), then `docs/research/Q-004/LICENCE_PREP.md`
   (facts, sources, section 7 commercial-later design).
3. For the research history: `docs/research/Q-003/PHASE_LOG.md`.
   Earlier handoff: `.ai-memory/session_summary_20261216.md`.

## What changed since the previous handoff
- Q-004 decided as ADR-022: manifest, not data; no third-party audio, features or
  `.npz` in the repo; the 70 clips are research-only. Nothing is being commercialised.
- LICENCE_PREP section 7 records the commercial-later analysis and the two-track
  design (Track 1 research benchmark now; Track 2 commercially cleared dataset,
  future, **not authorised**).
- README ADR range and `docs/index.html` updated; Q-004 row updated.
- Zenodo concept record, Saraga site and Dunya terms read (LICENCE_PREP section 9):
  Saraga licence conflict narrowed, not resolved; Dunya unread (503).
- Built `docs/benchmark/manifest.csv`, `docs/benchmark/README.md`, `benchmark.py` and
  `scripts/build_benchmark_manifest.py` (LICENCE_PREP section 11).
- Extraction-reproducibility test run (LICENCE_PREP s.12): 64 of 70 clips re-extract byte-identical;
  5 external Thodi clips were made by an ungated extractor under the same stamp (BUG-019, L-058);
  `Nannu Brova Neeku.vocal`'s stored feature comes from a Saraga stem. Effect on the baseline NOT computed.
- L-056 input checks added to `scripts/aggregate_all_v12.py` (output byte-identical; empty input exits 1).
- Clip provenance traced and byte-checked against the researcher's own archives
  (`G:\\Swaragam\\Datasets\\Audio`; `scripts/sandbox_q004_provenance_trace.py`; results in
  LICENCE_PREP sections 8 and 10): 25 of 70 clips have no established source or licence.

## Environment and data needed
- Interpreter: `D:\Swaragam\my_virtual_env_swarag\Scripts\python.exe` (CLAUDE.md §9),
  `PYTHONIOENCODING=utf-8`; no `scipy.stats` (blocked; see PROJECT_STATUS).
- Features `pcd_results/features_v12/` and phase outputs `Q003 Bhairavi Diagnosis
  results/` are gitignored and not in git.

## Open decisions and next steps (nothing authorised)
- Q-004 follow-ups (ADR-022 "Consequence"): manifest and `benchmark.py` are built
  (LICENCE_PREP section 11; they do not satisfy ADR-016's clean-clone requirement);
  retry the Dunya terms (site gave 503 on 2026-12-20); a written MTG/UPF position on which Saraga licence governs; qualified legal advice
  before any commercial use; any contact with MTG/UPF.
- `Brochevarevarura`: **decided 2026-12-20** -- stays flagged in the frozen baseline,
  excluded in the next dataset version (PROJECT_STATUS; dataset-chronicle).
- BUG-019 diagnostic RUN (approved as written; `docs/research/BUG-019/PRE_REGISTRATION.md`, script
  `scripts/sandbox_bug019_ungated_thodi.py`): 25/14/31 became 25/13/32, label Indeterminate; five clips
  changed outcome near the 0.001 margin boundary (see `.ai-memory/bugs.md`). Cache and baseline untouched;
  fixing the five clips is for the next dataset version.
- Q-001B-B (Abhogi) data: Vaak's site could not be read; a founder's article says it presents archival
  1950s-60s concerts as YouTube videos (no licence terms stated). A permission request is DRAFTED, not sent (contact: Instagram @vaak_foundation confirmed; no email confirmed)
  (`docs/research/Q-004/VAAK_PERMISSION_REQUEST_DRAFT.md`). Sending it is the researcher's step.
- Origin of the 25 unestablished clips: traced from file tags and the older project copy
  (`G:\\Swaragam\\Project`); LICENCE_PREP s.14 has the evidence and four questions only the researcher can
  answer. Next dataset version: PLAN DRAFTED (`docs/research/DATASET-NEXT/PLAN_DRAFT.md`), not authorised.
- Researcher answered 2026-12-23 (LICENCE_PREP s.14): clean wavs = YouTube; Thodi tags right; `.mp4`
  not remembered. Option A chosen for planning the next dataset version; pre-registration not yet drafted.
- Q-003: no successor phase authorised. Mohanam/kamas label, BUG-010 and the
  Phase 1-B correction note remain the researcher's decisions.
- `scripts/aggregate_all_v12.py` still has no L-056 checks.

## Conventions the user set
- Update every affected document in the same change; do not ask per document.
- Commit explicit paths; push only when asked; never `--no-verify`.
- Do not read `review_board_archive/` (denied by auto-mode rules and ADR-021).
