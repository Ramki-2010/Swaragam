# Why do tiny Sa changes flip so many outcomes? Test rules

**Written 2026-12-26, before the run.** Authorised by the researcher the same day. Action board item 12, L-060.
Script: `scripts/sandbox_tonic_fragility.py`. Diagnosis only: no dataset, cache, setting or baseline changes.

## 1. What is already known
- v1.4.0 and arm T3 differ in Sa by a median of 1.3 cents on 43 clips; 19 of 69 outcomes differ
  (`CORRECTED_VERSION_DRAFT.md`). That is one pair of runs, not a measured spread.
- Looked at before writing this: every voiced frame of all 69 clips lies on a 10-cent grid (the pitch tracker's
  step). The histogram bins are 16.67 cents wide, so each bin holds one or two grid steps, depending on Sa.

## 2. Hypotheses
- **H1 grid:** the 10-cent steps meeting 16.67-cent bins make the pitch histogram jump under tiny Sa shifts.
- **H2 dyads:** the note-to-note matrices, built from the same bins, jump.
- **H3 weights:** the IDF x Variance weights, recomputed from every fold's models, spread one clip's change to others.
- **H4 thin margins:** the scores of the top two ragas are so close that any small change flips the decision.
  H4 can hold together with any of the others.

## 3. Method
v1.4.0 features. Each clip's Sa is moved by its own random amount, uniform within +/-1, +/-3 or +/-9 cents (9 is about the
largest real difference seen), 200 draws each, seed 0, the same draws for every condition. The repaired gate does not depend on Sa.

| Condition | What the shift reaches | Histogram |
|---|---|---|
| C0 | histogram, dyads, weights | current |
| C1 | histogram and weights; dyads fixed | current |
| C2 | dyads only | current |
| C3 | histogram, dyads; weights fixed at their unshifted values | current |
| C4 | histogram, dyads, weights | each frame spread evenly over its own 10-cent step |
| C5 | histogram and weights; dyads fixed | spread, as C4 |

Each condition is compared with its own unshifted run. Reported: mean and 5-95% range of clips (of 69) whose outcome changes
and whose top raga changes; range of correct / wrong / UNKNOWN and right raga first; median change of the top-two margin
against the median margin and the 0.001 cut-off.

## 4. Reading, fixed now
- H1 is supported if C4 and C5 change clearly fewer clips than C0 and C1. H2 if C2 alone changes nearly as many as C0. H3 if
  C3 changes clearly fewer than C0. H4 if the median margin is of the same order as the median margin change.
- No numeric threshold: the numbers are reported as they are. If nothing reduces the changes, the cause is **not established**.
- **C4's score is not a reason to adopt it.** Changing the histogram is a method change that needs its own approved test.

## 5. Stops
Tree not clean; unshifted C0 is not 32/8/29 with 48 first; the fast scorer differs from the standard one in any outcome, or
in a margin by more than 1e-9; recomputing the gate for one shifted draw does not give the same features; a frozen cache changes.
