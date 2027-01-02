# Swarag — Known Bugs & Issues

## Active Bugs

### BUG-002: OOD Sink (was Shankarabharanam, now Thodi)
- **Status**: PARTIALLY RESOLVED — shifted from Shankarabharanam to Thodi
- **Status note 2027-01-01**: On v1.4.0/v1.5.0 the sink differs again; with a clip's raga removed, v1.5.0 names a wrong raga on 39 of 69 (`docs/research/TONIC/ROBUSTNESS_CHECKS.md` C).
- **Found**: 2026-02-15 (test_recognize_fix.py run)
- **Updated**: 2026-03-10 (Phase 2 analysis)
- **Description**:
  Originally: untrained ragas misclassified as Shankarabharanam.
  After expanding to 6 ragas: OOD test files (Hamsadwani, Mohanam) now
  correctly return UNKNOWN. The OOD false positive issue is FIXED.
  However, cross-raga leakage now goes to Thodi (10/18 seed wrongs).
- **Impact**: OOD false positives fixed. Intra-trained leakage remains.
- **Evidence (Phase 2)**:
  - Hamsadwani -> UNKNOWN (margin 0.000672) CORRECT
  - Mohanam -> UNKNOWN (margin 0.000254) CORRECT
  - But 10/18 seed misclassifications go to Thodi
- **Root Cause**: Thodi has concentrated PCD on Sa/Ni/Ma (universal swaras),
  giving it high dot-product with many other ragas' audio.
- **Fix Applied**: Expanded to 6 ragas (eliminated Shankarabharanam sink),
  boosted Thodi to 10 clips, excluded 2 outlier clips.
- **Remaining**: See BUG-008 for Thodi sink details.

### BUG-003: Score Compression Between Sibling Ragas
- **Status**: IMPROVED — margins 1.6-5x better after Phase 1-2 fixes
- **Status note 2027-01-01**: Margins are still thin: 32 of 69 UNKNOWN on v1.5.0.
- **Found**: 2026-02-15 (test_recognize_fix.py run)
- **Updated**: 2026-03-10 (Phase 2 ALPHA fix)
- **Description**:
  Sibling ragas (sharing most swaras) have very small margins.
  Originally Kalyani margin was 0.000227. After Phase 2 fixes:
  Kalyani margin is now 0.006558-0.008833 (HIGH confidence).
- **Impact**: Largely resolved for Kalyani. Bhairavi still shows
  compression vs Thodi (margin 0.002-0.004).
- **Fixes Applied**:
  1. Genericness removed (scores shifted positive) — BUG-004
  2. Escalation disabled (preserved first-pass margin) — BUG-007
  3. Thresholds recalibrated (0.003/0.001) — BUG-006
  4. ALPHA fixed (0.5→0.01, dyads now contribute) — Phase 2
  5. Training data expanded (6→53 clips, 6 ragas)
- **Remaining**: Bhairavi/Thodi separation needs improvement.

### BUG-004: Genericness Penalty Does Not Affect Ranking
- **Status**: RESOLVED (2026-03-09)
- **Found**: 2026-02-16 (architectural audit)
- **Fix**: Set GENERICNESS_WEIGHT = 0.0 in recognize_raga_v12.py.
  Penalty was mathematically inert (same value subtracted from all scores).
  Removal shifts scores from negative to positive, no ranking change.
- **Verified**: sandbox_phase1_fast.py confirms margins unchanged.

### BUG-005: ESCALATION_MARGIN Defined But Never Used
- **Status**: RESOLVED (2026-03-09)
- **Found**: 2026-02-16 (architectural audit)
- **Fix**: Escalation path disabled entirely. Replaced with simple
  two-tier confidence: HIGH (margin >= 0.003), MODERATE (>= 0.001).
  ESCALATION_MARGIN constant removed along with escalation logic.

### BUG-006: Margin Thresholds Miscalibrated for Actual Score Range
- **Status**: RESOLVED (2026-03-09)
- **Found**: 2026-02-16 (architectural audit)
- **Fix**: Recalibrated thresholds based on empirical score distributions:
  - MARGIN_STRICT: 0.05 -> 0.003 (HIGH confidence)
  - MIN_MARGIN_FINAL: 0.01 -> 0.001 (MODERATE confidence)
  Now 27/53 clips reach HIGH, 2 reach MODERATE (was 0 before).

