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

## 6. Result, development half (2027-01-02, run once): no rule meets the limits; the sealed half stays shut
Run `Tonic results/run_20270102_001537_outside_dev`, commit `edae340`; every control passed. Recounted with separately written code (`scripts/sandbox_outside_recheck.py`): the same counts for R, A and B.
Not recounted: v1.4, v1.5.0, the 93-clip libraries and the carry-over check.

**Outside ragas given a name** (always wrong; 5 to 95% over ragas):

| Method | First 30 s (196 takes) | First 60 s (203) | Full, up to 360 s (204) |
|---|---|---|---|
| v1.4 (home beta) | 89 = 45.4% (37 to 55) | 99 = 48.8% (38 to 59) | 77 = 37.8% (26 to 51) |
| v1.5.0 | 87 = 44.4% (36 to 53) | 91 = 44.8% (35 to 55) | 73 = 35.8% (27 to 46) |
| **TDMS, R = 0.7549** | 13 = **6.6%** (4 to 10) | 25 = **12.3%** (8 to 17) | 41 = **20.1%** (13 to 28) |
| TDMS, R, 93 clips, first 6 minutes | 9 = 4.6% | 24 = 11.8% | 33 = 16.2% |
| TDMS, R, 93 clips, complete | 9 = 4.6% | 24 = 11.8% | 54 = 26.5% |
| Rule A (fitted here) | 9 = 4.6% | 10 = 4.9% | 10 = 4.9% |
| Rule B (fitted here) | 9 = 4.6% | 10 = 4.9% | 10 = 4.9% |

**Our seven ragas, same lengths:** right / wrong names of 156 takes (the 69, 62 and 25 together, all seen):

| Method | 30 s | 60 s | Full |
|---|---|---|---|
| v1.4 | 51 / 20 | 59 / 14 | 72 / 11 |
| v1.5.0 | 49 / 20 | 61 / 13 | 71 / 7 |
| TDMS, R | 28 / 3 | 64 / 6 | 115 / 2 |
| Rule A | 23 / 3 | 50 / 4 | 83 / 0 |
| Rule B | 25 / 7 | 50 / 5 | 88 / 1 |

**The conditions of section 4, step 3:**

| | 30 s | 60 s | Full | Limit |
|---|---|---|---|---|
| A: right names lost against R | 17.9% | 21.9% | 27.8% | 10% |
| B: right names lost against R | 10.7% | 21.9% | 23.5% | 10% |
| A: named, carry-over check | 10 of 196 (5.1%) | 11 of 203 (5.4%) | 12 of 204 (5.9%) | 5% |
| B: named, carry-over check | 10 of 196 (5.1%) | 10 of 203 (4.9%) | 11 of 204 (5.4%) | 5% |

- **R fails** at 30 s and at 60 s, so A and B were fitted. **Neither qualifies** at any length. By the rule fixed beforehand nothing is final, and the 17 sealed ragas were **not opened**.
- **Observed: TDMS with R names far fewer unknown ragas than v1.5.0** on real outside ragas, not only on imitated ones: about a seventh as many at 30 s, a quarter at 60 s, a little over half at full length. At full length it also gives more right names (115 against 71).
  At 30 s the price is high: 28 right names against 49.
- **Observed: the longer the take, the more unknown ragas R names** (6.6, 12.3, 20.1%). One cut-off does not serve every length. Section 9 of `BETTER_SCORES.md` suggested that it did; that held for imitated unknown ragas only.
- **Observed: rules A and B miss the limits, but at full length they beat v1.5.0 on both counts:** 83 and 88 right names against 71, with 4.9% of outside recordings named against 35.8%. Their cut-offs were set on these same outside recordings;
  with the cut-off set on the other ragas the share is 5.9% and 5.4%.
