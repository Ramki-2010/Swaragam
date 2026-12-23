# Next dataset version, option A -- pre-registration (DRAFT 2026-12-23, **NOT APPROVED, NOT EXECUTED**)

> **Update 2026-12-23: APPROVED, BUILT AND RUN.** The researcher approved building the
> 69-clip version with the section 9 handling. Results: sections 13 and 14. The text of
> sections 1 to 11 is unchanged; "draft / not approved" describes the state at design time.

**Status.** A draft for the researcher. Drafting was approved in session on 2026-12-23;
building and running were **not** (CLAUDE.md 17a). No script, manifest or feature
directory for this version exists. Plan and option choice: `PLAN_DRAFT.md`.
ADR-005 blocks any production change whatever the result.

## 1. Purpose
Define a new dataset version and measure the baseline it gives, with each change
attributable. This is a **dataset redefinition**, not a model experiment: there is no
hypothesis that the new version scores higher, and **no accuracy figure accepts or
rejects it**. The frozen 70-clip v1.3.2 baseline (25 correct / 14 wrong / 31 UNKNOWN)
is not overwritten.

## 2. Definition
The frozen 70 clips, with exactly these changes:

| # | Change | Reason (decided or measured before this draft) | Affects scores |
|---|---|---|---|
| C1 | Remove the clip `Brochevarevarura.vocal` | Disputed label; researcher decision 2026-12-20 (`.ai-memory/dataset-chronicle.md`) | Yes |
| C2 | Re-extract five external Thodi clips with the production extractor (stability gate on) | BUG-019 | Yes |
| C3 | Record `Nannu Brova Neeku.vocal` against its true source, the Saraga stem | `LICENCE_PREP.md` s.12 | No (stored feature kept) |

Result: **69 clips, 7 ragas**: Abhogi 7, Bhairavi 11, Kalyani 14, Mohanam 9, Saveri 8,
Shankarabharanam 9, Thodi 11. All ragas stay at or above `MIN_CLIPS = 5`.
Research-only (ADR-022): the unestablished clips remain unlicensed.

The five C2 clips: `05-Koluvamaregada-MalladiBros`,
`19b_FILLER_gajavadana_thodi_krithi-ssi-c09`,
`MS Subbulakshmi-Dasharathi Ni Runamu-Adi-Todi-Thyagaraja`, `kamalambike`,
`nI-vantidaivamu-HydBros`.

## 3. What is already known (this design is not blind)
- **C2 alone has been run** (BUG-019 diagnostic, `run_20261220_234344_bug019`): 25/13/32
  against 25/14/31, with non-swapped clips changing outcome near the 0.001 margin
  (`.ai-memory/bugs.md`).
- **The C1 clip's own outcome is known**: in the frozen baseline (and with C2 applied) it
  is UNKNOWN, argmax Abhogi (`per_clip_by_arm.csv` in that run). Removing it therefore
  takes one clip out of the UNKNOWN column; any effect on the other 69 is **not measured**.
- **C1 alone and C1 + C2 have not been computed.**

## 4. Arms (everything else frozen)
Exhaustive leave-one-out, canonical fused score `0.8 * dot(PCD) + 0.2 * raw_dyad`, IDF x
Variance weights rebuilt per fold, `MARGIN_STRICT` and `MIN_MARGIN_FINAL`, `MIN_CLIPS`,
all imported from the canonical code. No threshold, weight or scoring change.

| Arm | Clips | Change | Role |
|---|---|---|---|
| **A0** | 70 | stored features | control: must give 25/14/31 and Bhairavi 1/6/4 |
| **A1** | 70 | C2 | control: must reproduce BUG-019's 25/13/32 |
| **A2** | 69 | C1 | new measurement |
| **A3** | 69 | C1 + C2 | **the new version** |

## 5. Stop conditions
1. Working tree not clean, or the script not committed before the run.
2. A0 or A1 does not reproduce the figures in section 4.
3. `pcd_results/features_v12` fingerprint differs before and after, or
   `docs/benchmark/manifest.csv` changes.