### BUG-007: Escalation Path Crushes Kalyani Margin
- **Status**: RESOLVED (2026-03-09)
- **Found**: 2026-02-16 (test_dyad_weights.py)
- **Fix**: Escalation path disabled entirely. Confidence tier changed
  from ESCALATED to MODERATE. First-pass margin (0.6/0.4) is now final.
  Kalyani margin improved from 0.000227 (escalated) to 0.008833 (HIGH).

### BUG-008: Thodi Sink (Cross-Raga Leakage)
- **Status**: RESOLVED (Phase 3+4+5: IDF x Variance + 72 bins + MIN_CLIPS guardrail) (Phase 3+4: IDF x Variance + 72 bins)
- **Found**: 2026-03-10 (sandbox_phase1_fast.py / sandbox_phase2_alpha.py)
- **Description**:
  Thodi model attracts many non-Thodi clips. 10/18 seed misclassifications
  go to Thodi. Thodi has concentrated PCD on bins 0, 35, 14, 21, 20
  (Sa, Ni, Ma, Da, Pa) — universal strong swaras that appear in most ragas.
- **Impact**: 34% of seed clips are WRONG, most leaking to Thodi.
- **Evidence**:
  - Thodi self: 10/10 correct (9 HIGH, 1 UNKNOWN) — excellent
  - But Kalyani->Thodi (5 clips), Shankarabharanam->Thodi (3),
    Bhairavi->Thodi (3), Kamboji->Thodi (1) leaking
- **Root Cause**: PCD overlap on universal swaras (Sa, Pa, Ma).
  Thodi's distinctive features (Ri1, Ga2, Da1 gamakas) are better
  captured by dyads than PCD.
- **Mitigation Applied**:
  1. Excluded 2 outlier clips (Munnu Ravana, Koluvamaregatha)
  2. Added 5 new Thodi clips from external sources
  3. Fixed ALPHA (0.5->0.01) to make dyads discriminative
- **Production Evidence (2026-03-11)**:
  Seed: 14/15 total wrongs go to Thodi. Blind test: 4/6 OOD false positives -> Thodi.
  Mix audio (with instruments) makes it worse -- instrument noise boosts Thodi PCD match.
- **Remaining**: Dyads improved discrimination ratio to 2.03x for Thodi
  but leakage persists. Needs: more Kamboji/Bhairavi data,
  Phase 3 OOD hybrid detection (top_score - mean_score metric),
  and mandatory vocal isolation for inference.

### BUG-009: Mix Audio Causes OOD False Positives
- **Status**: OPEN -- design limitation
- **Found**: 2026-03-11 (blind test with archive.zip mix audio)
- **Description**:
  OOD rejection works correctly on vocal-isolated audio (2/2 original tests -> UNKNOWN)
  but fails on full mix recordings with instruments (6/6 new OOD tests -> FALSE POSITIVE).
  Violin, mridangam, and tambura add pitch content that inflates dot-product scores,
  pushing margins above the UNKNOWN threshold.
- **Impact**: System is unreliable on non-vocal-isolated audio.
- **Evidence**:
  - Vocal-only OOD: 2/2 correctly rejected (Hamsadwani, Mohanam alapana)
  - Mix OOD: 0/6 rejected (Behag, Kamas, Saveri, Sahana, Hindolam, Hamsadhvani)
  - Mix OOD margins: 0.0016-0.0140 (all above 0.001 MODERATE threshold)
- **Root Cause**: pYIN extracts pitches from ALL sources (vocal + violin + mridangam).
  Instrument pitches inflate the PCD, making scores artificially high and margins wide.
- **Potential Fixes**:
  1. Mandatory Demucs vocal isolation before recognition (recommended)
  2. Add instrument-contamination detection (energy in non-vocal bands)
  3. Raise margin thresholds for mix audio (separate threshold set)
  4. Train on mix audio too (but degrades model quality)

---


