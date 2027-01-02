# Length of library clips and of takes (2027-01-02, exploratory)

Asked for by the researcher (side quests 2 and 3 of 2 January), run after the sealed test. Only the 17 development ragas and recordings of our seven; all seen before, so this explains, it does not test.
Script: `scripts/sandbox_length_diagnostic.py`. Nothing is adopted.

## 1. Why complete recordings in the library brought more false names
Names given to the 204 outside takes by TDMS with rule R, by how much of the 24 added recordings is in the library:
| Library | False names | of these Bhairavi |
|---|---|---|
| 69 clips only | 41 | 8 |
| + first 6 min | 33 | 7 |
| + first 12 min | 40 | 14 |
| + first 18 min | 44 | 17 |
| + complete | 54 | 25 |
| + complete, without *Raksha Bettare* | 35 | - |

- **Observed: one recording does it.** The only Bhairavi among the 24, *Raksha Bettare* (Shruthi Bhat, 7 windows), is the nearest clip in 23 of the 54 cases. Made complete alone, it adds 19 of the 21 extra names. Three Saveri recordings add 2 or 3 each.
- **Observed: no single passage does it, only the joined recording.** Any single 6-minute window of it gives 33 to 39 names; all seven joined give 52. Drawing a random 6-minute window for each of the 13 long recordings gives 31 to 40 (20 draws), against 33 for the first window.
- **The mechanism is not established.** *Hypothesis:* a long recording's surface fills in and comes close to many things. Support is weak: this one widens only from 8704 to 9103 effective cells (median of the 24: 7124 to 7766).
- **All this rests on one recording.** The other 23 made complete raise false names only from 33 to 35.
- **Not established:** whether tanam or kalpanaswara passages play a part. The collection marks no sections; the window test speaks against a single passage being the cause.
- Each 6-minute window as its own entry (90 entries): 41 false names.

What it does for our own ragas (correct / wrong / no name):
| Library | 69 clips | 62 outside recordings of our ragas |
|---|---|---|
| + first 6 min | 49 / 1 / 19 | 48 / 0 / 14 |
| + complete | 53 / 1 / 15 | 52 / 0 / 10 |
| + complete, without *Raksha Bettare* | 52 / 1 / 16 | 51 / 0 / 11 |
| windows as own entries | 51 / 0 / 18 | 48 / 0 / 14 |

**Cautious proposal for the library (for the researcher): one clip length for all, at most 6 minutes each.** It costs about 4 right names in each group (53 to 49 and 52 to 48). Leaving out *Raksha Bettare* would look better still, but choosing a clip by this result would be tuning.

## 2. Why rule R names more outside ragas as takes get longer
| Take | Outside: nearest / second / ratio | Ours: nearest / second / ratio | Ours told from outside (AUC) | Outside under R |
|---|---|---|---|---|
| 30 s | 0.211 / 0.242 / 0.91 | 0.168 / 0.210 / 0.86 | 0.63 | 6.6% |
| 60 s | 0.132 / 0.151 / 0.90 | 0.104 / 0.137 / 0.78 | 0.69 | 12.3% |
| 120 s | 0.085 / 0.104 / 0.89 | 0.067 / 0.093 / 0.76 | 0.73 | 16.7% |
| 180 s | 0.073 / 0.086 / 0.88 | 0.056 / 0.080 / 0.69 | 0.78 | 13.2% |
| 240 s | 0.067 / 0.079 / 0.87 | 0.048 / 0.075 / 0.67 | 0.79 | 18.1% |
| 360 s | 0.060 / 0.072 / 0.87 | 0.041 / 0.065 / 0.63 | 0.82 | 20.1% |

(Medians; AUC = chance that a take of ours has the lower ratio; 0.5 is guessing.)
- **Observed: the method gets better with length, not worse.** What goes wrong is the fixed cut-off: every distance shrinks with length, and the ratio with it.
- *Interpretation:* a short take carries a distance that comes only from its shortness. It is in both distances and pushes the ratio towards 1, which hides outside ragas and our own alike.

## 3. Other rules at no more than 5%, named and carried over
Right / wrong names on our 156 takes, each rule tightened until both shares are at most 5%:
| Take | R (limit not met) | Ratio | Ratio + similarity floor | "None of these" set (B) | B + floor |
|---|---|---|---|---|---|
| 30 s | 28 | 20 / 3 | 24 / 5 | 24 / 5 | 22 / 2 |
| 60 s | 64 | 46 / 4 | 49 / 2 | 47 / 5 | 43 / 4 |
| 120 s | 74 | 53 / 1 | 52 / 0 | 65 / 2 | 57 / 3 |
| 180 s | 97 | 58 / 0 | 71 / 0 | 72 / 1 | 66 / 1 |
| 240 s | 101 | 68 / 0 | 61 / 0 | 73 / 0 | 84 / 2 |
| 360 s | 115 | 76 / 0 | 71 / 0 | 88 / 1 | 94 / 2 |

- **A similarity floor does not help reliably:** better at some lengths, worse at others. With 24 comparisons on seen data, the best cells mean little.
- **Length-normalised ratio, (d1 - b) / (d2 - b) with b = 2.24 / seconds and one cut-off, 0.608:** 4.6 / 4.9 / 5.4 / 3.9 / 5.4 / 5.4% named and 27 / 52 / 60 / 66 / 75 / 85 right at the six lengths. That is close to rule B with one cut-off and no "none of these" set.
  **But carried over to ragas it was not set on it names 3.6 / 4.9 / 6.9 / 4.4 / 5.9 / 5.9%,** over the limit at three lengths. An idea to try, not a solution.
- **None of these recovers the right names R gives while staying at 5%.** Rule B, the best founded of them, failed on the sealed ragas (`OUTSIDE_RAGAS_DRAFT.md` s.8). A further test needs outside ragas nobody has opened, and this data set has none left.

## 4. Decided, 2027-01-02
The researcher adopted the cap proposed in section 1: **no clip in the TDMS library is longer than 6 minutes.** `scripts/sandbox_outside_ragas.py` checks the 69 clips; its old comparison with complete recordings is kept to reproduce earlier results. A library with further clips needs the same check when it is built. The 69 clips of v1.4.0 already meet it; the version of candidate v1.6.0 with complete recordings (`manifest_v160_full_candidate.csv`) does not and is no longer a candidate for the library.
