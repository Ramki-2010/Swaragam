# Two better ways to compare a clip with the ragas?

**Written 2027-01-01.** Script `scripts/sandbox_better_scores.py`. Nothing is adopted; the v1.5.0 score and the margins are unchanged.

## 1. How these were found (exploratory, so optimistic)
- **BC.** An agent compared four fixed similarities on recordings already seen. Replacing the dot product by the Bhattacharyya coefficient put the right raga first on 61 of the 69 (v1.5.0: 48) and
  59 of the 62 external recordings (46). Two other variants gave 53 and 57 on the 69, 51 and 53 on the 62. Reproduced in separate code before this file was written.
  Likely reason (inference): the dot product favours ragas whose model has a few tall peaks, such as Abhogi; the coefficient does not.
- **TDMS.** Time-delayed melody surfaces ([Gulati et al., ISMIR 2016](https://archives.ismir.net/ismir2016/paper/000030.pdf)) with published settings, nearest clip: 64 of the 69 in another
  agent's run. Not yet run on the 62 when this was written. It records where the melody goes 0.3 s later, so it sees movement. Choices the paper leaves open: a delay pair counts only if both ends are voiced; drum solos unvoiced.

## 2. What is fixed before the next runs
1. **The 62 external recordings:** both methods once, models or clips from the 69. Already seen for BC; new for TDMS, though these recordings are not new to the project.
2. **The new concert recordings** (`UNSEEN_TEST_2.md`), unseen by everything: BC and TDMS are added as arms 3 and 4 **before any score exists**.
   - **Reading, tightened before any score existed** (the first version called any lead "confirmed", which is too weak: one recording can decide it). **TDMS is the primary arm, BC the secondary.**
     *Confirmed*: sign test over **singers** (a singer counts as gained or lost by the net of their recordings) p < 0.05. *Consistent*: more right first than v1.5.0, but not p < 0.05. *Not confirmed*: otherwise.
     If the gain is as large as on the 62, about 25 recordings reach p < 0.05 less than half the time. Size is reported with the sign test; with about 25 recordings a real gain may still miss p < 0.05.
   - Both being tested, one success out of two is weaker evidence than it looks; both results are reported.
3. Neither has an UNKNOWN rule. Their scores are on other scales, so 0.001 / 0.003 mean nothing for them, and **no name may be given from them** until a rule exists.
4. Reported as well: whether TDMS distance or BC margin rises when the clip's own raga is removed (AUC). 0.5 is no use.

## 3. Result on the 62 external recordings (2027-01-01, rules above, run once)
Run `Tonic results/run_20270101_183712_better_scores`, commit `8c9abcc`; control passed (48 and 46).

| Right raga first | v1.5.0 | BC | TDMS |
|---|---|---|---|
| 69 clips, leave-one-out (used to find them) | 48 | 61 (14 gained, 1 lost) | 64 (18, 2) |
| 62 external | 46 | 59 (13, 0; p 0.0002; already seen for BC) | **58 (13, 1; p 0.002; first run)** |
| Bhairavi, external | 4 of 10 | 10 of 10 | 10 of 10 |
| AUC, own raga absent against present: 69 / 62 | 0.45 / 0.43 | 0.59 / 0.60 | **0.85 / 0.91** |

- **The gain from TDMS carries over to recordings it was not chosen on (observed).** The weakness in Bhairavi disappears with either method, so on this evidence it came from how clips were
  compared, not from the clips or the notes recorded (interpretation; gate Q-003 is not closed by it).
- **TDMS distance tells an absent raga from a present one (observed),** which no quantity of v1.5.0 did. "Absent" here is one of our ragas removed, not a real outside raga.
- p values assume independent recordings; several share a singer or concert, so they are too small.

## 4. An UNKNOWN rule for TDMS (fixed before it was computed on the 62 or the new recordings)
Name the raga of the nearest clip if its distance is at most **T**, otherwise answer UNKNOWN. **T is set on the 69 clips only:** the distance at which, in leave-one-out, the share of clips withheld with
their raga present equals the share named with their raga removed (the equal-error point; the midpoint between the two neighbouring distances). No other value is tried. It is then applied unchanged to the 62
external recordings and to the new ones. Script: `scripts/sandbox_tdms_unknown.py`.
- Reported: correct / wrong / UNKNOWN with the raga present; named with it removed; beside v1.5.0 (22/3/37 and 30 named on the 62).
- **Worth taking further** only if on the 62 it names more correctly than v1.5.0 **and** names fewer with the raga removed. Equal error is a neutral choice; how many wrong names are acceptable is the
  researcher's to decide before any use.
- One nearest clip decides, so a clip of a raga with more clips has more chances to be near; not corrected.

## 5. Result of the UNKNOWN rule (2027-01-01, run once)
Run `Tonic results/run_20270101_183758_tdms_unknown`. T = 0.0571, from the 69.

| | correct / wrong / UNKNOWN | named with the raga removed |
|---|---|---|
| 69 clips (T set here) | 55 / 2 / 12 (v1.5.0: 33 / 4 / 32) | 12 of 69 (39) |
| 62 external | **55 / 4 / 3** (22 / 3 / 37) | **29 of 62** (30) |

- **Far more correct names, and no useful fall in names for absent ragas.** By the letter of section 4 both conditions hold (55 > 22, 29 < 30), but 29 against 30 is no reduction. So the unknown-raga
  problem is **not solved** on these recordings.
- **The cut-off does not carry over (observed).** Only 3 of 62 were withheld against 12 of 69. The external pitch comes from another tracker on full mixes, whose surfaces may simply lie closer
  together (hypothesis). The distance still ranks absent above present (AUC 0.91), so a cut-off suited to the source could work; choosing one on these 62 would be tuning on them, and is not done.
- Thodi is named in 11 of 11 cases with its clips removed.

## 6. Two more checks, rules fixed before they were run
**6a. A few cents of error in Sa** (`scripts/sandbox_better_steadiness.py`). Steadiness was the reason for v1.5.0, so a replacement must not lose it. Every Sa moved at random within +/-3 and +/-9 cents, 100 draws each,
seed 0, same draws for v1.5.0, BC and TDMS; 62 external recordings. **Steady enough** if the mean number of first-raga changes is not above v1.5.0's at both sizes.

**6b. Takes like those at home** (`scripts/sandbox_home_like.py`). The 69 clips in leave-one-out; only the held-out clip is cut to its first 30, 60 or 120 s (or left whole) and its Sa moved by 0, +/-10, +/-20 or +/-30
cents. v1.5.0, BC and TDMS: right raga first, mean of the two directions; for TDMS also the share beyond T. Under 200 steady frames counts as not first for v1.5.0 and BC. Descriptive. Passing would not show that
home takes work (no phone, no room, no singer's own Sa); failing would be a strong warning.

## 7. Corrections (2027-01-01)
- **The AUC figures above favour TDMS.** Removing clips can only raise a nearest-clip distance, so its AUC cannot fall below 0.5 by construction, and a margin is not a distance. 0.91 against 0.43 is not like for like; the
  nearest comparison is the 0.72 of a v1.5.0-histogram distance against 0.85, both on the 69.
- **An earlier, similar idea failed.** Q-003 Phase 1-F (2026-12-13) replaced the dot product by a cosine on the old 70 clips: right raga first 40 to 41, verdict Refuted. Different Sa, features and similarity
  (BC is not a cosine) may explain the difference; not tested.
- BC was chosen from four similarities on recordings already seen; "nothing tuned" holds for its settings, not for its choice. The 62 hold no Abhogi.

### 6b result (2027-01-01, run once): the lead survives short takes and a wrong Sa; the cut-off does not
Run `Tonic results/run_20270101_184203_home_like`, commit `8139cc6`; control passed (48, 61, 64). Right raga first of 69, v1.5.0 / BC / TDMS:

| Take | Sa exact | 10 cents off | 20 cents off | 30 cents off | Beyond T, Sa exact |
|---|---|---|---|---|---|
| 30 s | 40 / 50 / 46 | 38 / 48 / 44 | 34 / 44 / 42 | 30 / 41 / 42 | 69 of 69 |
| 60 s | 37 / 51 / 55 | 40 / 49 / 54 | 39 / 46 / 51 | 34 / 44 / 47 | 69 |
| 120 s | 45 / 57 / 58 | 43 / 57 / 58 | 39 / 52 / 54 | 35 / 44 / 51 | 53 |
| full | 48 / 61 / 64 | 49 / 60 / 62 | 43 / 54 / 60 | 37 / 45 / 56 | 12 |

- **BC and TDMS lead v1.5.0 in all 16 cells (observed).** TDMS loses least when Sa is off on full takes; BC is ahead at 30 s with Sa within 20 cents.
- **T from full takes would answer UNKNOWN to every take of 30 or 60 s.** A sparse surface lies far from everything. So an UNKNOWN rule must be set for the length of take it will judge, or
  use a measure that does not grow with sparseness, such as the distance relative to the second raga.
- Same inspected clips and studio or concert sound: no evidence about home recordings.

### 6a result (2027-01-01, run once): both are steady enough by the rule
Run `Tonic results/run_20270101_184314_better_steadiness`; control passed (46, 59, 58). 62 external recordings, mean over 100 draws (5th to 95th percentile):

| Sa error | | v1.5.0 | BC | TDMS |
|---|---|---|---|---|
| +/-3 cents | first raga changes | 4.3 (2-7) | **0.8** (0-2) | 2.8 (1-5) |
| | right raga first | 46.5 (43-50) | 58.2 (57-59) | 58.4 (56-60) |
| +/-9 cents | first raga changes | 7.9 (5-12) | **1.9** (0-4) | 3.7 (1-6) |
| | right raga first | 43.7 (39-48) | 57.2 (55-59) | 58.2 (56-60) |

The lead does not depend on an exact Sa. The same seen recordings, so this is not new evidence that the lead itself is real.

## 8. On the 25 new recordings (2027-01-01)
- **Right raga first** (`UNSEEN_TEST_2.md` section 5): v1.5.0 21, BC 21, TDMS 23. By the reading of section 2: **TDMS consistent, BC not confirmed.**
- **UNKNOWN rule with T from the 69** (run `run_20270101_185702_tdms_unknown`): 22 correct, 1 wrong, 2 UNKNOWN (v1.5.0: 16 / 0 / 9). With its raga removed, 9 of 25 are still named. Compared afterwards, in a
  one-off check not in a script: v1.5.0 names 15 of those 25.
- So T carried over better to these recordings, whose pitch comes from our own tracker on a voice track, than to the 62 (29 named). That fits the idea that the pitch source matters (hypothesis, not isolated).
- **TDMS is the candidate to take forward.** BC isolates the comparison but showed no gain here.

## 9. One more UNKNOWN rule: relative distance (rule written before it was run)
Section 6b showed that a distance cut-off from full takes refuses every short one, because every distance grows when a surface is sparse. A ratio may not.
- **Value:** nearest distance of the best raga divided by the nearest distance of the second raga (0 = certain, 1 = no preference). Above the cut-off: UNKNOWN.
- **Cut-off R:** equal-error on the 69 full clips, the same method as T. One R, used unchanged everywhere.
- **Run once:** the 69 at 30, 60, 120 s and in full; the 62; the 25. The last two are already seen. Each with the clip's raga present and removed. T is shown beside it. For the 25, also v1.5.0 with the raga removed (the one-off figure of section 8, now in a script).
- **Useful** if, for the 69 at 30 and 60 s, more clips get the right name than are named with their raga removed, and on the 62 and the 25 fewer are named with the raga removed than v1.5.0 names (30 and 15), with at least as many right
  names as v1.5.0 (22 and 16). Otherwise it is recorded as failed, and no second variant is tried in this session.
Script: `scripts/sandbox_tdms_relative.py`.

### Section 9 result (2027-01-01, run once): useful by every condition set beforehand
Run `Tonic results/run_20270101_190239_tdms_relative`; R = 0.755; control passed. Recomputed with separately written code: the same counts for the 69 in full, the 62 and the 25.

| | Ratio rule: correct / wrong / UNKNOWN | Named with raga removed | v1.5.0: the same two |
|---|---|---|---|
| 69, full (R set here) | 47 / 1 / 21 | 21 of 69 | 33 / 4 / 32, 39 |
| 69, first 120 s | 34 / 2 / 33 | 17 | not run |
| 69, first 60 s | 34 / 2 / 33 | 15 | not run |
| 69, first 30 s | 20 / 2 / 47 | 12 | not run |
| 62 external (seen) | **48 / 1 / 13** | **16 of 62** | 22 / 3 / 37, 30 |
| 25 new (seen) | **20 / 0 / 5** | **3 of 25** | 16 / 0 / 9, 15 |

- **Observed:** about twice as many right names as v1.5.0 on the 62 and about half as many names for a removed raga, with one cut-off for all sources and lengths. The fixed cut-off T failed on both counts.
- **Limits.** This is the third rule tried this day for unknown ragas (after section 4 and `UNKNOWN_RAGA.md`), and the 62 and 25 were already seen, though R was not set on them. Removing one of seven known ragas only
  imitates an unknown raga. About one in four clips of a removed raga on the 62 is still named, most for Thodi (6 of 11). Short takes are cut from the same 69 studio and concert clips.
- **Next:** freeze R and test it once on real outside ragas (work plan 2.1 and 2.2). **Done 2027-01-02** (`OUTSIDE_RAGAS_DRAFT.md` section 6): R names 7, 12 and 20% of them at 30 s, 60 s and full length, against 44, 45 and 36% for v1.5.0.
  So one cut-off does not serve all lengths, and 5% is not reached. On the other 17 ragas (section 8 there) R names 10, 16 and 33% against 46, 33 and 34%: the advantage holds on short takes and disappears at full length.

## 10. The ratio rule with a wrong Sa and with 93 clips (rule written before it was run)
R stays 0.755. **(a)** The 69 (held out), at 30 s, 60 s and in full, and the 62 in full, with the Sa of the clip moved by 0, +/-10, +/-20, +/-30 cents (mean of both directions): correct, wrong, UNKNOWN, and named with raga removed.
**(b)** The 69 and the 62 with the library of 93 clips, new recordings of the held-out clip's song left out. Descriptive. A wrong Sa is dangerous if *wrong* names rise, harmless if only UNKNOWN does. Script: `scripts/sandbox_tdms_relative_more.py`.

### Section 10 result (2027-01-01, run once): a wrong Sa mostly gives UNKNOWN, not a wrong name
Run `Tonic results/run_20270101_190424_tdms_relative_more`; controls passed. Correct / wrong / UNKNOWN, then named with raga removed:

| Sa off by | 69, first 30 s | 69, first 60 s | 69, full | 62, full |
|---|---|---|---|---|
| 0 | 20 / 2 / 47, 12 | 34 / 2 / 33, 15 | 47 / 1 / 21, 21 | 48 / 1 / 13, 16 |
| 10 cents | 19 / 2 / 48, 11.5 | 32 / 1 / 36, 12 | 45 / 0.5 / 23.5, 20.5 | 40 / 1 / 21, 15 |
| 20 cents | 14.5 / 1 / 53.5, 8.5 | 25.5 / 2 / 41.5, 11 | 38 / 0.5 / 30.5, 16 | 34 / 1.5 / 26.5, 17 |
| 30 cents | 11.5 / 0.5 / 57, 5 | 19 / 1 / 49, 10 | 31 / 1 / 37, 14 | 27.5 / 2 / 32.5, 19 |

Library of 93 clips: the 69 give 49 / 1 / 19, 17 named with raga removed (69 alone: 47 / 1 / 21, 21); the 62 give 48 / 0 / 14, 13 (48 / 1 / 13, 16).

- **Wrong names stay at 2 or fewer in every cell (observed).** An Sa wrong by a whole note, such as singing near Pa, was not tested.
- At 30 s the rule is unsure of most clips. A minute is clearly better (34 right against 20).
- The larger library is slightly better on both sets; no test of significance was made.

## 11. Is TDMS only recognising the same song, singer or kind of recording? (rule written before it was run)
A nearest-clip method could match the song or the singer instead of the raga. An agent reported 62 of 69 with the same song left out and 58 with the same source group left out, without a kept script.
The 69 clips, held out; for each, also leave out of the whole library every clip with **(a)** the same song, **(b)** the same singer, **(c)** either, **(d)** the same source group (Saraga, Varnam, unestablished; the hardest, since the
match must then cross sources). Labels `docs/benchmark/groups_v140.csv`; unknown songs or singers match nothing, so (a) to (c) can miss some. **Control:** the same number of clips left out at random, from the same ragas, 200 draws, seed 0.
Reported: right raga first, and correct / wrong / UNKNOWN with R = 0.755. Below the control's 5% point means the shared song, singer or source helps the score. A raga with no clip left counts as not first. Script: `scripts/sandbox_tdms_leakage.py`.

### Section 11 result (2027-01-01, run once): mostly the raga, with a small lean on shared material
Run `Tonic results/run_20270101_190601_tdms_leakage`; control passed.

| Left out | Right raga first (random control, 5 to 95%) | Correct / wrong / UNKNOWN (control for correct) |
|---|---|---|
| nothing | 64 | 47 / 1 / 21 |
| same song (25 clips affected) | 62 (60-64) | 43 / 1 / 25 (43-47) |
| same singer (50) | 63 (63-64) | 46 / 1 / 22 (46-48) |
| either (50) | 61 (60-63) | 42 / 1 / 26 (43-47) |
| same source group (69) | 58 (57-63) | 39 / 0 / 30 (40-47) |

- **Ranking stays within what losing that many clips costs anyway.** With every clip of the same source gone, 58 is still above v1.5.0 with all clips (48).
- **The number named is one below the control's 5% point in two rows**, so shared songs, singers or sources seem to help the rule feel sure of some clips. Small; 20 songs have no label, so more may be hidden.