### BUG-011: Thin-Data Ragas Poison Model (Saveri/Abhogi Sink)
- **Status**: RESOLVED (2026-03-20)
- **Found**: 2026-03-20 (sandbox_loo_9ragas.py)
- **Description**:
  When ragas with <5 training clips (Abhogi=2, Madhyamavati=2, Saveri=3)
  are included in aggregation, they become attractors (sinks) that absorb
  wrongs from other ragas. Saveri absorbed 12/21 wrongs, Abhogi absorbed 5/21.
  LOO accuracy dropped from 72.0% (6 ragas) to 41.7% (9 ragas).
- **Root Cause**: Thin-data raga models are unstable -- their mean PCD/dyads
  are dominated by 1-2 clips and do not represent the raga reliably.
  IDF weighting amplifies their distinctive bins, making them "attractive"
  to other ragas' clips.
- **Fix**: Added MIN_CLIPS_PER_RAGA=5 guardrail to aggregate_all_v12.py.
  Ragas below threshold are excluded from aggregation with a warning.
  Features are kept (not deleted) so they can be activated when more data arrives.
- **Evidence**:
  - 9-raga LOO: 41.7% (15c/21w/32u). Saveri=12 wrongs, Abhogi=5 wrongs.
  - 6-raga LOO: 72.0% (18c/7w/36u). No sink ragas.
- **Verified**: Re-aggregation with guardrail excludes 3 ragas, accuracy restored.

### BUG-012: Duplicate Features Inflate Clip Counts
- **Status**: RESOLVED (2026-03-20)
- **Found**: 2026-03-20 (feature audit)
- **Description**:
  13 feature files had duplicates (same audio processed twice with different
  timestamps). Inflated total from 68 unique to 81. Some ragas appeared to
  have more data than they actually did.
- **Fix**: Identified duplicates by matching raga + source filename prefix.
  Moved 13 duplicates to features_v12/excluded/. Also removed 25 .dup files
  left by previous cleanup attempts.
- **Evidence**: 81 features -> 68 unique after dedup.


### BUG-013: Harikambhoji Contamination in Kamboji Training Data
- **Status**: RESOLVED (2026-03-21)
- **Found**: 2026-03-21 (Saraga metadata cross-reference)
- **Description**: 3/6 Kamboji clips were actually Harikambhoji (parent melakarta).
- **Fix**: Moved to excluded/. Kamboji dropped below guardrail (3 clips remain).
- **Impact**: Overall LOO dropped 72% to 58.8% (honest baseline).

### BUG-015: Abhogi 33% LOO — Structural Janya Absorption
- **Status**: OPEN — architectural limitation
- **Status note 2027-01-01**: The "subset of Kalyani" cause is wrong (L-046 correction). With correct Sa, v1.5.0 names all 7 Abhogi clips correctly in leave-one-out.
- **Found**: 2026-03-31 (sandbox_loo_9ragas.py, _sandbox_override_7raga.py)
- **Updated**: 2026-07-11 (energy-ratio sandbox tested and rejected)
- **Description**:
  Abhogi (S R2 G2 M2 D2) gets absorbed by parent Kalyani (S R2 G2 M2 P D2 N3).
  33% LOO decided accuracy on the v1.3.2 canonical baseline (1c/2w/4u).
  All wrongs go to Kalyani.
- **Approaches Tried & Failed**:
  1. Per-raga weight overrides at 0.6/0.4, 0.5/0.5, 0.4/0.6 — all 0% (L-044)
  2. Data-driven absent-swara penalty (median threshold) — self-harm on 5/7 clips
  3. Musicological absent-swara penalty (known swara bin ranges) — gamakas leak
     Pa/Ni energy into Abhogi clips (5-19%), binary detection fails (L-046)
  4. Quantitative Pa/N3 energy-ratio comparison (`sandbox_abhogi_ratio.py`) —
     Phase 1 diagnostic showed weak separation (Abhogi Pa mean=0.0987 vs
     Kalyani Pa mean=0.0999, ratio=1.01x — essentially no signal). Phase 2
     LOO sweep confirmed it: Abhogi score was IDENTICAL (C=1/W=2/U=4, 33%)
     at every tested ratio_weight from 0.05 to 0.4. The script's own
     topline "+1.0% improvement" at ratio_weight=0.05 came entirely from
     Bhairavi/Thodi movement plus a Mohanam regression (100%->50%,
     1 new wrong) — none of it touched Abhogi. See L-047, L-048.