4. For any C2 clip: the new `f0`, `voiced_flag` or `sa_hz` is not byte-identical to the
   stored one, or the file's SHA-256 differs from the value in the BUG-019
   `run_metadata.json`.
5. L-056: A3 is not exactly 69 clips / 7 ragas with the per-raga counts in section 2; the
   removed clip is not exactly one, named `Brochevarevarura.vocal`, labelled Mohanam; not
   exactly five swapped, all Thodi; any model empty or non-finite; any swapped clip fails
   the canonical load filters.
6. The new manifest's SHA-256 does not match the value pinned in the run script.

## 6. Measurements (descriptive, fixed now)
- Per arm: correct / wrong / UNKNOWN as separate columns, overall and per raga; percent of
  decided clips **always with its fraction**; argmax top-1 correct count.
- Paired tables on the **69 common clips**: A1 vs A0, A2 vs A0, A3 vs A0; every clip whose
  outcome or predicted raga changes, with both margins.
- The removed clip is reported on its own line. **70-clip and 69-clip totals or
  percentages are not compared as like for like.**
- Wrong -> UNKNOWN is not an improvement (researcher decision 2026-11-19).

## 7. Acceptance and reporting
- The version is **valid** if every control and assertion in section 5 passes. Validity
  does not depend on the figure.
- All four arms are reported whatever they show. No verdict labels and no thresholds.
- Whether the new version replaces v1.3.2 as the canonical reference is **the researcher's
  decision after the report**, and must not be taken because the number went up or down
  (CLAUDE.md 19). If adopted, it needs an ADR, a dataset-chronicle entry and updates to
  `datasets.md`, `architecture.md` and `PROJECT_STATUS.md`. Until then v1.3.2 stays
  canonical.

## 8. Artifacts and pinning (nothing below exists yet)
1. A build script copies the 64 unchanged feature files and the five BUG-019
   re-extractions into a **new** directory, `pcd_results/features_next/` (gitignored), and
   writes a **new** manifest, `docs/benchmark/manifest_next.csv`, with 69 rows: the current
   columns plus `feature_file`, `feature_sha256`, `extractor`, `window_size`,
   `drift_threshold`, `voiced_ratio_threshold`. This records the pipeline per file (L-058)
   without touching `FEATURE_VERSION` or production code.
2. The manifest is committed. Its SHA-256 is then written into the evaluation script,
   which is committed **before** the run.
3. Each run writes a new timestamped directory under `pcd_results/dataset_next/`:
   `per_clip_by_arm.csv`, `measurements.json`, `run_metadata.json` (commit, script and
   manifest SHA-256, versions, cache fingerprint).

`next` is a placeholder; the version name is the researcher's.

## 9. C3 handling (departs from `PLAN_DRAFT.md` s.2; needs approval)
The plan said to restore the Saraga stem as the seed file. Done inside
`datasets/seed_carnatic/Abhogi/` that is unsafe:
- replacing `Nannu Brova Neeku.demucs-vocal.wav` makes `benchmark.py` fail its integrity
  check against the frozen manifest;
- adding the `.mp3` beside it leaves two audio files for one clip, and the extractor
  processes every audio file in the folder.

**Proposed instead:** the new manifest row names the archive entry
(`.../Nannu Brova Neeku.multitrack-vocal.mp3` in `saraga1.5_carnatic.zip`) and its SHA-256;
any physical copy is kept outside `seed_carnatic`. No existing file is moved or changed.

## 10. Limits
- n = 69, one deterministic run; no seeds or surrogates.
- Small score shifts move clips across the 0.001 margin, so clip-level changes are not
  evidence that either featurisation or the removal is better.
- The reason for C1 is the label; that its removal cleans the Mohanam pitch profile is an
  inference that this design does not test.
- Origin and licence gaps (LICENCE_PREP s.14) are unchanged by this version.
- Production models are not re-aggregated.

## 11. Decisions requested
1. Approve, change or reject sections 2 to 8 (including fixes C2 and C3).
2. C3: the section 9 handling, or the original seed-folder restore with the breakage it
   entails.
