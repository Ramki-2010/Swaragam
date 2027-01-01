# Test on ragas the system was never taught

**Drafted 2027-01-01; approved by the researcher and completed 2027-01-02, before any pitch file of these ragas was read.** Only the 17 development ragas may be opened now. The 17 sealed ragas stay unopened unless section 4 step 4 is reached.
Data: the 34 other Carnatic ragas of Zenodo 7278506. Why: `BETTER_SCORES.md` sections 9 to 11. Removing one of our seven ragas only imitates an unknown raga.

## 1. Question
How often does each method give a name to a recording whose raga is none of the seven? Every such name is wrong.

## 2. Methods, all frozen before opening
1. **TDMS with the ratio rule, R = 0.7549** (`BETTER_SCORES.md` section 9), library of the 69 clips of v1.4.0. **Primary.**
2. **v1.5.0** with margins 0.001 / 0.003, for comparison. Added 2027-01-02: **v1.4**, because the home beta uses it.
3. TDMS with R and the 93 clips of candidate v1.6.0, both versions (first 6 minutes; complete recordings). Descriptive.

## 3. Data
- Prepared as the 62 external recordings (`scripts/sandbox_external_common.py`): published pitch and Sa, percussion solos removed. 204 recordings in each half, 12 per raga; none is among our clips.
- **Takes: the first 30 s, the first 60 s, and "full",** which here means the first 360 s, the most the system listens to. A take is refused if it holds fewer than 200 steady frames or keeps under 5% of its voiced frames, the limits of the earlier tests.
  Shares are of the takes not refused; the refused are counted. The beta's third check, at least 3 different steady notes, is **not** applied but counted: on the 62 seen recordings it refused 48 takes of 30 s, because published pitch
  rarely stays on one 10-cent step. That choice was made on refusals in seen recordings only.
- **Split by raga:** `docs/benchmark/outside_ragas_split.csv`, drawn by `scripts/outside_split.py` with seed 0. A **close relative** is a raga whose notes (every note printed in the ascent or descent; foreign notes listed only beside them left out) differ by at most one
  from those of one of our seven. Notes read 2027-01-02 from Wikipedia's "List of Janya ragas"; Purvikalyani and Sama from ragasurabhi.com. 19 are relatives: 10 in development, 9 sealed.
  *Limits:* an online list, not a printed book or a teacher; where it gives two forms (Behag, Sahana, Husseni) the one named in the file was used; shared notes are not the same as sounding alike. The list only balances the halves and splits the report.

| Development (open now) | Sealed |
|---|---|
| Relatives: Atana, Behag, Begada, Gaula, Kanada, Kambhoji, Mayamalavagowla, Sindhubhairavi, Sama, Sri | Relatives: Bilahari, Dhanyasi, Devagandhari, Husseni, Kharaharapriya, Mukhari, Reetigowla, Anandabhairavi, Sriranjani |
| Others: Khamas, Kapi, Madhyamavati, Purvikalyani, Sahana, Varali, Yadukulakambhoji | Others: Harikambhoji, Kamavardhini, Kedaragaula, Nata, Natakurinji, Senchurutti, Surutti, Shanmukhapriya |

## 4. Steps and reading
Script: `scripts/sandbox_outside_ragas.py` (`check`, `dev`, `sealed`). It first reproduces the recorded counts of the 69, the 62 and the 25, or stops.
1. **Development half, once:** share named by each method at each length; per raga; which of the seven is named; relatives and others apart. Interval: 5 to 95%, drawing ragas, not recordings (10,000 draws, seed 0).
2. **R passes** if it names at most 5% at 30 s **and** at 60 s. Then nothing is calibrated. If it also holds at full length, go to step 4 with R; if it fails only there, stop and report.
3. **If R fails at 30 or 60 s,** two rules are fitted on this half, each with one cut-off per length: the largest that names at most 5% of the development takes.
   - **A:** the same ratio as R (nearest raga over second nearest), new cut-offs.
   - **B, "none of these" set:** the full takes of the development ragas join the library. The ratio is nearest of our seven over the nearest of anything else, our second raga or an outside clip; if an outside clip is nearest of all, no name.
     A development recording never meets clips of its own raga or its own singer, and the 62 never meet clips of their own singer, so B is always judged on a raga it has not seen.
   - **Loss:** right names given by the rule against right names given by R at the same length, over the 69 (held out), the 62 and the 25 together; each set is also shown. All three have been seen.
   - **Carry-over check:** each raga is also judged with the cut-off set on the other 16. A largest-possible cut-off sits exactly at 5% on the ragas it was set on, so without this the sealed half could be spent on a coin flip.
   - **Final** if at **all three lengths** at most 5% are named, at most 5% are named in the carry-over check, and at most 10% of the right names are lost. If both rules qualify, the one that loses less at 60 s. If neither does, **the sealed half stays shut** and that is the result. No third rule is tried in this session.
4. **Sealed half, once,** with the final rule committed in `docs/benchmark/outside_rule_final.json` (the script refuses otherwise). **Passed** if at most 5% are named at each length. A share just above 5% is a fail, though within sampling error. The loss is already known from step 3.
5. Reported whatever comes out.

It says nothing direct about home singing: these are concert recordings with a known Sa. The outside clips and the 62 share one pitch method, which the 69 and the 25 do not; in rule B that can pull the 62 towards the outside clips.
The singers of the 69 and the 25 are not matched against the outside clips, which may overstate rule B's loss.

## 5. Decided by the researcher, 2027-01-02
| Point | Decision |
|---|---|
| Highest acceptable share of outside ragas that get a name | **5%**, "unknown" being preferred to a wrong guess |
| Right names that may be lost for it, on our seven ragas | **10%** |
| Opening | The development half only; the sealed half only under step 4 |
| Close relatives | Not decided by the researcher; defined in section 3 from an online list |