- **Root Cause**: Gamaka spillover makes Pa and Ni PRESENT in Abhogi clips at
  significant energy levels (6-19%). PCD dot-product cannot distinguish
  "has Pa from gamakas" vs "has Pa as a raga swara". The energy-ratio
  approach was a more precise way of asking the same question the PCD
  dot-product already asks, so it inherited the same blind spot — Abhogi
  and Kalyani's Pa/N3 distributions genuinely overlap at the model level,
  not just at the detection-threshold level.
- **Remaining Approaches**:
  - Phrase n-gram detection (M2-D2-M2 vs Pa-D2-N3) — NEXT candidate
  - Contour templates
- **Impact**: Abhogi unusable at 33%. Blocks janya raga expansion.

### BUG-014: extract_new_clips.py Skips Saveri Varnams (Substring Match Bug)
- **Status**: RESOLVED (2026-03-31)
- **Found**: 2026-03-21 (feature extraction monitoring)
- **Description**:
  extract_new_clips.py appeared to skip Saveri varnams during initial monitoring.
  The extraction actually completed successfully after the monitoring ended.
  All 5 Saveri varnams (223598-223602) were extracted with valid features.
- **Resolution**: Not a bug -- extraction was still in progress when observed.
  The substring matching concern remains valid but did not cause a skip.
- **Impact**: No impact. All features extracted correctly.

## Resolved Bugs

