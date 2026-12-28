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
