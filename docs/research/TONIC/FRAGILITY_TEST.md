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

## 6. Results (2026-12-26)
Run `Tonic results/run_20261226_232811_fragility`, commit `d953f02`; all controls passed. A first attempt stopped at the scorer
check, before any result: 32-bit dyads moved margins by up to 1.6e-8. Fixed with 64-bit; the check was not loosened.

Clips (of 69) that change, mean and 5-95% range over 200 draws:

| Condition | Outcome, +/-1 | Outcome, +/-3 | Outcome, +/-9 | Top raga, +/-3 | Top raga, +/-9 |
|---|---|---|---|---|---|
| C0 everything, current histogram | 0.7 (0-1) | 15.2 (9-22) | 17.0 (11-23) | 11.5 (7-16) | 13.2 (9-18) |
| C1 histogram, not dyads | 0.6 (0-1) | 11.6 (7-18) | 12.9 (8-18) | 8.3 (4-13) | 9.4 (5-13) |
| C2 dyads only | 0.0 (0-0) | 7.3 (4-11) | 9.8 (7-14) | 3.7 (2-6) | 5.0 (2-8) |
| C3 weights fixed | 0.4 (0-1) | 14.9 (9-21) | 18.7 (12-25) | 9.5 (5-14) | 12.0 (7-17) |
| C4 everything, spread histogram | 0.8 (0-2) | 5.9 (2-11) | 9.6 (5-15) | 6.0 (2-10) | 9.4 (6-13) |
| C5 spread histogram, not dyads | 0.3 (0-1) | 1.8 (0-3) | 5.5 (3-9) | 2.5 (1-4) | 5.3 (3-8) |

C0 under +/-9 cents (5-95%): correct 27-36, wrong 3-10, UNKNOWN 26-36, right raga first 41-50. Median top-two margin 0.00115,
against the 0.001 cut-off and a median margin change of 0.00043 (+/-3) and 0.00047 (+/-9).

**Reading by section 4.**
- **H1 grid: supported.** Spreading the steps cuts outcome changes from 15.2 to 5.9 at +/-3 cents (histogram alone: 11.6 to 1.8) and
  from 17.0 to 9.6 at +/-9.
- **H2 dyads: a second contributor**, not the main one: alone they change about half as many as C0. They use the same bins.
- **H3 weights: not supported.** Fixing them changes little.
- **H4 thin margins: supported.** The typical margin is barely above the cut-off, and a 3-cent shift moves it by over a third.

**Why 1 cent does nothing and 3 cents does (checked on the files after the run).** With 10-cent steps and 16.67-cent bins, the
histogram can only change when Sa moves far enough for a step to cross a bin edge, and this recurs every 3.33 cents. The
67 drone clips sit 1.3 cents from an edge one way and 2.0 the other. **Correction:** notes written earlier today said shifts of
"about 1 cent" flip outcomes. The median difference between the two runs was 1.3 cents, but shifts within +/-1 cent change
almost nothing; a few cents do.

**What it means (interpretation).** A leave-one-out score of this system carries a spread of roughly +/-4 or 5 correct clips from
Sa differences nobody can hear. v1.4.0 (32) and T3 (36) are inside it. With corrected Sa, right raga first stays at 41-50, above the 39 of
the old Sa; the old version's own spread was not measured, so that is not a formal comparison.

**Not claimed.** C4 unshifted gives 31/5/33, right raga first 50. By section 4 that is no reason to adopt it. Part of the change
remains with the spread histogram, mostly when dyads also move; its cause was not separated further.
