# UNKNOWN margins for the spread histogram (S72): rule

**Written 2026-12-28, before S72's margins or their changes under Sa shifts were computed or looked at.** Rule type (shift-based),
shift size and both percentiles fixed by the researcher the same day. It meets the "margins set for the new scale" condition of
`BINS_TEST.md` section 4. It does not adopt S72: that still needs an ADR. No script has been written or run for it yet.

**Correction (2026-12-28, after commit `504a926`):** "computed or looked at" above, and "computed" in that commit message, are
wrong about "computed". The S72 runs of `sandbox_tonic_bins.py` and `sandbox_external_test.py` computed scores and margins in
memory to assign outcomes; neither script prints or saves a margin or score (checked by reading the code). Known when the rule
was fixed: the S72 outcome counts, including that 32 of the 69 unshifted margins were below 0.001. Not known: the margin values,
and the changes under shifts that set the cut-offs.

## 1. Data and arm
- Dataset v1.4.0 (69 clips, correct Sa, repaired gate), read through `docs/benchmark/manifest_v140.csv`, in manifest order.
- Arm S72 of `BINS_TEST.md`, exactly as `feature()` in `scripts/sandbox_tonic_bins.py`. Weights, smoothing and IDF x Variance unchanged.
- Leave-one-out, weights recomputed in every fold, as in that test.

## 2. Shifts
Every clip's Sa, training clips included, is moved by its own amount, uniform within **+/-3 cents**: 200 draws, seed 0
(`numpy.random.default_rng(0).uniform(-1, 1, (200, 69)) * 3`).

## 3. Margin change
For each clip, take the first and second raga of the **unshifted** run, a and b. For each draw:

change = | (score_a - score_b) shifted - (score_a - score_b) unshifted |

The same two ragas are compared before and after, so a swap between them counts in full. All 69 x 200 = 13,800 values are pooled.

## 4. Cut-offs
`numpy.percentile` with its default (linear) method on the pooled values:

| Cut-off | Percentile | Meaning |
|---|---|---|
| Name a raga (replaces 0.001) | **75th** | margin >= cut-off, else UNKNOWN |
| High confidence (replaces 0.003) | **95th** | margin >= cut-off |

## 5. Fixed with the rule
- No raga label enters the cut-offs.
- They are computed once. Nothing in this rule is changed after seeing them or the results they give.
- The 62 unseen recordings of `UNSEEN_TEST.md` are not used.

## 6. Controls, before the cut-offs are read
Stop if any fails: tracked files modified or the script uncommitted; at the present margins S72 unshifted is not 33/4/32 with right
raga first on 48, or B72 not 32/8/29 with 48; a frozen cache changes.

## 7. Reported, with no pass mark
Both cut-offs; correct / wrong / UNKNOWN and HIGH, unshifted and over the draws; how often a named answer becomes a different named
raga, or moves between named and UNKNOWN, over the draws.

## 8. Limits
The cut-offs are set and reported on the same 69 heavily inspected clips, so the results there are in-sample. They describe Sa errors of up
to 3 cents, not larger ones. A wider lead does not make an answer more accurate. Clips near a cut-off can still move between named
and UNKNOWN. The change is measured only between the unshifted top
two, so a third raga overtaking them is not covered by the cut-off (section 7 counts it when a named answer changes).

## 9. Results (2026-12-28)
Run `Tonic results/run_20261228_223946_s72_margins`, script `scripts/sandbox_s72_margins.py` at commit `52c5621`, run once.
Controls passed: B72 32/8/29 with 48 first, S72 33/4/32 with 48 first. `benchmark.py` beforehand: 25/14/31, reproduced.

**Cut-offs: name a raga 0.000236, high confidence 0.000510** (present 0.001 and 0.003). The 62 unseen recordings were not used.

S72 on the 69 clips. Draws are means with 5-95% ranges over 200 shifts within +/-3 cents. The last column is **not part of the
rule**; the script reports it for comparison, and was committed with it before the run.

| | New cut-offs | Present cut-offs |
|---|---|---|
| Unshifted correct / wrong / UNKNOWN | 44 / 14 / 11 | 33 / 4 / 32 |
| Unshifted HIGH correct / wrong | 42 / 9 | 6 / 0 |
| Correct, draws | 44.9 (43-47) | 33.1 (31-35) |
| Wrong, draws | 13.7 (11-16) | 3.9 (2-6) |
| UNKNOWN, draws | 10.4 (7-13) | 32.0 (30-34) |
| Named answer becomes another named raga | 0.4 (0-1) | 0.0 (0-0) |
| Moves between named and UNKNOWN | 5.0 (2-8) | 2.5 (0-5) |

**Observed.** The new cut-offs name far more clips and name far more of them wrongly: 44 of 58 named are correct, against 33 of 37.
"High confidence" then covers 51 clips, 9 of them wrong. Answers move more often under the shifts, not less.
**Interpretation.** A lead larger than what a small Sa error moves is not the same as a lead large enough to be right. The rule
measured only the first.
**Not done.** The rule, percentiles and shift size were not changed after the results. Any different cut-offs chosen now would be
chosen after seeing these figures, and would have to be recorded that way.

## 10. Decision after the result (2026-12-28)
The researcher kept 0.001 and 0.003 for S72, after seeing section 9. Recorded, with the departure from setting new-scale margins,
in ADR-023 (`adr.md`). This rule's cut-offs are not used.
