# BUG-019 diagnostic -- pre-registration (DRAFT 2026-12-20, **NOT EXECUTED, NOT AUTHORISED**)

> **Update 2026-12-20: APPROVED as written by the researcher** ("Approve the design and
> labels as-is, and have it write and run the script"), no changes. Script
> `scripts/sandbox_bug019_ungated_thodi.py`; results will be recorded in
> `.ai-memory/bugs.md` (BUG-019). The text below is the unchanged pre-registration;
> "DRAFT / NOT AUTHORISED" describes the state at design time.

**Status.** Draft for the researcher's review. Designing a phase does not
authorise running it (CLAUDE.md 17a). No script exists; it is written and
committed **before** the run, as in Phases 1-D to 1-F. Verdict rules in section 7
are the drafter's proposal and are the researcher's to change before any run.
ADR-005 blocks production change regardless of outcome: **diagnostic only.**

## 1. Question
Five of the 70 canonical clips (five of the 11 Thodi clips) were featurised by
`scripts/extract_new_thodi.py` with **no stability gate** (BUG-019). How far does
that move the frozen v1.3.2 result (25 correct / 14 wrong / 31 UNKNOWN) if those
five are replaced by features from the production extractor, all else equal?

This measures **the size of an inconsistency**. It is not a search for better
features: the production-gated definition is the documented one (the 72-bin PCD
and dyads are defined on gated cents) and would be the correct one whatever this
shows. **The outcome must not be used to choose between the two featurisations on
accuracy** (CLAUDE.md 5, 19).

## 2. Starting evidence (read, not copied)
- `docs/research/Q-004/LICENCE_PREP.md` s.12 and `.ai-memory/bugs.md` BUG-019:
  64 of 70 clips re-extract byte-identical; these five match on `f0`,
  `voiced_flag`, `sa_hz` but not on `cents_gated` / `gating_ratio`; stored gating
  parameters are 0; gated-frame counts differ (stored larger).
- Re-extracted production-gated files for exactly these five already exist, produced
  by `scripts/sandbox_q004_extraction_reproducibility.py` (commit `e587af1`) in
  `Q003 Bhairavi Diagnosis results/run_20261220_230018_q004_extraction_repro/
  features_reextracted/` (gitignored). No new extraction is needed.

## 3. Population and arms (everything else frozen)
Population: the 70 canonical clips, 7 ragas, exhaustive LOO, as in Phases 1-D to 1-F.
Scoring: the canonical fused score `0.8 * dot(PCD) + 0.2 * raw_dyad`, IDF x Variance
weights rebuilt per fold, margin thresholds `MARGIN_STRICT` and `MIN_MARGIN_FINAL`,
all imported from the canonical code, none changed.

| Arm | Features |
|---|---|
| **D0 (control)** | stored cache, all 70 clips. **Must reproduce 25/14/31 and Bhairavi 1/6/4**, else STOP |
| **D1** | the same 70, except the five clips below are taken from the re-extracted production-gated files |

The five clips: `05-Koluvamaregada-MalladiBros`, `19b_FILLER_gajavadana_thodi_krithi-ssi-c09`,
`MS Subbulakshmi-Dasharathi Ni Runamu-Adi-Todi-Thyagaraja`, `kamalambike`,
`nI-vantidaivamu-HydBros`. Nothing is written to `pcd_results/features_v12`; the swap
is in memory. `Nannu Brova Neeku.vocal` is **out of scope** (its stored feature is
already a correct production extraction, from the Saraga stem; section 9).

## 4. Controls and stop conditions
1. Clean working tree and the script committed before the run.
2. D0 reproduces 25/14/31 and Bhairavi 1/6/4.
3. For each of the five, the re-extracted `f0`, `voiced_flag` and `sa_hz` are
   byte-identical to the stored ones (so the swap changes only the gating step).
4. L-056: exactly 70 clips, 7 ragas, exactly 5 swapped, all five are Thodi, every
   model non-empty and finite, each swapped clip passes the canonical load filters
   (`gating_ratio >= 0.05`, `>= 200` gated frames).
5. Feature-cache fingerprint (76 files) identical before and after.
6. Any zero or non-finite norm: STOP.

## 5. Measurements (all descriptive, fixed now)
- Per arm: correct / wrong / UNKNOWN, overall and per raga, as separate columns.
- Paired table D1 vs D0: clips gained correct, lost correct, wrong->UNKNOWN,
  correct->UNKNOWN, UNKNOWN->wrong, UNKNOWN->correct, correct->wrong, wrong->correct;
  list **every clip whose outcome or predicted raga changes** (the changed clips may
  be non-Thodi, since the Thodi model and the weights change; Thodi is a known sink,
  BUG-008).
- For the five clips: stored vs production-gated gated-frame count, gating ratio and
  72-bin PCD (L1 and cosine distance), and the per-clip margin change.
- Thodi (11 clips) outcome in D0 vs D1.
- Threshold-free argmax top-1 correct count for both arms, so a margin shift cannot hide
  a ranking change.
- Wrong -> UNKNOWN is **not** counted as an improvement (researcher decision 2026-11-19).

## 6. Hypotheses (distinct; the run selects none)
- **H_BENIGN:** the five ungated clips do not change any outcome.
- **H_MATERIAL:** replacing them changes the result enough to matter for planning the
  next dataset version.

## 7. Proposed verdict (drafter's proposal; researcher may change before the run)
These are **sensitivity labels, not accuracy verdicts**. They reuse the +3 net-clip
scale from Phase 1-F; no frozen document defines a threshold for this question.
| Label | Condition |
|---|---|
| **Benign** | D1 totals equal D0 (25/14/31) and **no clip changes outcome or predicted raga** |
| **Material** | \|change in correct\| >= 3, or \|change in wrong\| >= 3 |
| **Indeterminate** | anything else (one or two clips move, or outcomes flip with equal totals) |

A one-clip change is 1.4 percentage points at n = 70. The direction of any change is
reported but is not a reason to prefer either featurisation.

## 8. Limits and confounds (stated, not solved)
- n = 70; five clips; one run; deterministic, so no seeds or surrogates.
- The five clips have unestablished origin and no licence statement (LICENCE_PREP s.8, 10);
  that is unrelated to the featurisation question but limits what the clips can support.
- The re-extracted files were made on Python 3.14.7 / librosa 0.11.0; their `f0` matches the
  stored March files, so the pitch step is not a confound.
- D1 mixes two sources of gated cents only for these five; the other 65 are untouched.
- A result does not explain why `extract_new_thodi.py` was written without a gate.

## 9. Out of scope
Any change to the canonical cache, the frozen v1.3.2 baseline or any threshold; the
`Nannu Brova Neeku.vocal` seed-file mismatch (fixed in the next dataset version by
linking to the stem); `Brochevarevarura` (separate decision); Bhairavi diagnosis (Q-003);
retuning anything after seeing the result (CLAUDE.md 19).

## 10. Required artifacts and execution
Timestamped run directory under `Q003 Bhairavi Diagnosis results/` (gitignored):
`per_clip_by_arm.csv`, `measurements.json`, `run_metadata.json` (commit, script sha256,
Python/numpy/librosa versions, cache fingerprint, sha256 of the five re-extracted files).
Planned script: `scripts/sandbox_bug019_ungated_thodi.py`, importing the canonical
constants and the Phase 1-F `fold_pass` / `decide` / `tally` helpers. **Run only after
approval and after the script is committed.**

## 11. Decision requested
Approve, change or reject this design, and the section 7 labels. Until then nothing runs.
