# Does a correct Sa, and a repaired gate, change recognition? Pre-registration

**Written 2026-12-24, before the run.** Authorised by the researcher the same day with the plan "fix Sa
first, then measure". Script: `scripts/sandbox_tonic_test.py`, committed before it runs.
**Exploratory:** these clips have been inspected many times, so nothing here is confirmatory.

## 1. Question
With everything else frozen, what happens to leave-one-out recognition when (a) Sa is correct and
(b) the stability gate no longer keeps silence as Sa or drops steady notes around Sa?

**The result does not decide whether the corrected Sa is adopted.** The researcher decided on
2026-12-24 that it goes into the next dataset version because it is correct.

## 2. Clips
- **Set A (main): 41 clips, 6 ragas.** All clips with an outside Sa, minus Shankarabharanam (3 clips, below
  the minimum of 5). Every clip uses the outside value, including those where ours already agreed.
- **Set B: 68 clips, 7 ragas.** The 44 clips with an outside Sa use it; 24 use the drone value settled under
  `DRONE_METHOD.md` rule 1. `Kalyani_clean_3` is out until the researcher has set its Sa.
  Different ragas and difficulty, so A and B are not compared with each other.

## 3. Arms
| Arm | Sa | Gate |
|---|---|---|
| T0 | ours | current (control) |
| T1 | correct | current |
| T2 | ours | repaired |
| T3 | correct | repaired |
| T4 | correct | none: every voiced frame, for models and held-out clips alike |
| Sham | correct value displaced by another clip's error | current |

- "Correct" means the outside or settled drone value. The gate is always recomputed from stored `f0`.
- Repaired gate: same window (10), drift (25 cents) and voiced ratio (0.6). Drift is measured on unfolded
  cents over voiced frames only; unvoiced frames are never kept (`gate_repaired`).
- Sham: the 41 (68) errors "ours minus correct" are shuffled across clips, 100 shuffles, seed 0. It asks
  whether T0's errors behave like the same errors placed at random.
- Unchanged: 72-bin PCD, dyads, IDF x Variance, 0.8/0.2, margins 0.003 and 0.001, all imported.

## 4. Reported, per arm and set
Right raga first; correct / wrong / UNKNOWN; per raga; clips gained and lost against T0; and the same with
**same-song clips also held out**. Song groups: the varnams of one raga count as one song (the dataset
has one notation per raga) together with the Saraga recordings titled Evvari Bodhana, Vanajakshi and
Sarasuda Ninne Kori (titles checked in `notations/abhogi.doc`, `kalyani.doc` and `saveri.doc`); Eranapai twice. Songs of other clips
are treated as distinct, which is not established. With songs held out, Abhogi keeps a single training
clip for its varnams, so its result there says little.

## 5. No pass mark
No threshold, no significance test, no retuning after the result. One clip is 2.4 points in Set A and
1.5 in Set B. UNKNOWN thresholds were calibrated on features with the old Sa, so correct / wrong / UNKNOWN
may move for that reason alone; "right raga first" does not depend on them. Wrong to UNKNOWN is not
counted as an improvement (researcher, 2026-11-19).

**Interpretation fixed now:** a rise in "right raga first" in T1 or T3 that is spread over several ragas
supports Sa as one real limit on accuracy. No change, or a rise confined to one raga or to varnams only,
does not. A fall means the old errors carried label information (Saveri is the suspect) and shows the
earlier figures were partly built on it. Choosing between the gates on this result is not allowed; the
repaired gate stands or falls on being correct.

## 6. Stops
Working tree not clean; T0 features not identical to the stored arrays; the 69-clip control not 25/12/32;
the frozen cache changed; a population other than 41 or 68; any clip with fewer than 200 kept frames.

## 7. Results (2026-12-24)
Script and rules committed first (`6be16b2`); run `Tonic results/run_20261224_004546_test`; all controls passed.

| Arm | Set A (41): right raga first | c / w / U | Set B (68): right raga first | c / w / U | Set B, same song held out: first, c / w / U |
|---|---|---|---|---|---|
| T0 our Sa, current gate | 24 | 19/10/12 | 38 | 23/15/30 | 36, 23/18/27 |
| T1 correct Sa, current gate | 32 | 23/2/16 | 47 | 35/6/27 | 47, 36/7/25 |
| T2 our Sa, repaired gate | 24 | 19/9/13 | 38 | 24/17/27 | 36, 25/22/21 |
| T3 correct Sa, repaired gate | 32 | 27/1/13 | 46 | 37/5/26 | 46, 37/5/26 |
| T4 correct Sa, no gate | 32 | 22/0/19 | 43 | 30/2/36 | 42, 28/1/39 |
| Sham, mean (range of first) | 16.4 (9-26) | 10.3/10.9/19.8 | 24.0 (13-36) | 13.5/18.3/36.2 | not run |

Set B, right raga first and correct / wrong / UNKNOWN per raga:

| Raga | n | T0 first | T1 first | T3 first | T0 c/w/U | T1 c/w/U | T3 c/w/U |
|---|---|---|---|---|---|---|---|
| Abhogi | 7 | 4 | 7 | 7 | 1/2/4 | 6/0/1 | 7/0/0 |
| Bhairavi | 11 | 3 | 3 | 3 | 1/4/6 | 2/4/5 | 1/4/6 |
| Kalyani | 13 | 8 | 10 | 10 | 5/3/5 | 9/0/4 | 9/0/4 |
| Mohanam | 9 | 2 | 4 | 3 | 2/1/6 | 0/0/9 | 0/0/9 |
| Saveri | 8 | 7 | 7 | 7 | 7/1/0 | 6/0/2 | 6/1/1 |
| Shankarabharanam | 9 | 5 | 6 | 6 | 3/2/4 | 5/1/3 | 6/0/3 |
| Thodi | 11 | 9 | 10 | 10 | 4/2/5 | 7/1/3 | 8/0/3 |
| **Total** | **68** | **38** | **47** | **46** | **23/15/30** | **35/6/27** | **37/5/26** |

**Observed.** Against T0 in Set B, T1 gains 15 clips and loses 6 on right raga first; T3 gains 14, loses 6. With T1 five of seven
ragas rise and none falls; varnams go from 12 to 15 of 18, other clips from 26 to 32 of 50. In Set A Thodi falls (4 to 2 of 5).
The gate alone (T2) changes little. The sham is far below T0, so the old errors were not random: they were consistent within ragas.

**Interpretation (rule in section 5).** The rise is spread over several ragas, not confined to varnams, and survives holding out the
same song: this supports Sa as one real limit on accuracy. T1 and T3 differ by one or two clips; that difference is not evidence
for either gate. T3's decided accuracy is 37/42 (88.1%) with 26 of 68 still UNKNOWN.

**Not explained by Sa.** Bhairavi stays at 3 of 11 (top confusions now Abhogi and Thodi instead of Saveri). Mohanam still never
passes the margin: 9 of 9 UNKNOWN, usually with Shankarabharanam on top.

**Limits.** Exploratory; heavily inspected clips; no performer-held-out check; Sa is supplied, so this is **not** what the
recogniser does with a new recording; the UNKNOWN margins predate these features. T0 here is 23/15/30, not 25/12/32, only
because one Kalyani clip is absent, which shows how fragile the counts near the margin are.

## 8. Repeat with all 69 clips: rules (2026-12-26, before the run)
Foreseen in the approved plan (Stage 4). `sandbox_tonic_test.py --ear` adds **Set C: 69 clips**, Set B plus
`Kalyani_clean_3` with the sung value: the midpoint in cents of the two takes, required to be confident and within
50 cents of each other and of the drone. Same arms, sham and reporting; sections 5 and 6 apply. Outside values come
from the stored drone run (the drive with the Saraga zip is not connected). **Stop** unless Sets A and B reproduce
run `20261224_004546` exactly.

### Results (2026-12-26)
Rules and script committed first (`84edd57`); run `Tonic results/run_20261226_232009_test`. All controls passed, and
Sets A and B reproduced the earlier run exactly.

| Arm | Set C (69): right raga first | c / w / U | Same song held out: first, c / w / U |
|---|---|---|---|
| T0 our Sa, current gate | 39 | 25/12/32 | 38, 24/16/29 |
| T1 correct Sa, current gate | 47 | 33/6/30 | 48, 35/7/27 |
| T2 our Sa, repaired gate | 38 | 25/14/30 | 36, 25/19/25 |
| T3 correct Sa, repaired gate | 46 | 36/5/28 | 46, 37/6/26 |
| T4 correct Sa, no gate | 44 | 26/1/42 | 44, 27/1/41 |
| Sham, mean (range of first) | 25.2 (16-35) | 14.4/18.4/36.1 | not run |

| Raga | n | T0 first | T1 first | T3 first | T0 c/w/U | T1 c/w/U | T3 c/w/U |
|---|---|---|---|---|---|---|---|
| Abhogi | 7 | 3 | 7 | 7 | 1/2/4 | 6/0/1 | 7/0/0 |
| Bhairavi | 11 | 3 | 3 | 3 | 1/4/6 | 1/4/6 | 1/4/6 |
| Kalyani | 14 | 9 | 11 | 11 | 6/2/6 | 8/0/6 | 8/0/6 |
| Mohanam | 9 | 2 | 3 | 2 | 2/0/7 | 0/0/9 | 0/0/9 |
| Saveri | 8 | 7 | 7 | 7 | 7/1/0 | 6/0/2 | 6/1/1 |
| Shankarabharanam | 9 | 6 | 6 | 6 | 4/1/4 | 5/1/3 | 6/0/3 |
| Thodi | 11 | 9 | 10 | 10 | 4/2/5 | 7/1/3 | 8/0/3 |
| **Total** | **69** | **39** | **47** | **46** | **25/12/32** | **33/6/30** | **36/5/28** |

**Observed.** T0 is the 69-clip version itself, so this comparison is like for like. T1 gains 14 clips and loses 6 on right raga
first; T3 gains 13 and loses 6. In T1 four ragas rise and none falls. **Interpretation:** same reading as section 7.
Bhairavi does not move and Mohanam is still always UNKNOWN. Correct answers are slightly fewer than in Set B although one clip was
added (T1 33 against 35, T3 36 against 37): one more Kalyani clip shifts other clips across the 0.001 margin.
**Limits** of section 7 apply unchanged.

**Added later on 2026-12-26.** Building v1.4.0 showed that Sa changes of a few cents move many outcomes
(`CORRECTED_VERSION_DRAFT.md`, "Build and score"; cause in `FRAGILITY_TEST.md`). Read the per-arm counts in sections 7 and 8 with that in mind.