3. A version name.
4. Authorisation to write the two scripts and run them. Until then nothing runs.

## 12. Test authorised before any build (added 2026-12-23, before the run)
The researcher asked for a test of the removal's effect **before** any seed file or dataset
change. Scope: arms A0 to A3 of section 4, computed **in memory** by
`scripts/sandbox_dataset_next_removal_test.py`. Sections 2, 8 and 9 (new manifest, new
feature directory, C3) stay **unapproved and unbuilt**, so stop condition 6 does not apply
to this test; all other stop conditions do.

One addition, fixed before the run: a **reference scale**. Each of the 70 clips is removed in
turn from A0 and the effect on the other 69 counted, to show whether removing
`Brochevarevarura.vocal` is unusual. It is descriptive, not a threshold. The removal was
decided on the label; the result neither justifies nor reverses it.

## 13. Test result (2026-12-23, commit `15f225a`)
Run `pcd_results/dataset_next/run_20261223_134923_removal_test` (gitignored). A0 and A1
controls passed; feature cache unchanged. Correct / wrong / UNKNOWN.

| Arm | n | c/w/u | Decided | Argmax correct |
|---|---|---|---|---|
| A0 stored | 70 | 25/14/31 | 25/39 (64.1%) | 40 |
| A1 Thodi re-gated | 70 | 25/13/32 | 25/38 (65.8%) | 39 |
| A2 clip removed | 69 | 26/13/30 | 26/39 (66.7%) | 40 |
| A3 both | 69 | 25/12/32 | 25/37 (67.6%) | 39 |

On the same 69 clips, A0 is 25/14/30: A2 changes 4 clips (26/13/30), A3 changes 6
(25/12/32).

**Observed.** Removing any one clip changes 0 to 11 others (median 2); this clip changes 4,
and 19 of 70 clips (itself included) change at least as many. Every changed clip has at
least one margin near the 0.001 cut-off. In A2, one Mohanam varnam (`223592`) goes UNKNOWN to
correct with margin 0.00019 -> 0.00129, the largest movement.
**Interpretation.** The removal is within the range of removing any other clip. The higher
A3 percentage is **not an improvement**: correct stays 25, two wrongs become UNKNOWN, and
argmax correct falls by one.
**Not established.** Whether the 223592 change reflects a cleaner Mohanam profile.

## 14. Build and baseline (2026-12-23)
Built by `scripts/build_dataset_next.py`: `docs/benchmark/manifest_next.csv` (69 rows) and
`pcd_results/features_next/` (gitignored, so on the researcher's machine only). All 69 files
carry the same gating parameters (10 / 25 / 0.6). `next` remains a placeholder name.
Evaluated by `scripts/sandbox_dataset_next_loo.py` with the manifest SHA-256 pinned (LF line
endings); run `pcd_results/dataset_next/run_20261223_141920_loo`.

**Observed.** 25 correct / 12 wrong / 32 UNKNOWN of 69; 25/37 decided (67.6%); argmax correct
39. Outcome and prediction match arm A3 on every clip. In the same run A0 gave 25/14/31;
`benchmark.py` still reproduces v1.3.2, and `features_v12` and `manifest.csv` are unchanged.

| Raga | n | Correct | Wrong | UNKNOWN |
|---|---|---|---|---|
| Abhogi | 7 | 1 | 2 | 4 |
| Bhairavi | 11 | 1 | 4 | 6 |
| Kalyani | 14 | 6 | 2 | 6 |
| Mohanam | 9 | 2 | 0 | 7 |
| Saveri | 8 | 7 | 1 | 0 |
| Shankarabharanam | 9 | 4 | 1 | 4 |
| Thodi | 11 | 4 | 2 | 5 |
| **Total** | **69** | **25** | **12** | **32** |

Version **valid** under section 7. The interpretation in section 13 applies: this is not an
accuracy improvement. **v1.3.2 stays canonical** until the researcher decides otherwise.
