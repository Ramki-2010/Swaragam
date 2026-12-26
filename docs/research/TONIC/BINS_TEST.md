# Does a histogram that fits the pitch steps give steadier results? Test rules

**Written 2026-12-26, before the run.** Authorised by the researcher the same day. BUG-024, action board item 12.
Script: `scripts/sandbox_tonic_bins.py`. In memory: no dataset, cache, setting or baseline changes. 72 bins is a recorded
decision (ADR-002); this test does not reopen it, and a change would need a new ADR.

## 1. Arms
| Arm | Histogram | Note-to-note matrices |
|---|---|---|
| B72 (current) | 72 bins, 16.67 cents | same bins |
| B60 | 60 bins, 20 cents: always two pitch steps | same bins |
| B120 | 120 bins, 10 cents: always one step | same bins |
| S72h | 72 bins, each frame spread over its own 10-cent step | current 72 bins |
| S72 | as S72h | steady notes found from the tracker's own steps, then spread the same way |

S72h is C4 of `FRAGILITY_TEST.md`, already seen: 31/5/33, 50 first. The others have not been run on these data.

## 2. Keeping the arms comparable
- The scores are dot products, which shrink as bins get narrower while the margins stay fixed. In March 2026, 96 and 120
  bins were rejected for too many UNKNOWN (`datasets.md`, L-034); that comparison did not correct for this and used the old Sa.
  Here the histogram score is multiplied by N/72 and the matrix score by (N/72)^2, and the matrix smoothing
  constant is 0.01 x (72/N)^2 so its total stays the same. All equal 1 at 72 bins.
- Everything else is unchanged: IDF x Variance, 0.8/0.2, margins 0.001 and 0.003, minimum run of 5 frames.
- Correct / wrong / UNKNOWN still depends on margins set for B72, so it is reported but not used to judge.

## 3. Procedure
Sa of each clip moved at random within +/-3 and +/-9 cents, 200 draws each, seed 0, the same draws for all arms. Two Sa sets:
v1.4.0 (correct Sa), and the old Sa on the same clips with the same repaired gate, to see whether the gain from correct Sa holds in every arm
and to measure the old Sa's own spread. Reported per arm: clips (of 69) whose top raga and outcome change against the arm's own unshifted
run; right raga first, unshifted and over the draws; correct / wrong / UNKNOWN over the draws.

## 4. Reading, fixed now
- **Judged on steadiness first:** fewest top-raga changes, at both shift sizes. Not on the highest score.
- An arm is called steadier only if its mean number of changes is below the 5th percentile of B72's at both sizes.
- A steadier arm is worth proposing only if its mean right raga first over the draws is not below B72's. If several qualify, the
  steadiest is proposed; if their 5-95% ranges of changes overlap, the simplest change among them (fewer parts altered).
- A proposal is not an adoption: that needs the researcher, an ADR, and margins set for the new scale.
- Exploratory: the same heavily inspected 69 clips. Same-song clips are not held out here.

## 5. Stops
Tree not clean; unshifted B72 on v1.4.0 is not 32/8/29 with 48 first; the generic features differ from the production ones at 72 bins; unshifted
S72h is not 31/5/33 with 50 first; a frozen cache changes.
