# Second sealed set: ragas nobody has opened

**Fixed 2027-01-02, from metadata only, before any change to a rule or a library.** Ordered by the researcher the same day, because the first sealed half is spent (`OUTSIDE_RAGAS_DRAFT.md` s.8).
List: `docs/benchmark/sealed_set_2.csv`. Script: `scripts/sealed_set_2.py`. **No audio or pitch file of these ragas was opened or downloaded.**

## 1. What is in it
| Part | Recordings | Ragas | Singers | Source |
|---|---|---|---|---|
| **Test** | 111 | 76 | 36 | Saraga Audiovisual, Zenodo 17405610, CC BY-NC 4.0 by its record; separate voice track |
| Reserve | 43 | 38 | 9 | Saraga 1.5; licence open. Not part of the test, and shut as well |

**Chosen by rule, not by hand:** every recording with exactly one raga label, one voice track and at least 60 s, whose raga is neither one of our seven nor one of the 34 already opened.
- **Left out of the test although not ours:** 7 garlands of ragas, *Entha Modi* ("Saraga") and *Thamadam En Swami* ("Adi", a tala) without a real raga name, 2 labelled "Kannada" (could be the opened Kanada), *Jalajakshi* (41 s).
- **Other names of opened ragas** were matched by hand-made list in the script (Pantuvarali = Kamavardhini, Nattai = Nata, Shri Raga = Sri, "Poovi Kalyani" = Purvikalyani and others). That list is the weakest point of the selection.
- **Hindolam is the largest raga (8),** then six ragas with 3; 53 ragas have one. No single raga can carry the result as Sriranjani did.

**Used before, and kept:** one Hindolam and one Hamsadhwani recording, full mixes from Saraga, were in the blind test of 2026-03-11 (BUG-009), with the system of that time. They are not among the 111. No rule was fitted on them. The Hamsadhwani one is in the reserve and marked.

## 2. What is not allowed until the test has run
- No recording of these ragas, **from any source,** enters a library, a "none of these" set, a fit or a look. `tests/test_pure.py` checks the dataset lists for it at every push.
- So **Hindolam and Hamsadhwani cannot join v1.7.0** (the other four candidate ragas were opened earlier and are free).
- Nothing is removed from the list after a result. A recording may drop out only for a reason in section 3, written down before scoring.

## 3. The test, when the researcher opens it
1. **One rule,** committed beforehand, with its library and cut-offs. Library: the 69 clips of v1.4.0. If recordings of Saraga Audiovisual join it, the same singers are in both: 54 of the 111 are by singers of the replacement clips of the v1.7.0 draft. Then clips of the take's own singer are left out when it is judged.
2. **Preparation without any raga answer,** as in `UNSEEN_TEST_2.md` s.2: Sa from the drone of the full mix, left out if not settled (margin under 0.20); pitch with our own tracker on the voice track, first 360 s; refused under 200 steady frames or under 5% kept.
3. **Labels** are checked by title against song catalogues. A recording whose song is listed in one of our seven ragas is left out before scoring; other doubts are noted and kept.
4. **Gate, the same as last time:** at most 5% of the accepted takes get a name at each of 30, 60 and 360 s. Once. Interval over ragas reported.
5. Hindolam and Hamsadhwani also reported apart.

**What it can show.** With about 105 accepted takes, 5 names pass and 6 fail. Counting takes as independent, one length alone passes with probability 90% if the true rate is 3%, 57% at 5% and 25% at 7%. So a pass does not prove a rate under 5%.

## 4. Needed before it is opened: the pitch must match
The "none of these" set and all cut-offs were made from the **published** pitch of Zenodo 7278506. These recordings, like our 69 clips, would use **our own** tracker. That alone could pull them towards our clips and cause false names.
*Not measured.* It can be, without touching this set: the same collection has 83 recordings with a voice track of ragas already opened (Behag 9, Varali 7, Kharaharapriya 6, Purvikalyani 8 and others). They would have to be downloaded, which the researcher has not authorised; the 2027-01-01 go-ahead covered our seven ragas.

## 5. Corrections, 2027-01-02, same day (text above left as written; the list and the gate are unchanged)
1. Section 1, "No single raga can carry the result": **wrong.** Hindolam has 8 recordings and about 5 names are allowed, so Hindolam alone can make the test fail. That is why it is also reported apart.
2. Section 1, "Used before": **incomplete for Hamsadhwani.** Two recordings were used, not one. *Alapana_HAM_Test.wav* was one of the early test files and was scored again and again while settings of the v1.x system were tried (`.ai-memory/datasets.md`, `.ai-memory/bugs.md` BUG-001 and BUG-009, `scripts/sandbox_phase1_pcd_only.py`, `sandbox_phase2_alpha.py`, `test_dyad_weights.py`).
   The other, *Sadabalarupapi Shlokam*, was also made voice-only, kept as a seed clip (never in a model) and evaluated on 2026-03-21, when it was called Kalyani once.
   So "no rule was fitted on them" holds for the distance rules R, A and B. For the weights and margins of v1.x, which v1.4 and v1.5.0 still use, it is **not established.** Whether the alapana is one of the three test recordings is not established either; its source is not recorded.
3. For a clean reading the result is therefore also given **without Hamsadhwani.** It stays in the gate.