### BUG-018: sandbox_abhogi_ratio.py LOO Leaked Held-Out Clip's Dyads
- **Status**: RESOLVED (2026-07-11)
- **Found**: 2026-07-11 (baseline mismatch: this script reported 68.3%
  against `sandbox_loo_v131_canonical.py`'s 64.1% on identical config)
- **Description**:
  `run_loo()` correctly rebuilt `mean_pcd` per fold, excluding the held-out
  clip. It did NOT rebuild `mean_up`/`mean_down` — those were pulled
  directly from the full aggregated model, which still included the
  held-out clip's own dyad contribution (20% of the score, DYAD_WEIGHT).
- **Root Cause**: `load_features()` only ever loaded per-clip PCD, never
  per-clip dyads, so `run_loo()` had no per-clip dyad data available to
  exclude from — it fell back to the leaky global model out of necessity,
  not by explicit design choice.
- **Fix**: `load_features()` now computes and stores per-clip `(up, down)`
  dyads at load time via `compute_directional_dyads()`. `run_loo()` now
  builds `mean_up`/`mean_down` from the same per-fold `remaining` list
  used for `mean_pcd`.
- **Verified**: Post-fix baseline exactly matched canonical: C=25/W=14/U=31,
  64.1% -- bit-for-bit identical to `sandbox_loo_v131_canonical.py`.
- **Lessons**: L-049, L-050.

### BUG-016: recognize_raga_v12.py Corrupted by Prepended Duplicate Block
- **Status**: RESOLVED (2026-06-24)
- **Found**: 2026-06-24 (session handoff review, git diff)
- **Description**:
  A prior session prepended ~120 lines of minified duplicate code to the top of
  `recognize_raga_v12.py`. This created 5 critical defects simultaneously:
  1. Smashed imports on line 4: `import librosaimport os` (syntax error risk)
  2. `PER_RAGA_WEIGHTS = {}` in the prepended block overrode Bhairavi's (0.5,0.5)
     override — disabling the v1.3.1 per-raga weight correction
  3. Duplicate function definitions (Python used the corrupted minified versions)
  4. JS-style `// ...` comments injected mid-function in `_score_models()`
     (would cause SyntaxError at runtime)
  5. Silent error swallowing in minified `recognize_raga()` — violated L-001
- **Root Cause**: Unsafe edit tool usage in a prior session that prepended instead
  of replacing. No post-edit syntax check was run.
- **Fix**: Identified clean/corrupted boundary via full file read + git diff.
  Stripped the 120-line corrupted block and the injected junk lines from
  `_score_models()` using targeted multi_edit. Verified with:
  - `py_compile` — SYNTAX OK
  - Module import constants check — all match architecture.md
  - `git diff` — empty (byte-identical to commit 9548e92)
- **Verified**: batch_evaluate_random.py run confirmed correct behaviour:
  OOD rejection working, trained raga HIGH confidence margins stable.
- **Lessons**: L-047, L-048

### BUG-017: Same Corruption Pattern Recurred Twice More Despite L-047
- **Status**: RESOLVED (2026-07-11), but see Impact -- the class of bug is
  not actually closed, only its 3 known instances are.
- **Found**: 2026-07-10 (docs/ARCHITECTURE.md), 2026-07-11 (two live scripts)
- **Description**:
  The exact failure mode from BUG-016 (2026-06-24) — an editor/tool
  prepending or duplicating content instead of cleanly replacing it —
  recurred in two more places, despite L-047 already documenting the rule:
  1. `docs/ARCHITECTURE.md`: found with a literal editor placeholder
     (`// ... existing code ...`) committed at the top of the file,
     wrapping a third, never-referenced fabricated LOO table (72.3%).
  2. `scripts/confusion_matrix_audit.py`: hardcoded the retired Bhairavi
     override as its own "canonical" default one commit after
     `recognize_raga_v12.py` retired it — same class as BUG-016 point 2
     (a stale/duplicate constant silently overriding the real one), though
     via a different mechanism (never-synced duplicate constant block,
     not a literal prepend).
- **Root Cause**: L-047's rule ("verify with py_compile + git diff after
  any edit to a production script") was never made into an automated,
  enforced check — it depended on a human or AI session remembering to
  run it. Across 3 separate sessions (06-24, 07-10, 07-11), it wasn't.
- **Fix**: All 3 instances manually found and fixed (see this session's
  audit patch). `confusion_matrix_audit.py` and `sandbox_abhogi_ratio.py`
  were also structurally streamlined to import shared constants from
  `recognize_raga_v12.py` instead of duplicating them, which closes the
  specific "duplicate constant drifts stale" sub-pattern for those two
  files permanently (see L-002).
- **Impact**: The general "editor tool corrupts a file via prepend/
  duplication" pattern is NOT structurally prevented by anything that
  runs automatically (no pre-commit hook exists) — it is only detected
  after the fact, 3 times now. Mitigation implemented this session:
  workflow.md Section 2 (Ending a Session) now has a MANDATORY step 0
  requiring `py_compile` + placeholder-marker grep + duplicate-def check
  on every touched `.py` file before any other end-of-session step. This
  still relies on the step being followed, not an actual git hook — a
  real pre-commit hook remains the stronger fix and is not yet built.

### BUG-019: Five Thodi Clips Were Extracted by a Different Pipeline (No Stability Gate) Under the Same Feature Version
- **Status**: OPEN (recorded 2026-12-20; nothing fixed, no feature or baseline changed)
- **Status note 2027-01-01**: The diagnostic has been run (below); the line further down saying "not authorised, not run" is the earlier state. v1.4.0 gates all clips the same way.
- **Found**: 2026-12-20, extraction-reproducibility test (`scripts/sandbox_q004_extraction_reproducibility.py`,
  commit `e587af1`; results `run_20261220_230018_q004_extraction_repro`, gitignored).
- **Description**: Re-extracting all 70 clips with the production extractor
  (`extract_pitch_batch_v12.py`, Python 3.14.7, librosa 0.11.0) reproduced 64 stored
  feature files byte for byte. Five Thodi clips (`05-Koluvamaregada-MalladiBros`,
  `19b_FILLER_gajavadana_thodi_krithi-ssi-c09`, `MS Subbulakshmi-Dasharathi Ni Runamu-...`,
  `kamalambike`, `nI-vantidaivamu-HydBros`) match on `f0`, `voiced_flag` and `sa_hz`
  but not on `cents_gated` / `gating_ratio`. Their stored `window_size`,
  `drift_threshold` and `voiced_ratio_threshold` are 0. The committed script
  `scripts/extract_new_thodi.py` writes exactly that: cents of **all** voiced frames
  with no stability gate, and `gating_ratio = voiced / frames`. Gated-frame counts,
  stored vs production: 13347 vs 9994, 9669 vs 7432, 11615 vs 8697, 13519 vs 9308,
  9947 vs 7263. All five carry `feature_version` v1.2, the same stamp as the gated files.
- **Effect (not measured)**: 5 of the 70 canonical clips, and 5 of the 11 Thodi clips,
  enter the canonical LOO with ungated cents, so their PCD and dyads differ from what
  production extraction gives. Whether this changes 25/14/31 was **not computed**.
- **Cause**: a second extractor with the same version stamp. Why it was written that
  way is not established.
- **Not done**: no file moved or regenerated. A counterfactual (canonical LOO with
  production-gated features for these five) is drafted as a pre-registration,
  `docs/research/BUG-019/PRE_REGISTRATION.md` (2026-12-20, **not authorised, not run**).
- **Update 2026-12-23**: the five clips are gated in the separate 69-clip version
  (`docs/research/DATASET-NEXT/PRE_REGISTRATION.md` s.14). Still OPEN for the frozen v1.3.2 cache.
- **Diagnostic executed 2026-12-20** (`docs/research/BUG-019/PRE_REGISTRATION.md`, approved as
  written; script `scripts/sandbox_bug019_ungated_thodi.py`, commit `75b7e49`; results `run_20261220_234344_bug019`,
  gitignored; all controls passed). D0 = stored cache, D1 = same 70 with the five Thodi clips
  swapped in memory for the production-gated re-extractions.
  - **Observed:** D0 25/14/31 (control reproduced; Bhairavi 1/6/4); **D1 25/13/32**; argmax top-1
    40 vs 39 of 70. Per raga D0 to D1: Bhairavi 1/6/4 to 1/5/5, Kalyani 6/2/6 to 7/2/5, Thodi
    5/2/4 to 4/2/5, the rest unchanged. Paired: 2 UNKNOWN to correct, 2 correct to UNKNOWN,
    1 wrong to UNKNOWN; no correct-to-wrong or wrong-to-correct. Five clips change outcome
    (two Kalyani varnam/clean clips, `Sanjay Subrahmanyan - Sri Raghuvara Sugunaalaya`,
    `Thappi Bratikipova`); **none of them is one of the five swapped clips**, whose own
    outcomes are unchanged. Every flipped clip's margin crosses the 0.001 `MIN_MARGIN_FINAL`
    boundary (for example 0.00101 to 0.00098).
  - **Pre-registered label: Indeterminate** (change in correct 0, in wrong -1; Benign needs no
    clip to change; Material needs |change| >= 3). The label is a sensitivity label, not an
    accuracy verdict. Five clips (7%) changing is more than the table's informal "one or two
    clips"; the rule as written is applied and not re-labelled.
  - **Interpretation (not a diagnosis):** the five ungated clips move the totals by one clip, but
    the UNKNOWN calls near the 0.001 boundary are fragile to a small change in the Thodi model
    and the IDF x Variance weights. This does not say which featurisation is better and must not
    be used to choose one.
  - **Not done:** nothing in the cache or baseline changed; the five are not corrected. The fix
    belongs to the next dataset version (a decision for the researcher).
- **Lessons**: L-058.

### BUG-020: The Tonic Estimator Often Picks Pa (or Another Strong Note) as Sa
- **Status**: OPEN (recorded 2026-12-24; nothing fixed, no feature or baseline changed)
- **Status note 2027-01-01**: Corrected in dataset v1.4.0 (2026-12-26). Still open in v1.3.2 and for new audio, where the singer supplies Sa.
- **Where**: `scripts/utils.py` and `choose_best_tonic()` in `extract_pitch_batch_v12.py`. It returns
  the most-sung of a few histogram peaks. Nothing in it looks for Sa as such.
- **Observed** (`scripts/sandbox_tonic_evidence.py`): 44 of the 69 clips have an outside Sa value
  (26 Saraga `.ctonic.txt`, automatic; 18 varnam yaml, one per performer). Ours is within 50 cents
  on 18 and differs on 26: Abhogi 4 of 7, Bhairavi 4 of 5, Kalyani 3 of 8, Mohanam 7 of 8,
  Saveri 6 of 8, Shankarabharanam 2 of 3, Thodi 0 of 5.
- **Which one is right**: scored against the labelled raga's standard scale (labels only, no
  recogniser output), the outside Sa fits better on all 26 and is the best of 12 rotations on 24.
  Median fit 0.59 against 0.13 for ours (0 is chance, 1 is every frame).