- **Which ragas:** for TDMS at full length relatives are named more often (32 of 120) than others (9 of 84); Begada and Gaula most (7 of 12 each). For v1.5.0 that divide is weaker (45 of 120, 28 of 84): it named all 12 Behag recordings and 7 of 12 in Varali.
- **Complete recordings in the library** named more outside recordings (54) than the 69 alone (41), most as Bhairavi. This weighs against the preference for the complete version in `DATASET_V160_DRAFT.md` section 7. One comparison, no significance test.

**Looked at after the result, so descriptive only:** if exactly 10% of R's right names may be lost, A names 10, 18 and 30 and B names 9, 17 and 23 of the 196, 203 and 204 outside takes (30 s, 60 s, full): 5%, 8 to 9%, 11 to 15%. So the two limits cannot be met together
with these two rules, except perhaps at 30 s.

**Limits.** 17 ragas, concert recordings, known Sa, published pitch. R's right names are the yardstick for the loss; against v1.5.0's right names A and B lose nothing at full length (the limit was not defined that way, and is not being redefined here).
The development half is now seen.

**For the researcher.** Three ways on: (1) accept about 20 to 25% fewer right names for 5% false names; (2) allow about 10 to 15% false names for 10% fewer right names; (3) look for a better rule on the development half. Each needs a new decision before the sealed half may be opened.
For (1) that includes the carry-over check, which this text added and the researcher did not set: B exceeds 5% there at 30 s and at full length, A at every length. Cut-offs exist only for takes of 30 s, 60 s and 360 s; lengths between have none.

## 7. Final rule for the sealed half (2027-01-02, written and committed before it was opened)
**Decided by the researcher after section 6:** option (1), rule B, with the 69 clips; tighten it until the carry-over check is at most 5% at 30, 60 and 360 s; give every length from 60 to 360 s a rule. This replaces the 10% limit on lost right names for this rule.
Parameters: `docs/benchmark/outside_rule_final.json`, fitted on the development half only by `scripts/sandbox_outside_ruleb.py`.

- **Tightening:** at each fitted length the cut-off names the largest number of development takes for which both the named share and the carried-over share are at most 5%. In the carry-over check the number allowed is rounded **up**. A first version rounded down and "passed" 30 s with an unchanged cut-off; it was dropped.
- **Lengths:** fitted at 30, 60, 120, 180, 240 and 360 s. **60 to 360 s:** linear interpolation. **30 to 60 s:** score the first 30 s, because interpolation failed at 45 s (5.9% named, 6.4% carried over). Under 30 s no name; beyond 360 s the first 360 s.

| Development half | 30 | 60 | 90 | 120 | 150 | 180 | 210 | 240 | 300 | 360 s |
|---|---|---|---|---|---|---|---|---|---|---|
| Cut-off | 0.843 | 0.828 | 0.835 | 0.841 | 0.851 | 0.861 | 0.856 | 0.850 | 0.859 | 0.867 |
| Named, % | 4.1 | 4.4 | 2.5 | 4.4 | 2.9 | 3.9 | 2.9 | 3.9 | 2.9 | 3.4 |
| Carried over, % | 4.6 | 4.9 | 3.0 | 4.9 | 3.4 | 4.9 | 4.4 | 4.9 | 3.4 | 3.9 |
| Right names on our ragas (R) | 24 (28) | 47 (64) | 64 (73) | 65 (74) | 65 (88) | 72 (97) | 69 (98) | 73 (101) | 81 (108) | 88 (115) |
| Lost against R, % | 14 | 27 | 12 | 12 | 26 | 26 | 30 | 28 | 25 | 23 |

90, 150, 210 and 300 s are interpolated and were not fitted.

**The gate:** at most 5% of the sealed takes named at **each of 30, 60 and 360 s**. The other lengths are reported and decide nothing. One run; no change afterwards, whatever comes out.
**What to expect:** drawing 17 ragas with replacement from the development half, about half of the draws (51%) pass at all three lengths. So a fail would not show that the rule is bad, and a pass would not show that the true rate is under 5%.

