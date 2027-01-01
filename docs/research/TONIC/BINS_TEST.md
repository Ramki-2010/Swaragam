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

## 6. Results (2026-12-26)
Run `Tonic results/run_20261226_233322_bins`, commit `b8d7ae9`; all controls passed. A first attempt stopped on an array shape in the
feature check, before any result. Values are means over 200 draws with 5-95% ranges, correct Sa:

| Arm | Unshifted c/w/U, first | Top raga changes, +/-3 | +/-9 | Outcome changes, +/-3 | +/-9 | Right raga first, +/-3 | +/-9 |
|---|---|---|---|---|---|---|---|
| B72 | 32/8/29, 48 | 11.5 (7-16) | 13.2 (9-18) | 15.2 (9-22) | 17.0 (11-23) | 46.6 (43-50) | 45.9 (41-50) |
| B60 | 34/4/31, 44 | 8.1 (5-11) | 9.8 (6-13) | 7.1 (4-11) | 8.3 (5-13) | 47.6 (45-51) | 48.4 (46-51) |
| B120 | 26/7/36, 40 | 15.1 (9-21) | 17.1 (12-22) | 16.2 (9-23) | 17.8 (12-25) | 39.4 (36-43) | 39.3 (35-43) |
| S72h | 31/5/33, 50 | 6.0 (2-10) | 9.4 (6-13) | 5.9 (2-11) | 9.6 (5-15) | 48.4 (46-51) | 47.0 (44-51) |
| **S72** | 33/4/32, 48 | **5.0 (2-7)** | **8.7 (5-13)** | 2.5 (0-5) | 7.7 (4-12) | 48.1 (46-50) | 47.4 (45-50) |

**Reading by section 4.** B72's 5th percentiles are 7 and 9. Only **S72** is below both (4.95 and 8.65; the second narrowly), and its
mean right raga first is not below B72's. **S72 is the arm to propose.** B60 (8.1, 9.8) and S72h (6.0, 9.4) do not qualify at both sizes.
**B120 is worse:** bins that match the step exactly still jump by a whole bin when Sa moves, so fitting the step is not enough;
spreading the frames is what helps. The rule added to L-060 earlier today is corrected accordingly.

**Correct against old Sa (observed).** Right raga first over the +/-9 draws, correct against old Sa: B72 45.9 (41-50) against 37.3 (33-41); S72
47.4 (45-50) against 38.0 (35-41). With the same shifts, the gain is 8.6 clips (3 to 15) for B72 and 9.4 (5 to 13) for S72. The gain from correct Sa
is larger than the spread from tiny shifts, in both.

**Limits.** S72 is steadier, not more accurate: its right-raga-first range overlaps B72's. About 9 of 69 top ragas still change at +/-9 cents. Bhairavi
stays at 3 of 11. Everything was developed and judged on the same 69 inspected clips, and Saraga holds only about three
unused recordings in our ragas (metadata count, name matching). Unseen recordings must come from elsewhere before S72 is adopted.

**Update 2026-12-26:** S72 was then confirmed on 62 unseen recordings (`UNSEEN_TEST.md`). Still not adopted.

**Update 2027-01-01:** adopted as v1.5.0 on 2026-12-29 (ADR-023). Also, "spreading the frames is what helps" above is too exclusive: B60, which
does not spread them, reduced the changes as well, though not enough at both sizes.