- **Not measured**: the effect on accuracy. It may go either way. The other 25 clips are unchecked.
- **Update 2026-12-24**: the other 25 were measured from the drone; 24 settled, 17 of the 25 differ from ours
  (`docs/research/TONIC/DRONE_METHOD.md`). In a pre-registered in-memory test, correct Sa raised right raga
  first from 38 to 47 of 68 and moved 23/15/30 to 35/6/27 (`docs/research/TONIC/PRE_REGISTRATION.md` s.7).
  2026-12-26: all 69 clips have a settled Sa; repeated on 69, 25/12/32 to 33/6/30 (s.8).
  Corrected in dataset v1.4.0 (built the same day), not in v1.3.2, its caches or the recogniser: still OPEN there.
  Still OPEN: nothing in production or the caches has changed.
- **Update 2026-12-26**: the home-beta recogniser takes Sa from the singer (`docs/research/TONIC/BETA.md`);
  production still estimates it.
- **Tracking**: `docs/research/TONIC/ACTION_BOARD.md`. **Lessons**: L-059.

### BUG-021: The Stability Gate Keeps Silence as Sa and Drops Steady Notes Around Sa
- **Status**: OPEN (recorded 2026-12-24; nothing fixed)
- **Status note 2027-01-01**: Repaired gate used in v1.4.0 and the home beta. Still open in v1.3.2.
- **Where**: `apply_pitch_stability_gate()` in `extract_pitch_batch_v12.py`.
- **Cause (code)**: unvoiced frames are initialised to 0 cents, which is Sa, and a window passes with
  up to 40% of them; drift is averaged on cents folded at 1200, so a steady note crossing Sa looks
  like a large drift.
