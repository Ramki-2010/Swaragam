# Swarag -- Project Status

## Current Version
Swarag v1.3.2 (7 Ragas -- Bhairavi 0.5/0.5 override retired, uniform 0.8/0.2 for all ragas)

> **This document is the source of truth for current project state.**
> For where everything else lives and the recommended reading order, see
> [`docs/START_HERE.md`](docs/START_HERE.md). Detailed research reasoning
> belongs in `docs/research/<GATE>/PHASE_LOG.md`, not here.

---

## Mission

Swarag's primary goal is a usable, explainable Carnatic raga recognizer.

Research into representation, temporal reasoning, phrase modelling, gamakas,
and computational music exists to improve that recognizer and deepen
understanding of Carnatic music -- research is a means, not an end. When
priorities compete, recognition takes precedence, unless a research experiment
is the shortest path to removing a recognition bottleneck (e.g. Q-001 gates
every phrase-based accuracy fix).

---

## What Is Stable

- 72-bin PCD + IDF x Variance weighted dot-product scoring
- Directional dyads with ALPHA=0.01 Laplace smoothing
- PCD_WEIGHT=0.8, DYAD_WEIGHT=0.2, applied uniformly to all ragas
  (Bhairavi 0.5/0.5 override tested and retired in v1.3.2 -- see ADR-006/ADR-013)
- MIN_CLIPS_PER_RAGA=5 guardrail
- Vocal isolation mandatory (Saraga stems + Demucs)
- Per-file timeout in batch evaluation (360s)

### Key Constants
| Constant | Value |
|---|---|
| N_BINS | 72 |
| ALPHA | 0.01 |
| PCD_WEIGHT | 0.8 (global) |
| DYAD_WEIGHT | 0.2 (global) |
| PER_RAGA_WEIGHTS | none (retired) |
| MIN_CLIPS_PER_RAGA | 5 |
| MARGIN_STRICT | 0.003 |
| MIN_MARGIN_FINAL | 0.001 |

### Current Accuracy (LOO, 7 ragas, 70 clips, sandbox_loo_v131_canonical.py)

> **This table is the canonical source for every accuracy figure in the
> repository.** Other documents may summarise it but must point here.
> Regenerate it with the named script -- never edit these numbers by hand.
> Known mirrors: `README.md`, `.ai-memory/architecture.md`.

| Raga | Clips | LOO Acc |
|---|---|---|
| Mohanam | 10 | 100% (1c/0w/9u -- decides rarely) |
| Saveri | 8 | 88% |
| Shankarabharanam | 9 | 80% |
| Kalyani | 14 | 75% |
| Thodi | 11 | 71% |
| Abhogi | 7 | 33% |
| Bhairavi | 11 | 14% (override retired -- cause unproven: representation vs data) |
| **Overall** | **70** | **64.1% decided** |

### What Changed from v1.3.1
- Bhairavi 0.5/0.5 per-raga override retired: canonical rerun confirmed
  it was counter-productive (0% decided for Bhairavi, 9 wrongs)
- All ragas now use uniform 0.8/0.2 global weight
- Prior "67.4%" figure retired: found fabricated on audit -- its per-raga
  rows never summed to its own total. Real config it claimed to describe
  (Bhairavi override) actually scores 60.5% overall.
- New canonical: 64.1% decided (25c/14w/31u)

### Runtime Environment
Environment details live in [`CLAUDE.md`](CLAUDE.md) section 9; this is state only.

- Both environments (`my_virtual_env_swarag`, `demucs_env`) run **Python 3.14.7**
  since 2026-10-21 (3.10 reached end of life 2026-10-01). The 3.10 originals are
  retained as `*.RETIRED_PY310_20261021`.
- Verified on 3.14 (samples only, not the full dataset): feature extraction on
  6 files and `recognize_raga` outputs on 6 files were identical to 3.10; a 20 s
  Demucs two-stem separation ran. This checks 3.14 against 3.10, not accuracy.
- ADR-017 cache `--validate` re-run on 3.14 (2026-10-26): 29 clips, 0
  mismatches, maxdiff 0 (record: `docs/validation/`); the rest of the cache is
  unvalidated, as before.
