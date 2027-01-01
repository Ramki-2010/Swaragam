# Session report, 2 January 2027, second part

**In short:** the final "don't know" rule was tried once on the 17 sealed ragas and **failed**: it gives a false name to 7.0, 5.9 and 7.8% of recordings where 5% was allowed. So no TDMS decision record was drafted. Everything else in the plan is done, except where section 4 says otherwise.

## 1. Verified: code and test outputs
| Plan | Result | Where |
|---|---|---|
| A | Merged and pushed to `main`, no force. **The first GitHub test run failed;** two old scripts ran their analysis on import. Fixed, pushed, second run passed: 26 tests | commits `8a58b4f`, `fd42db2`; GitHub runs 53187828659 (failed), 53188297509 (passed) |
| A | `apply_fixes.py` stops unless told otherwise; protocol no longer names the retired environment; licence letter final, not sent; board run logged as exploratory | commit `77e316b` |
| B | Rule B tightened on the 17 development ragas, rule for 30 to 360 s, committed before the sealed half was opened | commit `4a459eb`, `TONIC/OUTSIDE_RAGAS_DRAFT.md` s.7 |
| B | **Sealed test, once: FAILED** at all three lengths. A recount with separate code gives the same numbers | commit `47ea747`, same file s.8 |
| C | Two real phone recordings through the running beta: Sa measured, answer "not sure", same as without the server. v1.4 stays live | `TONIC/BETA.md`, last section |
| C | **The three-note check refuses too much:** 8% and 4% of 60 s takes, 24% and 22% of 30 s takes of trained singers | same |
| C | Pilot intake tool; tried with synthetic recordings | `scripts/home_pilot_intake.py`, `TONIC/HOME_PILOT.md` s.8 |

Sealed result beside the others (false names on 17 unseen ragas):
| | 30 s | 60 s | Full |
|---|---|---|---|
| Rule B | 7.0% | 5.9% | 7.8% |
| TDMS with R | 9.5% | 16.2% | 32.8% |
| v1.5.0 | 46.2% | 33.3% | 34.3% |
| v1.4, the home beta | 48.7% | 39.2% | 39.2% |

One raga, Sriranjani (Abhogi plus one note), makes up 6, 6 and 7 of rule B's 14, 12 and 16 false names.

## 2. Exploratory: recordings seen before, nothing adopted
- **v1.7.0 draft:** 16 of the 25 clips without a licence have a replacement under CC BY-NC; 9 do not, 5 of them Bhairavi. Hindolam, Purvikalyani, Varali, Kharaharapriya and Behag reach 5 singers and 5 songs; Khamas, Reetigowla, Hamsadhwani and Mayamalavagowla do not.
  The three corrections you listed are already in v1.4.0 (`DATASET-NEXT/V170_STAGING_DRAFT.md`).
- **Bhairavi "sink":** one 40-minute recording, *Raksha Bettare*, causes 19 of the 21 extra false names, and only as a whole. Library clips should all have one length, 6 minutes at most (`TONIC/LENGTH_DIAGNOSTIC.md` s.1).
- **Longer takes:** the method itself improves with length; the fixed cut-off is what fails. No rule tried recovers the lost right names at 5%. One that corrects for length is simple and close to rule B, but does not carry over at three lengths (s.2-3).
- **Saveri:** not sung with Thodi's lower ga and ni in any of 24 recordings. The hypothesis is not supported; one control was borderline and "going down" could not be measured (Q-003 log).
- **BUG-025:** correcting it changes no count of right ragas. TDMS does not use it.

## 3. Decisions made without asking
- **The carry-over check rounds up.** A first version rounded down and "passed" 30 s without tightening anything.
- **Takes of 30 to 60 s are scored on their first 30 s,** because interpolation failed at 45 s.
- The gate was set at 30, 60 and 360 s before opening; other lengths were only reported. The chance of passing was put at about half beforehand.
- The fix for the failed GitHub run was pushed to `main`, as part of "verify it passes". Nothing later was pushed.
- The canonical v1.3.2 script also runs on import; it was left alone and the tests no longer import it.
- No subagent was used.

## 4. Not done or not verified
- Choosing a file in the browser itself: still untried, it needs an approval at the computer.
- Board entry: incomplete. The hashes are in `provenance_entry.md` of the package, which I am not allowed to read.
- No new audio downloaded; singers' and songs' names come from the collection, no raga label was checked against a second source.
- No home singer was tested.

## 5. Decisions for the researcher
1. **Unknown ragas.** (a) Stop here and use the "is it one of these seven?" question in the beta, as now. (b) Add the close relatives (first Sriranjani) to the "none of these" set or the library, and find new sealed ragas first; this data set has none left. My advice is (b), with ragas outside the 34 already seen, such as Hindolam, kept back as the new test.
2. **v1.7.0:** approve, change or drop the clip list; whether Bhairavi may shrink to 6 clips.
3. **Three-note check:** keep it and ask for a minute, or allow a wider band per note.
4. **BUG-025:** close it?
5. **Letter to MTG:** send it, text in `Q-004/LICENCE_PREP.md` s.16. **Pilot:** fill section 6 of `TONIC/HOME_PILOT.md`. **Board entry:** append the package's `provenance_entry.md`.
6. **Push** the branch `auto/2027-01-02-sealed-gate`?