- **Observed**, on exact replicas of all 69 stored arrays: unvoiced frames are 3.4% of kept frames
  (median 3.0%, max 10.7%); steady voiced frames lost only to the folding equal 8.6% of kept frames
  (median 8.2%, max 20.9%).
- **Not measured**: the effect on accuracy. Because the gate depends on Sa, a changed Sa needs
  re-gating from `f0`; rotating `cents_gated` is not equivalent.

### BUG-022: recognize_raga() Skips the Stability Gate Its Models Were Built With
- **Status**: OPEN (recorded 2026-12-24; fix not authorised)
- **Where**: `recognize_raga_v12.py` uses every voiced frame; `aggregate_all_v12.py` builds models
  from `cents_gated`. Leave-one-out uses gated input on both sides, so it does not measure what the
  recogniser does with a new file.
- **Observed** (69-clip version, same gated models): gated input 25/12/32, right raga first 39;
  ungated input 23/16/30, right raga first 38.
- **Not established**: which side should change. Copying the present gate would copy BUG-021.
- **Update 2026-12-26**: `beta_recognize.py` (home testing only) applies the repaired gate and takes Sa from
  the singer (`docs/research/TONIC/BETA.md`). `recognize_raga_v12.py` is unchanged; still OPEN.

### BUG-023: The Batch Timeout Does Not Stop a Hung File
- **Status**: OPEN (recorded 2026-12-24; established by reading the code, not by hanging a file)
- **Where**: `batch_evaluate.py`. `future.result(timeout=...)` sits inside
  `with ThreadPoolExecutor(...)`, whose exit waits for the worker, so the batch still blocks.
  L-039's stated impact does not hold as implemented. A process that can be killed would be needed.

### BUG-001: Missing Constants in recognize_raga_v12.py
- **Resolved**: 2026-02-16
- **Fix**: Added MIN_STABLE_FRAMES=5, ALPHA=0.5, EPS=1e-8 to CONFIG.
  Also added error logging to except block (traceback.print_exc).
- **Verified**: Production import test + sandbox test pass.


### BUG-010: Hubness Correction Parked (Premature at 6 Ragas)
- **Status**: PARKED -- revisit when raga count >= 15
- **Found**: 2026-03-12 (sandbox_hubness.py, multi-agent analysis)
- **Trigger**: When raga count reaches 15+, re-run sandbox_hubness.py LOO test
- **Description**:
  Centered hubness correction (score = raw - avg_sim + global_mean)
  eliminates Thodi sink entirely (0/8 wrongs to Thodi) and improves weak
  ragas (Bhairavi +8%, Shankarabharanam +6%, Kamboji +50%), but drops
  overall LOO accuracy from 78.6% to 74.2% due to 2 new wrongs from
  small-sample instability.