- F15 laptop rebuilt 2026-11-04 (details: CLAUDE.md section 9): both environments
  on **Python 3.14.10**. Checked there: every installed package (44 and 32) has a
  cp314, abi3 or pure-Python wheel; `pip check` clean in both; torch
  2.11.0+cu128 sees the RTX 3060 and runs a GPU matmul; ADR-017 `--validate` on
  2 clips (committed script version): 0 mismatches, maxdiff 0, run not saved
  under `docs/validation/`. Not checked on 3.14.10: the other 27 clips, Demucs
  separation, aggregation, batch evaluation.
- **Uncommitted working-tree change (F15 clone only; the AR_1309 clone's tree was
  clean on 2026-11-15):** `scripts/sandbox_q001a_representation_sufficiency.py`
  (edited 2026-11-01) did not compile (`IndentationError`, line 227: a de-indented
  block in `run()`). Repaired 2026-11-04 by re-indenting that block only; the
  repaired file behaves like the committed version (`results_dir` renamed
  `RESULTS_DIR`, one comment added). Not committed. The broken copy is kept
  outside the repo (`C:\restore_tools\wip_backup\`).
- **scipy.stats cannot be imported on the AR_1309 clone (3.14.7)**: Windows
  Application Control blocks a scipy DLL. Observed 2026-10-28 (`_min_spanning_tree`,
  recorded in the Q-003 phase log) and again 2026-11-15 (`_matfuncs_expm`; the
  earlier DLL then loaded). The blocked file differs between observations, so
  which scipy modules are affected is **not established**; scripts that need
  `scipy.stats` fail there (`sandbox_q003_dhaivatam_mass.py` implements its own
  Mann-Whitney for this reason). Not checked on the F15.
- **Verified on 3.14.7 (2026-12-13, AR_1309):** `sandbox_loo_v131_canonical.py`
  reproduced 70 clips, 25 correct / 14 wrong / 31 UNKNOWN (25/39 decided =
  64.1%); `aggregate_all_v12.py` ran with 75 files seen, 0 skipped, 7 ragas,
  70 clips (output `pcd_results/aggregation/v1.2/run_20261213_230713`, ignored).
  Neither of those two runs used an explicit non-empty-input assertion (L-056);
  the counts above were printed, not asserted. Since `df091b7` (2026-12-14)
  `sandbox_loo_v131_canonical.py` has L-056 input checks (output on the real
  data unchanged; an empty feature folder now exits 1). `aggregate_all_v12.py`
  has them too (corrected 2026-12-24; this line previously said "still has none").
- **Not yet verified on 3.14:** batch evaluation, the full `run_demucs_batch.py`
  run.

---

## Known Limitations

- **Sa (tonic) is wrong on many clips** (2026-12-24, BUG-020): it differs from an outside value on
  26 of the 44 clips that could be checked, and the outside value fits the raga's scale better on all
  26. Every accuracy figure and raga-level explanation in this file was produced with the unchecked
  Sa. The figures stand as measured; the explanations are conditional on it. Two further faults
  affect the features (BUG-021) and the shipped recogniser (BUG-022). Work and status:
  `docs/research/TONIC/ACTION_BOARD.md`. **Tested 2026-12-24 (exploratory, in memory, Sa supplied):**
  correct Sa moved leave-one-out on 68 clips from 23/15/30 to 35/6/27, right raga first 38 to 47;
  Bhairavi did not improve and Mohanam stayed UNKNOWN (`docs/research/TONIC/PRE_REGISTRATION.md` s.7).
  Repeated 2026-12-26 on all 69 clips, the last Sa sung by the researcher: 25/12/32 to 33/6/30, right raga
  first 39 to 47 (s.8).
  **Dataset v1.4.0 built 2026-12-26** (69 clips, corrected Sa, repaired gate): 32/8/29, right raga first 48.
  Outcomes are fragile: Sa shifts of up to 3 cents change about 15 of 69 (`docs/research/TONIC/FRAGILITY_TEST.md`, L-060).
  Cause: the pitch tracker's 10-cent steps do not fit the 16.67-cent histogram bins, and margins are thin. A steadier
  histogram (S72, v1.5.0) is accepted (ADR-023; models built 2027-01-01, local, in no app; `docs/research/TONIC/BINS_TEST.md`); it was
  confirmed as steadier, not more accurate, on unseen recordings.
  **First test on unseen recordings, 2026-12-26** (62 recordings of six ragas, published pitch and Sa, v1.4.0 models): right raga
  first on 50 (about 44 under tiny Sa shifts), named 27 and 25 of them correctly; Bhairavi 3 of 10
  (`docs/research/TONIC/UNSEEN_TEST.md`). The app's own Sa finding was not part of it.
  Not a new baseline: v1.3.2 stays canonical and the recogniser still estimates Sa the old way.
  A separate home-beta recogniser that takes the singer's Sa was authorised and built 2026-12-26
  (`docs/research/TONIC/BETA.md`), then a home server for it; it is not a baseline.
- Abhogi: 33% LOO -- cause not established (corrected 2026-12-24: previously "STRUCTURAL problem,
  PCD is strict subset of Kalyani"; Abhogi has G2 and M1, Kalyani G3 and M2, see L-044).
  Weight overrides (L-044) and energy-ratio scoring (L-050) both tested,
  both rejected -- confirmed no signal, not just weak. Next: phrase n-grams.
- Bhairavi: 14% LOO -- override retired. Cause UNPROVEN: whether the limit is
  representation (feature) or data (clip diversity) is untested. "More clips"
  is a hypothesis, not a confirmed diagnosis.
  Q-003 Phase 1-A eliminated mean-PCD overlap as the mechanism; Phase 1-B
  localised the failure to the **dyad channel** (ranks Bhairavi #1 in 0 of
  its 11 clips). Localisation is NOT a diagnosis -- the gate is still open.
  Detail: docs/research/Q-003/PHASE_LOG.md
- Mohanam: 100% decided but 9/10 UNKNOWN -- model barely commits. Likely a
  data-diversity limit, but unproven.
- Kamboji: excluded (3 real clips, Saraga exhausted -- 0 new sources)
- Saveri is the new sink (8/14 wrongs) -- was Kalyani pre-retirement
  (corrected 2026-08-24, Q-003 C-6: previously read "6/14"; the documented
  split 6+3+2 summed to 11, not 14. Recomputed from the canonical confusion
  matrix: Saveri 8, Thodi 4, Kalyani 2. Totals unaffected. See
  docs/research/Q-003/PHASE_LOG.md -> Correction C-6.)
- No OOD score floor
- Composition identity is recoverable for only 26 of the 70 canonical clips
  (composition-identity audit, run 2026-11-16 20:39, descriptive only; script
  `scripts/sandbox_composition_identity_audit.py`, results
  `Composition identity audit results/run_20261116_203920/`, git-ignored).
  Identity here is a Saraga title match, which is INFERENCE; 12 of the 26 are
  also duration-corroborated (|diff| <= 0.5 s, a descriptive flag, not a
  threshold). The other 44 clips have no established composition identity
  (18 of them Varnam-dataset clips whose composition is not established by the
  script). Distinct work MBIDs identified per raga are LOWER BOUNDS, not
  counts of independent compositional units: Abhogi 2, Bhairavi 4, Kalyani 4,
  Mohanam 4, Saveri 3, Shankarabharanam 3, Thodi 4. Stored raga labels agree
  with the matched Saraga record for 25 of 26 clips. The one disagreement is
  an **open label question, not resolved and not relabelled**: the
  Mohanam-labelled clip `Brochevarevarura.vocal_20260320_010235.npz` matches
  Saraga record "Kuldeep Pai - Brochevarevarura" (raga `kamas`; duration
  difference -0.01 s). No accuracy was recomputed and no baseline changed; the
  v1.3.2 figures above stand. Any relabel needs the researcher's decision.
  **Update 2026-12-20:** the clip is byte-identical to that Saraga stem
  (`docs/research/Q-004/LICENCE_PREP.md` s.10), and two external pages
  (Wikipedia "Broche Varevaru Ra", karnatik.com Mysore Vasudevachar) place the
  kriti in Kamas/Khamas; neither mentions a Mohanam version (fetched by a
  subagent; a third source, the Parrikar archive, was not read, and the claim
  that this kriti uses kakali nishada is **not** supported by the two pages
  read). **Still not relabelled.** Relabelling to Kamas would drop the clip from
  the 7-raga set (Kamas has fewer than 5 clips), changing Mohanam to 9 clips and
  the baseline; **not computed.** **Researcher decision 2026-12-20:** keep it flagged
  as disputed in the frozen 70-clip baseline (canonical figure unchanged) and
  exclude it in the next dataset version (a new dataset definition, needing its own
  pre-registration; also logged in `.ai-memory/dataset-chronicle.md`).

---

## Priority Plan

**Current first priority (researcher, 2026-12-24): fix Sa, then measure** --
`docs/research/TONIC/ACTION_BOARD.md`. **Measured 2026-12-26:** Sa set for all 69 clips, dataset v1.4.0 built, and the
result checked on unseen recordings. **Decided 2026-12-29:** the steadier histogram (S72) is accepted as v1.5.0 (ADR-023), for a new version beside v1.3.2; its models were built 2027-01-01 under that day's general go-ahead (`scripts/v150_models.py`) and are in no app. Its shift-based UNKNOWN-margin rule was run once (2026-12-28) and gave much lower cut-offs, with more clips named and more named wrongly
(`docs/research/TONIC/MARGIN_RULE.md`); the researcher then kept 0.001 / 0.003. The shared S72 function is built and checked. The numbered items below predate the Sa correction and rest on
features computed from the unchecked Sa; review each before starting it.

1. **Diagnose Bhairavi -- Q-003** (weakest raga at 14%). The weight hack is
   disproven (override retired), and data-vs-representation as the root cause
   remains UNPROVEN. Phase 0 (documentation provenance), Phase 1-A (PCD
   overlap eliminated) and Phase 1-B (failure localised to the dyad channel)
   are complete. **Superseded 2026-08-24:** this item previously read
   "adding diverse clips is the first test" -- Phases 1-A/1-B ran instead, and
   the indicated next test is now a dyad-channel diagnostic (does Bhairavi's
   dyad matrix lack information, or does the representation fail to express
   it?). That distinguishes H_DATA from H_REP directly. **Requires explicit
   approval before it begins.** Detail: docs/research/Q-003/PHASE_LOG.md
2. **Abhogi -- Q-001B phrase-discrimination experiment** (ARCHITECTURAL):
   every scoring-time approach is rejected (overrides L-044, absent-swara L-046,
   energy-ratio L-050). Q-001A answered: the representation is adequate (no
   evidence of degradation), so phrase-level features are the live candidate.
   Q-001B (pre-registered) tests whether data-discovered n-grams add
   discriminatory power beyond PCD+dyads. Discover candidates from data -- the
   docs' M2-D2-M2 example is musicologically suspect and must not be assumed.
   **Status 2026-08-17:** Q-001B-A completed **INCONCLUSIVE** -- some individual
   Abhogi sequences show evidence of higher-order structure (Holm-significant
   1/7, raw 2/7), but Q-001B-A does not establish Abhogi-level generality or
   discrimination. Q-001B-B **remains blocked** pending additional independent
   Abhogi compositions: the current 7 clips span only 2 compositional units
   (Evvari Bodhana 6, Nannu Brova Neeku 1). Q-001B itself stays ACTIVE.
3. Add 4-6 diverse Mohanam clips -- 100% decided but 9/10 UNKNOWN
4. Add 5-7 real Kamboji clips (YouTube/Rasikas -- Saraga has 0 new sources)
5. Do NOT add more new ragas until weak ones > 60%
6. Re-baseline the accuracy target against 64.1% (the 72-78% target was
   calibrated against the fabricated 67.4% figure)

**Work session 2027-01-01** (researcher away, general go-ahead; local branch `auto/2027-01-01-workplan`, merged into `main` and pushed on 2027-01-02). What was run and found:
`docs/research/SESSION_REPORT_20270101.md`. Proposed next work, not approved: `docs/research/WORKPLAN_20270101.md`. These bear on current state:
- With a clip's own raga removed, v1.5.0 still names 39 of 69 clips, so the margin does not recognise unfamiliar ragas (`docs/research/TONIC/ROBUSTNESS_CHECKS.md`).
- Two other ways of comparing clips put the right raga first on 59 and 58 of the 62 external recordings against 46 (`docs/research/TONIC/BETTER_SCORES.md`; exploratory, not adopted).
- On 25 new concert recordings, v1.5.0 gave 16 correct, 0 wrong, 9 UNKNOWN; right raga first on 21, TDMS on 23 (`docs/research/TONIC/UNSEEN_TEST_2.md` s.5).
- A candidate dataset v1.6.0 (93 clips) exists, not adopted: it lowers v1.5.0 on the external recordings, and does not harm TDMS (`docs/research/TONIC/DATASET_V160_DRAFT.md`).
- With the complete new recordings instead of their first 6 minutes: v1.5.0 no better (38 of 62 external right first; 46 without them); TDMS with the ratio rule 52 / 0 / 10 on the 62 (48 / 1 / 13 without them),
  a gain not statistically established (same file, s.7). Not adopted.
- TDMS with a ratio rule for UNKNOWN: on the 62 external recordings 48 correct, 1 wrong, 13 UNKNOWN, and 16 still named with their raga removed (v1.5.0: 22 / 3 / 37 and 30). Exploratory, on recordings already seen; home singing is
  untested (`docs/research/TONIC/BETTER_SCORES.md` s.9-10).

**Session 2027-01-02** (two written plans by the researcher; the first part is merged and pushed, the later parts are on branch `auto/2027-01-02-sealed-gate`, pushed, not merged):
- **Ragas never taught, measured for the first time on real ones** (204 recordings of 17 ragas). Given a name, always wrong, at 30 s / 60 s / up to 6 minutes: v1.4 45 / 49 / 38%, v1.5.0 44 / 45 / 36%, TDMS with the ratio rule 7 / 12 / 20%. The researcher's limits are 5% false
  names and 10% of right names lost; no rule tried met both on these ragas (`docs/research/TONIC/OUTSIDE_RAGAS_DRAFT.md` s.6).
- **Later the same day the other 17 ragas were opened, once, with a final rule (B, "none of these" set): FAILED.** It names 7.0 / 5.9 / 7.8% at 30 s / 60 s / full length against the limit of 5% (v1.5.0: 46 / 33 / 34%). Nothing adopted, no TDMS ADR; no unopened outside raga is left in this data set (same file, s.7-8).
- Decided by the researcher: the v1.5.0 model build is confirmed; the home beta stays on v1.4 and now asks whether the raga is one of the seven; v1.6.0 is not adopted with v1.5.0; no TDMS ADR yet.
- Q-003: the working swara table was checked against a printed source; its Bhairavi, Saveri and Abhogi rows are wrong or incomplete. No result changes; the gate stays open (`docs/research/Q-003/PHASE_LOG.md`, last entry).
- Production scripts no longer hold `D:\` paths or create folders when imported (output identical before and after). 16 old one-time scripts are archived behind a guard and one is guarded in place. Unit tests run on GitHub at every push: the first run failed (two old scripts ran their analysis on import), the second passed (26 tests).
- Prepared, waiting for the researcher: home pilot and consent text (`docs/research/TONIC/HOME_PILOT.md`), licence checklist (`docs/research/Q-004/LICENCE_PREP.md` s.16). Full report: `docs/research/SESSION_REPORT_20270102.md`.
- Second part, `docs/research/SESSION_REPORT_20270102B.md`: a staging draft for v1.7.0 (`docs/research/DATASET-NEXT/V170_STAGING_DRAFT.md`; 16 of the 25 clips without a licence can be replaced); one long Bhairavi recording causes most of the extra false names when complete recordings are used; a 6-minute cap is proposed
  (`docs/research/TONIC/LENGTH_DIAGNOSTIC.md`); the home beta's three-note check refuses 8% of 60 s and 24% of 30 s takes of trained singers (`docs/research/TONIC/BETA.md`); steady notes speak against Saveri being sung with Thodi's ga and ni, with one control failed (Q-003 log); BUG-025 changes no count of right ragas in v1.5.0, BC or TDMS (v1.4 path not tested).
- **Third part, decisions of the researcher carried out** (handoff `.ai-memory/session_summary_20270102C.md`): a **second sealed set** is fixed and unopened, 111 recordings of 76 ragas (`docs/research/TONIC/SEALED_SET_2.md`); Hindolam and Hamsadhwani are in it and cannot join v1.7.0. Sriranjani joined the "none of these" set as a
  candidate rule: fewer false names, but a fifth to a half fewer right ones (`docs/research/TONIC/OUTSIDE_RAGAS_DRAFT.md` s.9). Library clips are capped at 6 minutes. The home beta's three-note check now refuses 2 to 6% of takes of trained singers instead of 4 to 24%, and every held note tried. BUG-025 is closed for v1.5.0, BC and TDMS.
  v1.7.0 stays a draft and Bhairavi keeps its clips.

### Proven Dead Ends (do not re-attempt)
- Abhogi per-raga weight overrides (0% at all weights -- L-044)
- Abhogi absent-swara penalty -- BOTH variants failed (L-046, 2026-04-01):
  * Data-driven: self-harm on 5/7 Abhogi clips
  * Musicological: gamakas leak 6-19% Pa energy, binary detection fails
- Abhogi energy-ratio scoring -- REJECTED 2026-07-11 (L-050, BUG-015):
  Pa/N3 separation ratio 1.01x (none). Abhogi result identical at every
  tested ratio_weight 0.05-0.40. Do not re-attempt without a fundamentally
  different feature (phrase-level, not swara-energy-level).
- Mohanam dyad overrides (no improvement -- data problem)
- Genericness penalty from model PCD (L-016)
- Escalation / dyad-heavy re-scoring (L-017)

---

## Research Gates (Knowledge State)

Work is tracked by what is *known*, not by feature lists. Settled questions
live in ADRs; only open unknowns are gated here. A gate is a diagnostic, not
a promise -- see the Promotion Rule in workflow.md.

**Settled:** 72-bin PCD (ADR-002), IDF x Variance (ADR-003), ALPHA=0.01
(ADR-004) -- proven. Per-raga overrides (ADR-013), absent-swara penalty
(ADR-008), energy-ratio scoring (ADR-014) -- rejected.

### Active Gates

| Gate  | Question | Status | Next action |
|-------|----------|--------|-------------|
| Q-001A | Does production extraction yield stable, meaningful swaras for Abhogi (representation sufficiency)? | ANSWERED 2026-07 -- no evidence of degradation vs easy ragas (n=7, permutation p=0.39, d=0.38; Abhogi median +0.35 vs refs +0.39). **Corrected 2026-12-24:** this row previously read "Representation adequate; NOT the bottleneck". The script's own rule gives **INCONCLUSIVE** when the Abhogi median is below the reference median, as here, and six clips scored below chance, five of them with an Sa that differs from the outside value (BUG-020). | Re-read after the Sa correction |
| Q-001B | Can data-discovered swara phrase (n-gram) features add discriminatory power beyond the current PCD+dyad representation? | ACTIVE -- unblocked by Q-001A; not answered by Q-001B-A | Q-001B-B needed; blocked on data (see below) |
| Q-001B-A | Do Abhogi stable-note sequences contain trigram structure beyond their own bigram statistics? | COMPLETED 2026-08-17 -- **INCONCLUSIVE**. 7 clips, 50,000 doublet-preserving surrogates, seed 0, alpha 0.05. Raw significant 2/7, Holm-significant 1/7 (223579). Both synthetic controls PASS (positive p=1.99996e-05, negative p=0.328273); sanity A-D PASS on all 7 clips. Measured **sequence-level** higher-order structure only; did **not** establish Abhogi discrimination. | done -- see datasets.md run log and L-054 |
| Q-001B-B | Does composition-held-out discrimination separate Abhogi from its top confuser? | BLOCKED -- only **2 independent compositional units** across 7 clips (Evvari Bodhana 6 clips, Nannu Brova Neeku 1 clip). Composition-held-out folds are not constructible at this diversity (protocol section 4). | Acquire additional independent Abhogi compositions |
| Q-002 | If Q-001B shows phrase power, does a phrase model improve recognition? | Blocked by Q-001B | Phrase-model experiment |
| Q-003 | Is Bhairavi (14%, worst raga) limited by representation or by dataset diversity? | **ACTIVE -- UNANSWERED.** Phase 0 CLOSED 2026-08-21 (`908dbaa`): H_DATA was asserted in 4 places, including locked ADR-013, with no experiment behind it; corrected. Phase 1-A CLOSED 2026-08-21 (`1ef479f`): mean-PCD overlap **eliminated** as the mechanism -- Saveri has the *lowest* overlap (0.6782) yet absorbs 4 of 6 Bhairavi errors. Phase 1-B COMPLETE 2026-08-24 (`9b1dd6d`): failure localised to the dyad channel -- it ranks Bhairavi #1 in **0 of 11** of its own clips (Abhogi: 0 of 7). **Phase 1-C COMPLETE and independently verified 2026-08-25** (`9b1dd6d`): the localisation splits. The dyad channel explains **3 of Bhairavi's 4 UNKNOWNs** (PCD ranked Bhairavi #1; dyad pulled the margin below MIN_MARGIN_FINAL) and **0 of its 6 wrong answers** -- in all 6, `pcd_top` is the raga that won, so **the six wrong classifications remain unexplained**. Also measured: L2-normalised (cosine) dyad similarity ranks Bhairavi #1 in 8 of 11 clips on identical models, and Saveri's dyad dominance tracks model concentration (1.74x). **Channel ranks only -- no accuracy change was measured and normalization is NOT established as a solution.** H_REP and H_DATA are WEAKENED, not resolved; H_SCORE supported for UNKNOWNs only. **Localisation is not a diagnosis; the root cause is not established.** | **Phase 1-D EXECUTED 2026-11-19** (authorised by the researcher; script `700906d`; all controls passed: C1 reproduces 25c/14w/31u, C2 reproduces Phase 1-C's dyad ranks). Matched-influence model-norm dyads (C2, γ = 0.1006) vs baseline (C1): Bhairavi 2/3/6 vs 1/6/4, overall 25/11/34 vs 25/14/31 (c/w/u). All three Bhairavi gains are wrong → UNKNOWN; **no wrong became correct**; one Thodi correct → UNKNOWN. Researcher decision 2026-11-19 (`bfb11c7`): wrong → UNKNOWN is **not** counted as "improves"; C2 is recorded as flat on correct with fewer wrongs via abstention. No diagnosis made; the six PCD-driven wrongs remain unexplained. **Phase 1-E EXECUTED 2026-12-13** (authorised by the researcher; pre-registration `4582e76`, script `096d226`; all controls passed): on the six PCD-driven Bhairavi wrongs, scale-free (cosine) PCD ranks Bhairavi first in 3 of 6 (E2), unweighted cosine in 5 of 6 (E5, not specific: net 0 change in correct tops over 70 clips), nearest-clip 1 of 6 (E4), tonic-shift scan 0 of 6 but uninformative (R_null = 35 of 36). Production PCD channel makes Saveri the top raga for 17 of 70 clips (it has 8). **Observation, not a diagnosis; no end-to-end accuracy measured; no successor phase authorised.** **Phase 1-F EXECUTED 2026-12-13** (pre-registration `7604e00`, script `2408e88`, all controls passed; exploratory): scale-matched cosine PCD fused end to end (F2) vs dot (F0): correct 25 -> 25, wrong 14 -> 11 via abstention only, UNKNOWN 31 -> 34, argmax top-1 40 -> 41 of 70. Pre-registered verdict **Refuted** (net correct +0). Literal cosine (F1) 40/29/1 (decided accuracy 58.0%). No wrong became correct; no successor phase authorised. Detail: docs/research/Q-003/PHASE_LOG.md. Diagnostic only; ADR-005 blocks production change. Detail: docs/research/Q-003/PHASE_LOG.md. Earlier text: Phase 1-D was designed and design-audited -- pre-registration at `docs/research/Q-003/RESEARCH_PLAN.md`. The audit found the original C2 (full cosine) confounded and required it be **model-norm-only**; see PHASE_LOG Correction C-8. Diagnostic only: ADR-005 blocks production promotion at 11 clips regardless of outcome. Diagnostic 2026-10-28 (`27d138d`; **not Phase 1-D**, authorises no phase): dhaivatam D1-vs-D2 PCD mass, R = D2/(D1+D2), pre-registered criterion |r| >= 0.5 in the same direction against both Saveri and Thodi -- **INCONCLUSIVE** (r = -0.500 vs Saveri, +0.355 vs Thodi: opposite directions; n = 11 / 8 / 11). Descriptive only; no cause of Bhairavi's failures is established. Detail: docs/research/Q-003/PHASE_LOG.md. Open: the **6 unexplained PCD-driven wrongs** (examined in Phases 1-E and 1-F above, still not explained), which hold the majority of Bhairavi's failure mass. See docs/research/Q-003/PHASE_LOG.md |
| Q-004 | What is the legally permissible reproducibility artifact for Saraga-derived data -- audio, or derived features only? | **DECIDED 2026-12-20 (ADR-022)**: the reproducibility artifact is a manifest, not data; no third-party audio, features or `.npz` in the repo; research-only use of the 70 clips; nothing is being commercialised | **Manifest and `benchmark.py` built 2026-12-20** (`docs/benchmark/`, `benchmark.py`; reproduces the canonical figure only where all 70 seed files and their features are held; ADR-016's clean-clone one-command remains unmet; **extraction reproducibility tested 2026-12-20**: 64 of 70 clips re-extract byte-identical; 5 external Thodi clips were produced by a different, ungated extractor under the same version stamp (BUG-019; **diagnostic run 2026-12-20** (`docs/research/BUG-019/PRE_REGISTRATION.md`): swapping the five for production-gated features in memory gave 25/13/32 against 25/14/31, label **Indeterminate**; five clips changed outcome, none of the swapped five, all crossing the 0.001 margin boundary; cache and frozen baseline unchanged, fix left to the next dataset version; 1 Abhogi clip's stored feature comes from a Saraga stem, not its current seed file; `LICENCE_PREP.md` s.12). Vaak archive lead: site unreadable here; a founder's article (LICENCE_PREP s.13) says it presents archival 1950s-60s concerts as YouTube videos, no licence or data-access terms stated; request drafted not sent (Instagram @vaak_foundation confirmed; no email confirmed on any official page). **Origin trace of the 25 unestablished clips 2026-12-21** (`LICENCE_PREP.md` s.14): two `.mp4` clips read as phone recordings (Pixel 2026-03-10; Android 2020-11-29), one Thodi mp3 tagged as a CD rip, others from a personal site or a converted video, 18 "clean wav" files still unsourced; next-dataset-version plan drafted, not authorised (`docs/research/DATASET-NEXT/PLAN_DRAFT.md`); **researcher 2026-12-23:** clean wav files came from YouTube (videos unidentified), Thodi tag evidence confirmed, `.mp4` makers not remembered, option A (7 ragas, 69 clips) chosen for planning (`docs/research/Q-004/VAAK_PERMISSION_REQUEST_DRAFT.md`). Open: **terms read 2026-12-20 (LICENCE_PREP section 9): Zenodo v1.5 says BY-NC-SA, the Saraga site and `LICENSE.md` say BY-NC with no SA, so the conflict is narrowed, not resolved; the Dunya site returned 503 and its terms are unread**; **clip provenance traced 2026-12-20, byte-checked against the researcher's own archives** (`docs/research/Q-004/LICENCE_PREP.md` sections 8 and 10): 33 of 70 clips byte-verified (18 Varnam, 15 Saraga), 12 more with their source recording in the Saraga zip (Demucs-derived audio), **25 with no established source or licence** (18 "clean wav", 5 external Thodi, 2 `.mp4` kirthi); `Brochevarevarura` is byte-identical to a Saraga stem whose Saraga raga is Kamas but is labelled Mohanam (not relabelled). Prep drafted 2026-12-13 (`79f4666`): `docs/research/Q-004/LICENCE_PREP.md` records licence facts, an unresolved Saraga CC BY-NC (repo) vs BY-NC-SA (Zenodo v1.5) conflict, Varnam CC BY-NC-ND, and a blank ADR-022 skeleton (since decided, see the Status column). Option A pre-registration drafted and approved 2026-12-23 (`docs/research/DATASET-NEXT/PRE_REGISTRATION.md`); in-memory test run 2026-12-23 (s.13): removing `Brochevarevarura` has an effect within the range of removing any other clip; **69-clip version built and run 2026-12-23** (s.14, `docs/benchmark/manifest_next.csv`): 25/12/32 of 69, not an improvement claim; v1.3.2 stays canonical pending the researcher's decision. |

Rule: do not promote an UNKNOWN to a cause ("data problem", "solved") without
an experiment that isolates it. Rejecting scoring-time features proves only
that scoring-time is exhausted -- nothing about what the real fix is.

**Open note (Q-001A):** the reference band contained 3 sub-chance clips
(Vara Leela Gana Lola, Undan Paada Pankayam, Sundari Nee Divya). Well-
represented ragas should not score below chance -- likely tonic mis-estimation
or heavy-gamaka passages. Diagnose before relying on this band again.
**Update 2026-12-24:** all three have an Sa that differs from the Saraga value (BUG-020), and the
Saraga value fits their raga's scale far better. Mis-estimated Sa explains them.

---

## Philosophy

Honest baselines over inflated numbers. Clean data over more data.
Do not state as proven what has only been assumed.