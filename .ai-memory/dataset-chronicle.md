# Swarag — Dataset Chronicle

Mandated by the Vision Bible (Section 12). datasets.md logs *test results*
chronologically; this document logs *dataset composition and scoring
config changes* chronologically — a distinct axis. Generated 2026-07-11.

---

## 2026-02-15 — Project Start
- 3 ragas, small clip counts (exact count: [TBD]).
- Mix of instrument-contaminated and clean audio.

## 2026-03-09 — Vocal Isolation Pass
- Saraga vocal stems (8 tracks) + Demucs separation (16 tracks).
- Result: 6 ragas, 50 clips, all vocal-isolated. MAX_DURATION_SEC=360 added.
- **Source**: L-020, L-021.

## 2026-03-10 — Thodi Outlier Removal + External Expansion
- 2 outlier Thodi clips excluded; 5 new Thodi clips added externally.
- Result: 53 clips, 6 ragas.
- **Source**: L-024.

## 2026-03-20 — Guardrail Introduction + Dedup
- 9-raga attempt collapsed LOO 72.0% -> 41.7% (thin-data sink, BUG-011).
- MIN_CLIPS_PER_RAGA=5 guardrail introduced. 13 duplicate files removed.
- Result: 6 ragas modeled, 61 clips.
- **Source**: L-036, L-037, BUG-011, BUG-012.

## 2026-03-21 — Harikambhoji Contamination Cleanup
- 3/6 Kamboji clips found mislabeled (actually Harikambhoji). Removed.
- Kamboji dropped to 3 clips, below guardrail.
- LOO dropped 72% -> 58.8% as a direct, honest consequence (L-041).
- Result: 5 ragas modeled, 55 clips.
- **Source**: L-040, L-041, BUG-013.

## 2026-03-31 — Abhogi + Saveri Activation
- 5 Abhogi + 5 Saveri varnams (already-downloaded Zenodo zip) extracted,
  pushing both past the guardrail. Fusion weight changed 0.7/0.3 -> 0.8/0.2.
- Result: 7 ragas modeled, 70 clips — this composition has not changed
  since; every subsequent entry below is a scoring-config or documentation
  change on top of the same 70 clips.
- **Source**: L-045.

## 2026-04-01 — Absent-Swara Sandbox (no composition change)
- Sandbox evaluation only, testing absent-swara penalty. Rejected (L-046).
- **Source**: L-046.

## 2026-06-24 — First Baseline Reconciliation Audit (no composition change)
- Documentation audit resolved three competing LOO numbers (64.9%, 67.4%,
  60.5%) — reconciliation later found to be itself unverified (see below).
- **Source**: datasets.md, session_summary_20260624.md.

## 2026-07-10 — Documentation Consistency Pass #1 (no composition change)
- Fixed stale weight line in docs/ARCHITECTURE.md, a Run A arithmetic
  typo, and two stale cross-references. Flagged (not fixed) an internal
  inconsistency in the "canonical" 67.4% Run B table.
- Created first drafts of this chronicle, feature-registry.md, adr.md,
  evaluation-protocol.md. **These were never merged into the repo** — the
  session ended with a patch file that was not applied.
- **Source**: this project's session history.

## 2026-07-11 — Fabrication Discovered; Bhairavi Override Retired
- `sandbox_loo_v131_canonical.py` added as the first script-verified,
  checked-in LOO runner (previously all "canonical" tables were hand-typed).
- Rerun revealed the 67.4% Run B table was fabricated: its per-raga rows
  summed to 34c/13w/23u, not the stated 29c/14w/27u. The real config it
  claimed to describe (Bhairavi 0.5/0.5 override) actually scores 60.5%
  overall, with Bhairavi itself at 0% decided (9 wrongs).
- Bhairavi override retired (ADR-013). All ragas now use uniform 0.8/0.2.
- New canonical: **64.1% decided (25c/14w/31u)**, no composition change —
  this is a scoring-config change only, same 70 clips as 2026-03-31.
- docs/ARCHITECTURE.md found with a corrupted header (editor placeholder
  text `// ... existing code ...` committed literally, wrapping a third,
  never-referenced 72.3% variant of the same retired table). Fixed.
- PROJECT_STATUS.md found fully un-migrated from v1.3.1 language (5 stale
  Bhairavi-override references). Fixed.
- Vision Bible artifacts (this chronicle + 3 others) actually merged this
  time.
- **Source**: commits b1a1ac9, 87902ca, 21da815; this session.

---

## Current State (as of last entry above)

- 7 ragas modeled: Thodi(11), Bhairavi(11), Kalyani(14), Saveri(8),
  Shankarabharanam(9), Mohanam(10), Abhogi(7) — 70 clips total, unchanged
  since 2026-03-31.
