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
