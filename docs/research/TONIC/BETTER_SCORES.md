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
   - **BC is confirmed there** if it puts the right raga first on more recordings than v1.5.0. TDMS likewise. Size is reported with the sign test; with about 25 recordings a real gain may still miss p < 0.05.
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
