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