## 8. Result, sealed half (2027-01-02, run once): the gate FAILED
Run `Tonic results/run_20270102_010424_outside_sealed`, commit `4a459eb`; controls passed. R and rule B recounted with separate code (`scripts/sandbox_outside_recheck.py sealed`): the same counts.

| Sealed half, share named (always wrong) | 30 s (199 takes) | 60 s (204) | Full (204) |
|---|---|---|---|
| **Rule B, final** | **14 = 7.0%** (3 to 13) | **12 = 5.9%** (2 to 11) | **16 = 7.8%** (2 to 15) |
| Limit | 5% | 5% | 5% |
| TDMS, R | 19 = 9.5% | 33 = 16.2% | 67 = 32.8% |
| v1.5.0 | 92 = 46.2% | 68 = 33.3% | 70 = 34.3% |
| v1.4 (home beta) | 97 = 48.7% | 80 = 39.2% | 80 = 39.2% |

Between the gate's lengths (reported, not part of the gate) rule B names 5.4% at 90 s, 6.9 at 120, 8.3 at 150, 10.3 at 180, 9.8 at 210, 7.8 at 240 and 8.8 at 300.

- **Verdict, fixed beforehand: failed at all three lengths.** Nothing is adopted, no TDMS ADR is drafted, and nothing was changed after the run. Both halves are now seen; **no unopened outside raga is left in this data set.**
- **Observed:** rule B misses the limit by 1 to 3 points, and the 5 to 95% ranges include 5%. It still names about a fifth to a seventh as many unknown recordings as v1.5.0.
- **Observed:** one raga carries much of it. Sriranjani gets a name in 6, 6 and 7 of its 12 recordings. By section 3 its notes are Abhogi's plus one (N2), and Abhogi is the name most often given (7, 7 and 9 times). Removing it after the fact would not turn the fail into a pass and is not done.
- **Observed, and worse than section 6 suggested: R alone is no better than v1.5.0 at full length here** (32.8 against 34.3%). The advantage of R at full length on the development half did not carry over; at 30 and 60 s it did.
- *Interpretation:* an outside raga that differs from one of ours by a single note is the hard case, and a "none of these" set helps only if something like it is in the set.

**Corrections to section 8, 2027-01-02, same day** (the text above is left as written):
1. "Removing it after the fact would not turn the fail into a pass" is **wrong**. Without Sriranjani rule B names 8 of 187 (4.3%), 6 of 192 (3.1%) and 9 of 192 (4.7%), all under 5%. This is known only after the fact and changes nothing: the gate was set on all 17 ragas and **failed**. It shows how much the result hangs on one raga.
2. "About a fifth to a seventh as many" should read **about a quarter to a seventh** of v1.5.0's (14 of 92, 12 of 68, 16 of 70).

## 9. Sriranjani joins the "none of these" set; 6-minute cap (rules written 2027-01-02, before the run)
**Ordered by the researcher** after section 8 and after the second sealed set was fixed (`SEALED_SET_2.md`, commit `3ca0c82`). Script: `scripts/sandbox_outside_rule2.py`. Everything used here has been seen; nothing here is a test.
- **Set:** the 204 full takes of the development ragas plus the 12 of Sriranjani. The other 16 ragas of the first sealed half stay out; further relatives are a later decision.
- **Library:** the 69 clips of v1.4.0. **Cap:** no library clip longer than 360 s. The 69 already end at 360 s, so the cap changes no number here; the script now stops if a longer clip comes in.
- **Cut-offs must be fitted again,** because the set changed: same procedure as section 7, on the takes of the 18 ragas in the set. Each take is judged without its own raga and its own singer.
- **Reported, whatever comes out:** (1) the 16 other ragas, old rule and new: in neither set and not fitted on, but seen; (2) Sriranjani as an *unknown* raga (its own clips taken out: this shows what a further relative like it would meet) and as a *known relative* (only its own singer out: this shows what adding it buys);
  (3) right and wrong names on our ragas, Abhogi apart, because Sriranjani's clips may take Abhogi's names.