- Scoring config (not composition) changed 2026-07-11: no per-raga
  overrides remain; uniform 0.8/0.2 global weight.
- 3 ragas staged below guardrail: Kamboji(3), Madhyamavati(2), Hamsadhvani(1).

## 2026-12-20 -- Brochevarevarura label decision (no composition change)
- The Mohanam-labelled clip `Brochevarevarura` is byte-identical to a Saraga stem
  whose Saraga raga is Kamas; two external pages (Wikipedia, karnatik.com) place
  the kriti in Khamas. Evidence and limits: PROJECT_STATUS (Q-003 row note) and
  `docs/research/Q-004/LICENCE_PREP.md` s.10.
- **Researcher decision 2026-12-20:** keep the clip, **flagged as disputed**, in the
  frozen 70-clip v1.3.2 baseline (canonical figure unchanged); **exclude it in the
  next dataset version**. The next dataset version is a new dataset definition and
  needs its own pre-registration. The expectation that removal avoids Kamas pitch
  content in the Mohanam profile is an inference; it was not measured.
- No clip moved, no accuracy recomputed.

## 2026-12-20 -- Extraction-reproducibility test (no composition change)
- Re-extracting all 70 clips into a new directory reproduced 64 stored feature files byte
  for byte. 5 external Thodi clips were produced by a different, ungated pipeline
  (BUG-019); 1 Abhogi clip's stored feature comes from a Saraga stem, not the seed file now
  beside it. Detail: `docs/research/Q-004/LICENCE_PREP.md` s.12.
- No clip moved, no feature changed, no accuracy recomputed.
- **Later the same day:** the BUG-019 diagnostic (swap in memory only) gave 25/13/32 against 25/14/31,
  label Indeterminate; the cache and the frozen baseline were not changed (`.ai-memory/bugs.md`).

## 2026-12-23 -- Brochevarevarura removal tested in memory (no composition change)
- Effect on the other 69 clips is within the range of removing any other single clip.
  Figures and limits: `docs/research/DATASET-NEXT/PRE_REGISTRATION.md` s.13.
- No clip moved; the frozen v1.3.2 baseline is unchanged.

## 2026-12-23 -- 69-clip next version built (separate; canonical unchanged)
- 70 clips minus `Brochevarevarura`; five Thodi clips re-extracted with the production gate;
  `Nannu Brova Neeku` recorded against its Saraga stem. Scoring unchanged.
- Clip list `docs/benchmark/manifest_next.csv`; figures
  `docs/research/DATASET-NEXT/PRE_REGISTRATION.md` s.14. Placeholder name `next`.
- v1.3.2 (70 clips) remains the canonical baseline; its cache and manifest are untouched.

## 2026-12-24 -- Sa errors, mixes and likely sources recorded (no composition change)
- Sa differs from an outside value on 26 of 44 checkable clips (BUG-020). A corrected dataset
  version is planned; nothing moved and no baseline changed. `docs/research/TONIC/ACTION_BOARD.md`.
- Three clips named `.vocal` are full mixes (`Sanjay Subrahmanyan - Kamakshi`, `Vignesh Ishwar - Amba
  Kamakshi`, `Ashwath Narayanan - Evarura`): `docs/benchmark/manifest_next.csv` shows each
  byte-identical to the Saraga mix file, not a stem.

- Later the same day: Sa settled for 68 of 69 clips and tested in memory; a corrected version is drafted, not
  built (`docs/research/TONIC/CORRECTED_VERSION_DRAFT.md`). No composition or baseline change.
- 2026-12-26: Sa settled for the last clip (`Kalyani_clean_3`, sung by the researcher).
- 2026-12-26: **v1.4.0 built**: the same 69 clips, corrected Sa, repaired gate; `docs/benchmark/manifest_v140.csv`,
  `pcd_results/features_v14/` (local). Figures: `docs/research/TONIC/CORRECTED_VERSION_DRAFT.md`. v1.3.2 stays canonical.

## Known Gaps in This Chronicle

- Exact clip count/composition at 2026-02-15 project start: [TBD].
- Per-clip provenance is in datasets.md's seed table by design, not
  duplicated here — this document tracks *when composition or scoring
  config changed and why*.

## Maintenance Rule

Any change to which clips are in aggregation, OR any change to a scoring
config that a prior canonical accuracy number depended on (weights, ALPHA,
overrides), gets an entry here — even if clip count is unchanged, as the
2026-07-11 entry demonstrates. A scoring-only change can move accuracy by
+3.6pp just as much as a data change can.