- **Why parked (not rejected)**:
  Multi-agent analysis (5 experts unanimous):
  - Architecturally correct -- penalizes hub ragas (Thodi bias +0.000783)
  - Bias values too small at 6 ragas (+-0.0003-0.0008 vs noise floor)
  - New wrongs are small-sample artifacts (Kamboji has only 3 clips)
  - At 15+ ragas, bias spread will be >= 0.002 -> correction becomes reliable
  - Correction is below pYIN pitch extraction noise floor at 72 bins
- **Sandbox reference**: scripts/sandbox_hubness.py (full LOO test)
- **Evidence**:
  Hubness diagnostic: Thodi=HUB (+0.000783), Kalyani=HUB (+0.000359),
  Shankarabharanam=ok, Bhairavi=ok, Kamboji=low, Mohanam=low.
  LOO 72-bin: No hubness=78.6% (22c/6w/25u), +Hubness=74.2% (23c/8w/22u).
  Thodi sink: 1/6 -> 0/8. But +2 new wrongs (Bhairavi->Kamboji, Kamboji->Mohanam).

### BUG-024: Histogram Bins Do Not Fit the Pitch Tracker's Steps
- **Date**: 2026-12-26 | **Status**: OPEN (fix accepted as v1.5.0, ADR-023; no models built)
- **Status note 2027-01-01**: v1.5.0 models built 2027-01-01 (`scripts/v150_models.py`, local). Not used by the app or the home beta.
- **Where**: `aggregate_all_v12.py` (72 bins of 16.67 cents) with `librosa.pyin` output on a 10-cent grid; also the dyads.
- **What happens**: a bin holds one or two pitch steps depending on Sa, so equal singing gives unequal counts, and an
  inaudible Sa shift of a few cents changes about 15 of 69 outcomes.
- **Affects**: every stored PCD and dyad, v1.3.2 included. The size of the effect was measured on v1.4.0 only.
- **Evidence**: `docs/research/TONIC/FRAGILITY_TEST.md`. **Fix**: tested the same day (`docs/research/TONIC/BINS_TEST.md`):
  spreading frames over their step (arm S72) is steadier, confirmed on 62 unseen recordings (`docs/research/TONIC/UNSEEN_TEST.md`).
  Accepted 2026-12-29 as v1.5.0 (ADR-023), no models built; production unchanged.

### BUG-025: Up and Down Are Decided After Folding Octaves
- **Date**: 2027-01-01 | **Status**: CLOSED for v1.5.0, BC and TDMS (researcher, 2027-01-02; no feature changed). **Unverified** for the older v1.3.2 / v1.4 path, which the home beta uses
- **What**: note pairs are sorted into "up" and "down" from cents folded into one octave, so a step from 1190 to 1200 cents (stored as 0) counts as down.
- **Measured** on the 69 v1.4.0 clips with v1.5.0 features, against the unfolded pitch: 3,707 of 11,947 pairs (31%) have the wrong direction, and 2,043 of 4,045 pairs around Sa (51%). One-off check, no script kept.
- **Where**: `scripts/s72_features.py` and, by reading, `compute_directional_dyads` in `scripts/recognize_raga_v12.py`.
- **Effect on accuracy**: not established. The pair part is 20% of the score and changes little.
- **Measured 2027-01-02** (`scripts/sandbox_q003_saveri_bug025.py bug025`; the count 3,707 of 11,947 came back). With directions from the real pitch, v1.5.0 puts the right raga first exactly as often (48 of 69, 46 of 62, 21 of 25); its first raga changes on 5 of the 156, its named answers from 33/4/32 to 34/4/31, unchanged, and from 16/0/9 to 15/0/10.
  BC: no first raga changes. TDMS does not use these pairs at all. **Not tested:** the older v1.3.2 / v1.4 path, which the home beta uses. *Recommendation:* close for v1.5.0, BC and TDMS; if v1.5.0's features are ever remade, use the real pitch. Closing is the researcher's decision.
- **Closed 2027-01-02** by the researcher for those three, on the measurement above.