- **The result is a candidate,** saved as `docs/benchmark/outside_rule_candidate2.json`. `outside_rule_final.json` and section 8 stay as they are. It is not final before the pitch question of `SEALED_SET_2.md` s.4 is settled.

### Result (2027-01-02, commit of the rules `2361d8e`; nothing here is a test)
| | 30 s | 60 s | 120 s | 180 s | 240 s | 360 s |
|---|---|---|---|---|---|---|
| Cut-off, before / now | 0.843 / 0.813 | 0.828 / 0.754 | 0.841 / 0.765 | 0.861 / 0.768 | 0.850 / 0.794 | 0.867 / 0.819 |
| The 16 other ragas named, before / now (of 187, then 192) | 8 / 5 | 6 / 2 | 7 / 1 | 13 / 2 | 9 / 3 | 9 / 4 |
| Sriranjani named as an unknown raga, before / now (of 12) | 6 / 5 | 6 / 5 | 7 / 6 | 8 / 6 | 7 / 6 | 7 / 6 |
| Sriranjani named as a known relative, now (of 12) | 1 | 0 | 0 | 0 | 0 | 0 |
| **Right names on our ragas, before / now** | 24 / 14 | 47 / 24 | 65 / 42 | 72 / 48 | 73 / 59 | 88 / 70 |
| of these Abhogi (10 takes) | 8 / 2 | 9 / 3 | 9 / 3 | 9 / 5 | 9 / 6 | 9 / 5 |

- **Observed: adding Sriranjani stops Sriranjani,** and it costs about half of the right names at 60 s and a fifth at full length. Abhogi, its nearest relative, loses most.
- **Observed: it does not help against the next raga of that kind.** With its own clips taken out, Sriranjani still gets a name in 5 or 6 of 12 recordings. Each close relative has to be added itself.

**Taken apart after the result** (so descriptive): Sriranjani's clips in the set, but cut-offs fitted on the 17 development ragas only, without treating Sriranjani as an unknown:
| | 30 s | 60 s | 120 s | 180 s | 240 s | 360 s |
|---|---|---|---|---|---|---|
| Right names on our ragas | 22 | 43 | 56 | 70 | 71 | 85 |
| of these Abhogi | 4 | 5 | 6 | 7 | 7 | 6 |
| The 16 other ragas named | 9 | 5 | 5 | 10 | 7 | 7 |
| Sriranjani as unknown / known relative | 7 / 1 | 6 / 1 | 7 / 0 | 8 / 0 | 7 / 0 | 7 / 0 |

- **So the clips cost little** (88 to 85 right names at full length, 47 to 43 at 60 s), apart from Abhogi. **Nearly all of the loss comes from the refitted cut-offs:** one hard raga of 18 uses up most of the 5% that may be named, and the cut-off tightens for everyone.
- *For the researcher:* (a) the candidate as fitted: safest, about a fifth to a half fewer right names; (b) the clips in the set with the cut-offs of the 17: keeps the names, and will again fail on an unseen raga one note away from ours. A new sealed test cannot make both true.
  Recommended: settle the pitch question of `SEALED_SET_2.md` s.4 first, then choose, then commit one rule.
- **The cap changed nothing here:** the longest of the 69 clips is 360.0 s. It takes effect when longer recordings are added. No claim of an improvement is made for it.

**Corrections to section 9, 2027-01-02, same day** (text above left as written):
1. "It does not help against the next raga of that kind" was **not observed.** When Sriranjani is judged as an unknown, its own clips are taken out, so it meets the same set as before and only the cut-off differs. This run cannot show whether Sriranjani's clips help against another relative. "Each close relative has to be added itself" does not follow.
2. Option (b) "will again fail" should read **may fail.**
3. The cap is checked for the 69 clips only. The comparison with complete recordings in the same script is kept as it was, to reproduce sections 6 and 8; a library built elsewhere has to check its own clips.
