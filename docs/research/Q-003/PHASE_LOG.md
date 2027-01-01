# Q-003 — Phase Log

**Gate question.** Is Bhairavi (14% LOO, the weakest raga) limited by
**representation** or by **dataset diversity**?

Candidate answers: `H_DATA` (dataset diversity), `H_REP` (representation),
`H_BOTH`, `H_UNRESOLVED`.

**Purpose of the gate.** Q-003 is a **diagnostic gate placed before any ML or
feature investment.** The goal is not higher accuracy. The goal is identifying
the bottleneck correctly. A phase that raises accuracy without identifying the
bottleneck has not satisfied this gate.

**Planned progression.**

```
Phase 0 → Phase 1-A → Phase 1-B → diagnosis → intervention
```

Phases are not renamed and not skipped. A phase does not advance without
explicit approval (`docs/START_HERE.md` → Phase transitions).

**This log is append-oriented.** Earlier phases are not rewritten. A later
correction is appended, with the original reasoning preserved.

Current state of the gate: see `PROJECT_STATUS.md` → Research Gates. That is the
authority; this log is the detailed record behind it.

---

## Phase 0 — Documentation provenance audit

**Date.** 2026-08-21. Committed `908dbaa` ("Q-003 Phase 0 closure: correct
unsupported causal and provenance claims").

**Objective.** Before measuring anything, establish what the repository already
claimed about Bhairavi's cause, and whether any of it was evidenced.

**Starting evidence.** `PROJECT_STATUS.md` recorded Bhairavi's cause as
UNPROVEN. Several other documents did not.

**Research questions.**
1. Does the repository already assert an answer to Q-003?
2. If so, is that assertion backed by an experiment?

**Methods.** Repository-wide documentation audit; provenance tracing of each
causal claim to an experiment, artifact or commit.

**Data examined.** Tracked documentation across `README.md`, `adr.md`,
`.ai-memory/`, `docs/`, `datasets/`, and `scripts/` headers.

**Results.**

- **FACT.** The repository asserted `H_DATA` ("needs more diverse clips") in
  **four** places **without an experiment behind it** — including `adr.md`
  ADR-013, which is a *locked* ADR.
- **FACT.** ADR-013's cited evidence was a LOO rerun. That rerun measured
  **accuracy**, not **cause**. The causal sentence did not follow from it.
- **FACT.** The historical Bhairavi–Thodi "78% overlap" figure was **not
  independently verifiable**: its original clip population and outputs were not
  preserved.
- **FACT (C-6, identified in this phase, corrected later — see Correction C-6
  below).** The documented canonical sink attribution "Saveri 6/14, Thodi 3/14,
  Kalyani 2/14" **sums to 11, not 14.**

**Verification.** Each corrected claim was re-traced to its cited artifact or
commit. Claims that could not be traced were marked unestablished rather than
deleted.

**Interpretation.** The repository had **quietly resolved Q-003's open question
toward `H_DATA`** through documentation drift rather than measurement. This is
the failure mode the gate exists to prevent, and it had already occurred inside
the gate's own subject matter.

**What was established.** That `H_DATA` was **asserted but never tested**.

**What remains unestablished.** Everything the gate asks. Phase 0 corrected the
record; it produced **no** evidence about Bhairavi's actual cause.

**Decision.** Phase 0 CLOSED. Four corrections committed (`908dbaa`). The
`H_DATA` assertions were downgraded to hypotheses with their history preserved —
ADR-013's text was annotated, not rewritten.

**Next permitted step.** Phase 1-A, on approval.

---

## Phase 1-A — PCD overlap diagnostic

**Date.** 2026-08-21. Committed `1ef479f`
(`scripts/sandbox_q003_bhairavi_pcd_diagnostic.py`).

**Objective.** Test the repository's standing assumption that Bhairavi fails
because its pitch-class distribution overlaps its confusers'.

**Starting evidence.** Documentation attributed Bhairavi's errors to PCD
similarity with Thodi (the unverifiable "78%" figure). The canonical confusion
matrix shows Bhairavi's 6 wrongs going to **Saveri 4, Thodi 2**.

**Research question.** Does mean-PCD overlap with a confuser predict which raga
absorbs Bhairavi's errors?

**Methods.** Leave-one-out per-clip evaluation reusing canonical functions
imported from `recognize_raga_v12.py` and `confusion_matrix_audit.py` — not
reimplemented. Overlap measured as histogram intersection over 72 normalised
bins, `Σ min(mean_PCD_a, mean_PCD_b)`, the same definition used by
`scripts/_diag_weak_ragas.py`. Intra-cluster dispersion measured as mean
distance to raga centroid.

**Verification.** The script self-validates against the canonical baseline
(10/10 checks) **before** emitting any diagnostic. Baseline reproduced:
**25C / 14W / 31U**, Bhairavi **1c / 6w / 4u**, confusers Saveri 4 / Thodi 2.

**Results.**

| Raga | mean-PCD overlap with Bhairavi | Bhairavi errors absorbed |
|---|---|---|
| Thodi | 0.7840 | 2 |
| Kalyani | 0.7487 | 0 |
| **Saveri** | **0.6782** | **4** |
| Shankarabharanam | 0.6752 | 0 |
| Abhogi | 0.6737 | 0 |
| Mohanam | 0.6593 | 0 |

Intra-cluster dispersion: **Bhairavi 0.0907 — the lowest (tightest) of all seven
ragas.** Saveri 0.2293 — the loosest.

**Interpretation.** The ordering is **inverted** with respect to the hypothesis.
Saveri has the *lowest* overlap of the six comparators and absorbs *two-thirds*
of Bhairavi's errors; Kalyani has higher overlap and absorbs none.

**What was established.**

- **FACT.** Mean-PCD overlap does **not** explain which raga absorbs Bhairavi's
  errors. The overlap hypothesis is **eliminated as the mechanism**.
- **FACT.** Bhairavi's clips form the **tightest cluster in the dataset.**

**What remains unestablished.** The actual mechanism. Eliminating overlap does
not identify what replaced it, and says nothing about `H_DATA` vs `H_REP`.

**Note on interpretation of dispersion.** Low dispersion is **consistent** with
the long-standing observation that Bhairavi's clips are acoustically similar. It
does **not** establish that adding diverse clips would fix the errors — that
inference requires knowing the mechanism, which this phase did not supply.

**Decision.** Phase 1-A CLOSED. Overlap eliminated.

**Next permitted step.** Phase 1-B, on approval.

---

## Phase 1-B — Weighted-channel diagnostic

**Date.** 2026-08-24. Script `scripts/sandbox_q003_phase1b_weighted_channels.py`.
Artifacts: `Q003 Bhairavi Diagnosis results/run_20260824_214001_phase1b/`
(gitignored). **Uncommitted at time of writing.**

**Objective.** With overlap eliminated, measure the two scoring channels
separately and determine which one fails Bhairavi.

**Starting evidence.** Phase 1-A's inverted ordering. Scoring combines a PCD
channel (weight 0.8) and a directional-dyad channel (weight 0.2), and Phase 1-A
measured only *unweighted* PCD overlap — not what the scorer actually uses.

**Research questions.** The five candidate mechanisms specified for this phase:

- **A.** weighted PCD magnitude
- **B.** weighted PCD similarity
- **C.** dyad structure
- **D.** structural subset absorption (Saveri's swara set ⊂ Bhairavi's)
- **E.** no clear mechanism

**Methods.** Per-clip LOO using existing captured features. Measured, per
channel: IDF×Variance-weighted PCD similarity; weighted PCD L2 norms; dyad
similarity; dyad model L2 norms; per-clip **channel ranks** (which raga each
channel ranks first, independently of the other); relationship to incoming error
counts. **No production code or dataset was modified. No threshold was
introduced. No fix was implemented.**

**Verification.** Canonical baseline reproduced before interpretation:
**25C / 14W / 31U**, Bhairavi **1c / 6w / 4u**, confusers Saveri 4 / Thodi 2.

**Results.**

Channel measurements against Bhairavi's clips:

| Raga | wPCD sim | dyad sim | wPCD L2 | dyad L2 | unw. overlap | incoming errors |
|---|---|---|---|---|---|---|
| **Bhairavi** | **0.020005** | 0.004944 | 0.14294 | 0.10767 | — | 0 |
| Saveri | 0.019748 | **0.006243** | **0.15986** | **0.18977** | 0.6782 | 8 |
| Thodi | 0.019513 | 0.005528 | 0.14453 | 0.13919 | 0.7840 | 4 |
| Kalyani | 0.017924 | 0.003109 | 0.14994 | 0.12126 | 0.7487 | 2 |
| Abhogi | 0.017372 | 0.002347 | 0.14593 | 0.10115 | 0.6737 | 0 |
| Mohanam | 0.016587 | 0.002024 | 0.14237 | 0.08674 | 0.6593 | 0 |
| Shankarabharanam | 0.016151 | 0.002793 | 0.14309 | 0.13006 | 0.6752 | 0 |

Per-clip channel ranks — how often each channel ranks the **true** raga first:

| Raga | clips | PCD ranks true #1 | dyad ranks true #1 |
|---|---|---|---|
| **Bhairavi** | 11 | 4 | **0** |
| **Abhogi** | 7 | 3 | **0** |
| Kalyani | 14 | 9 | 10 |
| Thodi | 11 | 7 | 7 |
| Saveri | 8 | 7 | 6 |
| Shankarabharanam | 9 | 5 | 4 |
| Mohanam | 10 | 1 | 2 |

Established facts from these measurements:

- **FACT.** The dyad channel ranks Bhairavi first in **0 of its own 11 clips.**
  Its top pick across those clips is **Saveri 8, Thodi 2, Kalyani 1.**
- **FACT.** Abhogi — the second-weakest raga — shows the **identical 0/7
  signature.** These are the only two ragas with zero dyad-first clips.
- **FACT.** On weighted PCD similarity Bhairavi ranks **1st** (0.020005 vs
  Saveri 0.019748). On dyad similarity it ranks **3rd**, behind Saveri and Thodi.
- **FACT.** In 4 of 11 clips the PCD channel ranks Bhairavi first while the dyad
  channel ranks it 2nd–3rd. **Three of those four end UNKNOWN** — the dyad
  channel pulls otherwise-correct clips below the decision margin.
- **FACT.** IDF×Variance weighting substantially flattens the PCD magnitude
  disparity: raw mean-PCD L2 Saveri/Bhairavi **2.2×** → weighted **1.12×**. The
  dyad channel receives no comparable correction and remains at **1.76×**.

Rank correlations against incoming error counts (n = 6; Bhairavi excluded
because self-overlap is undefined):

| Measure | ρ |
|---|---|
| weighted PCD similarity | +0.941 |
| dyad similarity | +0.941 |
| dyad model L2 | +0.820 |
| unweighted overlap | +0.759 |
| weighted PCD L2 | +0.698 |

**These are directional descriptions only. They are NOT significance tests.** At
n = 6 they do not discriminate between measures, and no discriminating claim is
made from them. The discriminating evidence in this phase is the channel-rank
table, not these coefficients.

**Interpretation.**

| | Mechanism | Verdict |
|---|---|---|
| A | weighted PCD magnitude | **NOT SUPPORTED as framed.** Weighting removes most of the PCD magnitude gap. A magnitude effect survives only on the **dyad** side (1.76×) — a different claim from the one originally proposed. |
| B | weighted PCD similarity | **NOT SUPPORTED.** Bhairavi ranks 1st on its own clips. PCD similarity is not what breaks Bhairavi. |
| C | dyad structure | **SUPPORTED — strongest of the five.** |
| D | structural subset absorption | **NOT ESTABLISHED.** Saveri ⊂ Bhairavi is real per the repository's own swara definitions and is consistent with C, but nothing here separates subset structure from dyad magnitude. Untested. |
| E | no clear mechanism | **Rejected** — a mechanism was localised. |

**What was established.**

- **FACT.** The failure **localises to the dyad channel.**
- **FACT.** PCD similarity is **not** the mechanism. This closes an assumption
  the repository had carried for a long time.

**What remains unestablished — and this is the important part.**

**Phase 1-B is NOT a diagnosis.** It established *where* in the representation
the failure appears. It did **not** establish *why*, and it did **not** answer
the gate.

`H_DATA`, `H_REP` and `H_BOTH` all remain live. Localising to the dyad channel
is compatible with every one of them. At least four explanations remain
**distinguishable open questions**, none of them tested:

1. **Insufficient dyad information in the data** — Bhairavi's clips may not
   exercise enough distinct transitions (would favour `H_DATA`).
2. **Dyad representation limitations** — the directional-dyad feature may be
   unable to express what distinguishes Bhairavi (would favour `H_REP`).
3. **Transition distribution differences** — Bhairavi's transitions may be
   genuinely shared with Saveri and Thodi rather than missing.
4. **Scoring interactions** — the 0.8/0.2 combination, normalisation, or margin
   rules may convert a small dyad deficit into a decision failure.

**These are hypotheses. None is a diagnosis. None may be documented as a cause.**

One inference worth recording, explicitly labelled: Bhairavi's clips form the
tightest cluster in the dataset (Phase 1-A), which weighs **mildly** against a
pure data-incoherence account. **INFERENCE, not fact**, and not sufficient to
discriminate 1 from 2.

**Decision.** Phase 1-B analysis COMPLETE. **No intervention authorised.** No
production code, scoring weight, dataset or threshold changed.

**On BUG-010 (hubness).** Deliberately **not reopened** in this phase.
Rationale: BUG-010 proposes a general correction at the **score** level, while
Phase 1-B localises the problem to the **dyad channel** specifically. Applying a
general correction to a specific, unconfirmed finding would obscure the
mechanism rather than identify it. Recorded for context: BUG-010 was parked
2026-03-12, **before Saveri was activated on 2026-03-31** — it has never been
evaluated against the current confuser set. Reopening remains a decision for
after the mechanism is confirmed.

**Next permitted step.** None taken automatically. The natural candidate is a
**dyad-channel diagnostic** — characterising whether Bhairavi's dyad matrix is
sparse, diffuse, or dominated by transitions shared with Saveri and Thodi, which
would separate explanation 1 from explanation 2 and therefore `H_DATA` from
`H_REP`. **This requires explicit approval before it begins.**

---

## Phase 1-C — Dyad-channel diagnostic

**Date.** 2026-08-25. Script `scripts/sandbox_q003_phase1c_dyad_channel.py`
(committed `9b1dd6d`, sha256
`4d4b0c9d58090744b5e3dee37f42cc63a881357474c2caf5783c933ff7710ada`).
Artifacts: `Q003 Bhairavi Diagnosis results/run_20260825_202704_phase1c/`
(gitignored). Run recorded `git_commit 18b1eaf`. Independently verified
2026-08-25 in a separate read-only gate.

**Objective.** With overlap eliminated (1-A) and the failure localised to the
dyad channel (1-B), determine *why* the dyad channel fails weak ragas.

**Starting evidence.** Phase 1-B: dyad ranks Bhairavi #1 in 0 of 11 of its own
clips; Abhogi 0 of 7; weighted PCD ranks Bhairavi #1. Phase 1-A: mean-PCD
overlap eliminated as the mechanism.

**Research questions.** Five hypotheses, kept strictly separate and none
selected by the run: `H_DATA`, `H_REP`, `H_SHARED-measured`,
`H_SHARED-intrinsic`, `H_SCORE`.

**Methods.** LOO over the canonical 70 clips, models built in memory from
`pcd_results/features_v12/`. Scoring arithmetic imported from
`recognize_raga_v12.py` or mirrored from `confusion_matrix_audit.py:129-148`.
Raw pre-smoothing dyad counts recovered by replicating
`aggregate_all_v12.py:53-105` and reading the matrices before `+= ALPHA`.
Executed in the authorised order **M1 -> M3 -> M2 -> M5 -> M4**. No production
code, dataset or feature cache touched; no subset search; no threshold, weight
or methodology change. The three stale 2026-01-05 `*_dyad_stats.npz` artifacts
were ignored.

**Verification.** Canonical baseline **REPRODUCED**, 10/10 checks, before any
interpretation: 70 clips, 25c/14w/31u; Bhairavi 11 clips 1c/6w/4u; Bhairavi to
Saveri 4, Bhairavi to Thodi 2. Raw-count replication **PASS on all 70 clips**
(every reconstructed matrix reproduces the production vector after smoothing
and normalisation).

### Results

**M1 — per-channel dyad rank and margin.** Bhairavi dyad #1 = **0 of 11**
(median rank 3.0, median gap 0.001168, gap/top 0.2014). Abhogi 0 of 7 (median
rank 4.0). Thodi 7 of 11 (median rank 1.0).

**M3 — ascending vs descending.** Bhairavi up #1 = **0/11**, down #1 =
**0/11**. Thodi up 8, down 7. Model directional asymmetry is near-uniform
across all seven ragas (0.9707–0.9933; Bhairavi 0.9819, Thodi 0.9886).
**No direction rescues Bhairavi**; the failure is not directional, and the
N3-in-avarohana conjecture is NOT supported.

**M2 — Thodi matched control (n = 11 each).**

| Metric | Bhairavi | Thodi |
|---|---|---|
| correct / wrong / unknown | 1 / 6 / 4 | 5 / 2 / 4 |
| PCD #1 | 4 | 7 |
| dyad #1 | **0** | **7** |
| up #1 / down #1 | 0 / 0 | 8 / 7 |
| cosine-dyad #1 | **8** | **5** |
| median transitions | **253** | 233 |
| median stable notes | **335** | 290 |
| median distinct dyads up / down | **66 / 82** | 60 / 59 |
| model L2 up / down | 0.0792 / 0.0728 | 0.0989 / 0.0978 |

Metadata coverage is also matched: both 5 of 11 clips Saraga-verified, both
4 distinct verified works.

**M5 — raw vs L2-normalised dyad sharing.** Cosine on identical models moves
channel leadership: Bhairavi **0 to 8** (+8), Abhogi 0 to 1, Mohanam 2 to 3,
Shankarabharanam 4 to 4, Kalyani 10 to 9, Saveri 6 to 5, Thodi 7 to 5.
Across Bhairavi's clips the dyad leader shifts from `Saveri 8, Thodi 2,
Kalyani 1` to `Bhairavi 8, Saveri 2, Kalyani 1`. Dyad model concentration
(L2 of the L1-normalised model, ascending): **Saveri 0.1377** highest of seven,
**Bhairavi 0.0792** — a **1.74x** ratio. Bhairavi's largest dyad overlap is
with **Thodi** (up 0.6695 / down 0.6393), not Saveri (0.5470 / 0.5171).

**M4 — stability curve, DESCRIPTIVE EVIDENCE ONLY.** Mean cosine distance of a
k-clip model to the k-clip centroid, 100 draws, seed 0. Bhairavi vs Thodi:
k=2 0.2312/0.1679, k=4 0.1058/0.0757, k=6 0.0517/0.0395, k=8 0.0255/0.0183,
k=10 0.0069/0.0052. Bhairavi is less stable than Thodi at every matched k but
mid-pack overall and **more stable than Kalyani**, which achieves 10/14.
**No plateau criterion was invented or applied. M4 did not determine any
diagnosis and is not used to establish `H_DATA`.**

### The wrong / UNKNOWN split — the phase's central result

Bhairavi's 11 clips resolve as **1 correct, 6 wrong, 4 UNKNOWN**. These were
analysed separately and must never be pooled.

**FACT — the dyad channel explains 0 of the 6 wrong classifications.** In
**all 6 of 6** wrong clips `pcd_top` equals the raga that actually won
(Saveri 4, Thodi 2). The error decomposition gives drivers `pcd (both +)` 7,
`dyad` 3 — no wrong clip is dyad-driven. **The PCD channel independently
selects every wrong winner.**

**FACT — the dyad channel explains 3 of the 4 UNKNOWNs.** In
`Bhairavi_clean_2`, `_4` and `_6` the PCD channel ranks Bhairavi first and the
dyad channel pulls the combined margin below `MIN_MARGIN_FINAL` (margins
0.000813, 0.000107, 0.000003). The fourth UNKNOWN (Kamakshi, Sanjay
Subrahmanyan) differs in kind: PCD rank 4, dyad rank 6, `pcd_top` Abhogi —
both channels fail.

**FACT.** Splitting cosine rank by outcome: correct 1/1, **wrong 6/6**,
**unknown 1/4**. Normalisation's channel-level benefit falls predominantly on
the wrong clips. This does **not** establish that any classification would
change — only channel ranks were measured.

### What was established

1. **FACT.** The dyad failure is **not** a transition-data shortage: against an
   exactly matched control Bhairavi has more transitions, more stable notes and
   more distinct dyads in both directions, and still ranks first zero times.
2. **FACT.** The dyad failure is **not** directional (0/11 both ways).
3. **FACT.** The dyad **representation carries** discriminating information —
   8 of 11 under cosine on identical models.
4. **FACT.** Saveri's dyad-channel dominance over Bhairavi is largely a
   **model-concentration artifact** (1.74x), removed by L2 normalisation.
5. **FACT.** Production dyad similarity is an unnormalised dot product
   (`recognize_raga_v12.py:211-214`) and receives **no IDF x Variance
   weighting**, unlike PCD. It rewards concentration.
6. **FACT.** The dyad channel drives 3 of 11 Bhairavi outcomes, all UNKNOWN.

### What remains unestablished

- **NOT ESTABLISHED.** That normalisation would change any classification.
  Only channel ranks were measured; no end-to-end accuracy was computed.
- **UNKNOWN.** Margins under cosine — per-clip cosine values were not written
  to any artifact and are unrecoverable without a rerun.
- **NOT ESTABLISHED — the largest open gap.** Any mechanism for Bhairavi's
  **6 wrong answers**. Phase 1-A eliminated PCD *overlap*; Phase 1-C shows PCD
  nonetheless selects all six winners. Nothing explains them.
- **NOT ESTABLISHED.** Whether Bhairavi's clips are compositionally redundant.
- **NOT ESTABLISHED.** `H_SHARED-intrinsic` — untestable with existing features.
- **NOT ESTABLISHED.** Generalisation to Abhogi: Abhogi gains only +1 under
  cosine versus Bhairavi's +8, so its 0/7 has a different character.

### Hypothesis status

| Hypothesis | Status |
|---|---|
| `H_SCORE` | **SUPPORTED — for UNKNOWNs only.** Not supported for wrong answers |
| `H_SHARED-measured` | **SUPPORTED** — measured sharing tracks concentration, not shape |
| `H_REP` | **WEAKENED** — the information is present in the models |
| `H_DATA` | **WEAKENED at the transition level; NOT ESTABLISHED at the diversity level** |
| `H_SHARED-intrinsic` | **NOT ESTABLISHED** |

### Limitations

1. **6 of 11 Bhairavi clips (`Bhairavi_clean_1..6`) have no recoverable
   composition, performer or source identity.** Composition and performer
   diversity are NOT controlled; every statement about redundancy is limited.
2. n = 11. Differences of 1–3 clips are not statistically meaningful. No
   significance test was performed or is claimed. All comparisons descriptive.
3. The swara table underpinning the Bhairavi/Thodi pairing lives in a rejected
   experiment's sandbox (`sandbox_absent_swara_v2.py:70-78`) and is a
   repository working definition, not an established musicological fact.
4. Tonic quality was not independently validated.
5. `sandbox_q003_phase1c_dyad_channel.py:69` redeclares `MIN_STABLE_FRAMES = 5`
   instead of importing it — an ADR-015 violation. The value is correct and no
   result is affected. Preserved deliberately so executed experiment code is
   not altered retroactively; recorded as follow-up technical debt.

### Decision

**Phase 1-C COMPLETE and independently verified. No intervention authorised.**
No production code, scoring weight, dataset or threshold changed. BUG-010 was
not reopened.

**Phase 1-C does NOT establish the root cause of Bhairavi's failure.** It
resolves the mechanism behind 3 of 10 failures and leaves the mechanism behind
the 6 wrong answers entirely unexplained.

**`Q-003` remains INCONCLUSIVE.** `H_DATA`, `H_REP`, `H_SHARED-measured`,
`H_SHARED-intrinsic` and `H_SCORE` remain distinct; no diagnosis is selected.

### Next permitted step

**Phase 1-D requires a redesigned, scale-controlled test and separate
authorisation.** A naive substitution of cosine for the dot product is
**invalid**: raw dyad similarities span 0.0014–0.0094 while weighted PCD
similarities are ~0.016–0.020, so the dyad channel currently contributes
roughly 2–12% of score magnitude. Cosine is order 0.1–1.0 — roughly 100x
larger. Substituting it at `DYAD_WEIGHT = 0.2` would test **re-weighting
confounded with normalisation**, not normalisation.

A corrected design has been drafted and approved in principle: **C1** current
production baseline (must reproduce 25/14/31), **C2** cosine at matched
cross-raga spread, **C3** naive cosine as a diagnostic control that is
**never a promotion candidate**; outcomes stratified correct / wrong / UNKNOWN.

**Phase 1-D is diagnostic only. ADR-005 blocks production promotion at the
current dataset size** — its revisit gate requires 15-20+ clips per raga and
Bhairavi has 11 — so even a positive result becomes research evidence, not an
engine change.

**Phase 1-D has NOT been executed.**

---

## Corrections

Corrections are appended here. Earlier phase text above is left intact.

### Correction C-6 — canonical sink attribution (2026-08-24)

**Identified.** Phase 0. **Corrected.** 2026-08-24.

The documented canonical sink attribution read *"Saveri = 6/14 wrongs,
Thodi = 3/14, Kalyani = 2/14"* — which sums to **11, not 14**.

Recomputed by independent parse of the canonical confusion matrix
(`confusion_matrix_audit.py`, Scenario 1):

| | Documented | Actual |
|---|---|---|
| Saveri | 6/14 | **8/14** |
| Thodi | 3/14 | **4/14** |
| Kalyani | 2/14 | 2/14 |
| **Sum** | **11 ✗** | **14 ✓** |

Only the **sink attribution** was wrong; it **understated Saveri's dominance**.
The C/W/U totals (25/14/31, 64.1%) were unaffected and were independently
reproduced.

The error had propagated to three locations: `.ai-memory/datasets.md:305`,
`.ai-memory/architecture.md:140`, and `PROJECT_STATUS.md:77`. All three
corrected; the original wording is preserved in the correction note at
`.ai-memory/datasets.md:307`.

**Bearing on the gate.** The correction **strengthens** Phase 1-A's finding
rather than altering it: Saveri absorbs a larger share of all errors than
documented, while having the *lowest* mean-PCD overlap with Bhairavi.

### Correction C-7 — Phase 1-B script provenance status (2026-08-26)

**Identified.** 2026-08-26. **Corrected.** 2026-08-26, by appending this note.

Phase 1-B above records at line 156:

> *"(gitignored). **Uncommitted at time of writing.**"*

**That statement was historically accurate.** When Phase 1-B was written on
2026-08-24, `scripts/sandbox_q003_phase1b_weighted_channels.py` was genuinely
untracked, and the entry correctly disclosed it rather than implying the run
was pinned.

**It is no longer current.** On 2026-08-26 the script was committed in
**`9b1dd6d`** ("Q-003: commit Phase 1-B and Phase 1-C sandbox scripts
(provenance pinning)"), together with the Phase 1-C script. Both were committed
**as-is**, byte-identical to the versions that produced their artifacts:

| Script | sha256 |
|---|---|
| `sandbox_q003_phase1b_weighted_channels.py` | `dafe718e6739e416ddee0cc38f8eef199392f6299dd69fdf4c483e10c2488e40` |
| `sandbox_q003_phase1c_dyad_channel.py` | `4d4b0c9d58090744b5e3dee37f42cc63a881357474c2caf5783c933ff7710ada` |

Provenance was verified before committing: both scripts' modification times
precede their own artifacts (Phase 1-B by 10 s, Phase 1-C by 3 s), so neither
was altered after its run.

**The later commit does not alter Phase 1-B's results.** Committing an existing
file changes only its tracking status. Every measurement, table and count in
the Phase 1-B entry above stands unchanged, and the artifacts in
`Q003 Bhairavi Diagnosis results/run_20260824_214001_phase1b/` are untouched.

**No methodology and no interpretation changed.** Nothing in Phase 1-B was
re-run, re-derived, or re-read. The original text is left exactly as written,
per the append-only rule.

**Bearing on the gate.** None. This is a provenance-tracking correction only.
Its sole effect is that Phase 1-B's analysis code is now reconstructible from
the repository, closing the reproducibility gap that the original note
honestly disclosed.

### Correction C-8 — Phase 1-D design superseded by design audit (2026-09-01)

**Identified.** 2026-09-01, during a read-only Phase 1-D design audit.
**Corrected.** 2026-09-01, by appending this note.

Phase 1-C's "Next permitted step" above records:

> *"A corrected design has been drafted and approved in principle: **C1**
> current production baseline (must reproduce 25/14/31), **C2** cosine at
> matched cross-raga spread, **C3** naive cosine as a diagnostic control..."*

**That was accurate when written.** A subsequent design audit found **C2 as
described is defective**, and the design has been revised.

**Why.** Cosine divides by *two* norms, not one:

| Factor | Effect on dyad rank | Effect on the combined score |
|---|---|---|
| model norm `‖m_r‖` — varies per raga | **rank-changing** — this is the mechanism | yes |
| clip norm `‖x‖` — constant across ragas within a fold | **rank-neutral** | **yes — rescales the channel per clip** |

Phase 1-C's 8/11 result is attributable **entirely** to the model-norm term; the
clip-norm term contributed nothing to it. But Phase 1-D measures *decisions*,
and `MARGIN_STRICT` (0.003) and `MIN_MARGIN_FINAL` (0.001) are **absolute**
thresholds. The clip-norm term would rescale each clip's dyad contribution
against those fixed cutoffs — a per-clip effect that played no part in the
finding being tested. Full cosine therefore conflates the mechanism with an
irrelevant rescaling, which is the exact class of confound the redesign was
commissioned to remove.

**Required corrections, both folded into the plan:**

- **F1** — C2 must be **model-norm-only**:
  `γ · 0.5·(dot(x_up, m_up/‖m_up‖) + dot(x_dn, m_dn/‖m_dn‖))`.
- **F2** — Phase 1-D must **import** `MIN_STABLE_FRAMES` from
  `recognize_raga_v12.py:27` rather than redeclare it (ADR-015, ACTIVE/locked).

**Two further audit findings, recorded because they change how the design is
read rather than what it does:**

- **C2 and C3 produce identical dyad-channel rankings** (γ is a positive global
  scalar and ranks are scale-invariant). C3 is therefore not an independent
  normalisation result. The real factorisation is **C1→C2 = normalisation at
  matched influence** and **C2→C3 = pure effective weight at fixed
  normalisation** — an orthogonal decomposition, and the design's main strength.
- **C0 = PCD-only** was added as an effect ceiling. `L-045` swept 0.6/0.4,
  0.7/0.3 and 0.8/0.2 but never tested PCD-only, so it is new information: if
  C0 ≈ C1, the dyad channel is nearly inert at weight 0.2 and no dyad-side
  change can exceed that difference.

**Bearing on the gate.** None on any Phase 0/1-A/1-B/1-C result. This is a
correction to a **forward-looking design**, not to evidence. No measurement,
table or count above is affected, and the Phase 1-C text is left exactly as
written per the append-only rule.

**Where the current design lives.** `docs/research/Q-003/RESEARCH_PLAN.md`.
That file supersedes the C1/C2/C3 sketch quoted above. **Phase 1-D remains
NOT AUTHORISED and NOT EXECUTED.**

---

## Dhaivatam D1-vs-D2 mass check (2026-10-28)

**Status.** Diagnostic only. **This is not Phase 1-D.** Phase 1-D remains NOT
AUTHORISED and NOT EXECUTED; this entry authorises no further phase (§17a).

**Hypothesis (unverified; premise from an external report, not the repo).**
Bhairavi PCD mass in the dhaivatam region(s) differs from Saveri's and Thodi's
in a way that separates the ragas.

**Pre-registration** (fixed in the script header before any PCD value was
inspected; script `scripts/sandbox_q003_dhaivatam_mass.py`, sha1
`e5b33bd1a10575246e3188589c68789b0abb0ca1`, run on commit `a853768`, Python
3.14.7, numpy 2.3.2):

- Population: `features_v12`, v1.2, gating ≥ 0.05, ≥ 200 frames. Bhairavi 11,
  Saveri 8, Thodi 11 (asserted).
- Windows (author's proposal, approved by the user; not repo-sourced): D1
  770–830 c, D2 870–930 c; bin included iff its centre lies in the window ⇒ D1 =
  bins 46–49, D2 = bins 52–55 (asserted).
- Per clip: D1, D2 = summed PCD mass; R = D2 / (D1 + D2).
- Sa-soundness precondition: Sa window (bins 70, 71, 0, 1) ranks in the top 3 of
  18 non-overlapping 4-bin windows; pass iff ≥ 80 % of clips in every raga.
- Test: two-sided Mann–Whitney U, rank-biserial r (r > 0 ⇒ Bhairavi higher).
  Criterion: |r| ≥ 0.5 in the same direction against **both** Saveri and Thodi
  on R; otherwise INCONCLUSIVE. |r| ≥ 0.5 is a pre-registered diagnostic
  threshold, not proof of separation.

**Results** (read from `Q003 Bhairavi Diagnosis results/dhaivatam_mass_20261028_123510/summary.txt`, gitignored):

| | Bhairavi vs Saveri | Bhairavi vs Thodi |
|---|---|---|
| R: U, p, r | 22.0, 0.0754, **−0.500** | 82.0, 0.1713, **+0.355** |
| D1: U, p, r | 70.0, 0.0328, +0.591 | 14.0, 0.0014, −0.769 |
| D2: U, p, r | 37.0, 0.5999, −0.159 | 26.0, 0.0233, −0.570 |

Precondition: PASS (Sa window in top 3 for 11/11, 8/8, 11/11 clips).
Per-raga medians (D1 / D2 / R): Bhairavi 0.0269 / 0.0189 / 0.4125; Saveri
0.0137 / 0.0276 / 0.7324 (R range 0.046–0.934); Thodi 0.0629 / 0.0337 / 0.3793.

**Verdict on the pre-registered criterion: INCONCLUSIVE.** On R the effect is
−0.500 against Saveri and +0.355 against Thodi — opposite directions, so the
"same direction against both" condition fails.

**Interpretation limits (labelled).**
- *Observed fact:* the numbers above. The D1 and D2 mass comparisons are
  descriptive and were not part of the pass/fail criterion; they were not
  corrected for multiple comparisons.
- *Statistical inference:* no consistent R separation of Bhairavi from both
  comparators at n = 8–11. Saveri's R spans nearly the whole [0, 1] range, which
  is a wide spread, not evidence for any mechanism.
- *Not established:* any musicological claim about Bhairavi's D1/D2 usage; any
  cause of Bhairavi's recognition failures. A null/inconclusive result does not
  prove absence at this n. ADR-005 is unaffected.

**Implementation note.** `scipy.stats` could not be imported in the Python 3.14
environment: Windows Application Control blocked
`scipy.sparse.csgraph._min_spanning_tree` ("An Application Control policy has
blocked this file"). The script therefore uses its own exact permutation
Mann–Whitney (checked on 3-vs-3 cases: U = 0, p = 0.1, r = −1). Whether other
scipy submodules are affected is not established. Reported, not worked around.

---

## Phase 1-D — model-norm dyads at matched influence (EXECUTED 2026-11-19)

**Status.** COMPLETE as a measurement; **not interpreted into a diagnosis.**
Authorised by the researcher in session on 2026-11-19 ("Commence phase 1-D").
Diagnostic only; ADR-005 blocks any production change regardless of outcome.
Phase 1-D authorises no successor phase (§17a).

**Provenance.** Script `scripts/sandbox_q003_phase1d_normalized_dyads.py`,
committed before execution in `700906d` (the plan's reproducibility requirement);
run on commit `700906d`, clean working tree, Python 3.14.7, numpy 2.3.2, no seed
(no sampling). Results `Q003 Bhairavi Diagnosis results/run_20261119_182322_phase1d/`
(gitignored): `per_clip_by_condition.csv`, `condition_transitions.csv`,
`phase1d_measurements.json`, `run_metadata.json`. Feature cache: 76 files,
unchanged before/after (fingerprint check). Design exactly as pre-registered in
`RESEARCH_PLAN.md` with audit corrections F1 (model-norm only), F2 (constants
imported), F3 (per-clip values captured), F5 (C0). **F4 was not run:** it is
recommended, not a pre-registered variant, and adding it after the fact would be
post-hoc.

**Controls (all passed; none interpreted before passing).**
- Raw-count replication: PASS on all 70 clips.
- C1 reproduces the canonical baseline: 25c/14w/31u; Bhairavi 1/6/4; →Saveri 4,
  →Thodi 2.
- C2 dyad leader counts reproduce Phase 1-C exactly: Bhairavi 8/11, Thodi 5/11,
  Kalyani 9/14, Saveri 5/8, Shankarabharanam 4/9, Mohanam 3/10, Abhogi 1/7. C2
  and C3 dyad rankings are identical, as required.
- Stop condition 4 (degenerate S_nrm): not triggered; min S_nrm = 2.35e-03. The
  plan gives no numeric threshold for "approximately zero", so only exact or
  non-finite degeneracy was tested and min S_nrm is reported for judgement.

**Scale control (computed before any accuracy).** mean S_raw = 0.00210981, mean
S_nrm = 0.02097249, **γ = 0.100599** (std, global). Sensitivity: range-matched
γ = 0.099688; per-fold γ min 0.0561 / median 0.0985 / max 0.1630.

**Outcomes, correct / wrong / unknown (never pooled).**

| | C0 PCD only | C1 baseline | C2 matched | C3 naive (control) |
|---|---|---|---|---|
| **Bhairavi (11)** | 1/4/6 | 1/6/4 | **2/3/6** | 5/0/6 |
| **Overall (70)** | 19/14/37 | 25/14/31 | **25/11/34** | 33/20/17 |
| Abhogi (7) | 1/2/4 | 1/2/4 | 1/2/4 | 1/3/3 |
| Kalyani (14) | 4/2/8 | 6/2/6 | 6/2/6 | 8/4/2 |
| Mohanam (10) | 1/1/8 | 1/0/9 | 1/0/9 | 3/6/1 |
| Saveri (8) | 7/1/0 | 7/1/0 | 7/1/0 | 5/2/1 |
| Shankarabharanam (9) | 3/2/4 | 4/1/4 | 4/1/4 | 6/2/1 |
| Thodi (11) | 2/2/7 | 5/2/4 | 4/2/5 | 5/3/3 |

Sensitivity, not conditions: per-fold γ gives overall 24/12/34, Bhairavi 2/3/6;
range-matched γ gives overall 25/11/34, Bhairavi 2/3/6.

**C1 → C2: five clips change category** (all others unchanged):
Bhairavi_clean_2 unknown → correct; three Bhairavi wrongs → unknown (→Thodi,
→Saveri, →Thodi: Nee Sari evvaramma, Chintayama Kanda, Sri Raghuvara Sugunaal);
Thodi "Thappi Bratikipova" correct → unknown. **No wrong answer became correct.**
In C0 → C1, adding the dyad channel at 0.2 raises Bhairavi wrongs from 4 to 6.

**Saveri attraction (C1 → C2).** Bhairavi clips with Saveri as dyad leader 8 →
2; Bhairavi wrongs predicted Saveri 4 → 3; Saveri's total incoming errors 8 → 7.

**Alternative-explanation test.** Leader delta (C2 minus C1) against model
concentration (ascending): Mohanam +1, Abhogi +1, **Bhairavi +8**, Kalyani −1,
Shankarabharanam 0, Thodi −2, Saveri −1; Spearman ρ = −0.714 at n = 7
(descriptive). The concentration ordering equals Phase 1-C's; the absolute values
differ because this run uses the mean L2 of the up and down full-population
models. Bhairavi is a large outlier, but the sign of ρ is not independent of a
diffuse-favouring effect and **does not rule it out**.

**Dyad discrimination ratio (L-026), raw → model-norm.** Bhairavi 1.346 → 1.662;
Saveri 3.690 → 2.276; Thodi 1.748 → 1.522; Kalyani 1.716 → 1.694; Abhogi 0.951 →
1.127; Mohanam 0.870 → 1.264; Shankarabharanam 1.601 → 1.488.

**C3 (control only).** Overall 33/20/17 and Bhairavi 5/0/6 are the magnitude of the
effective-weight confound that matching removed. They are not a result about
normalisation and not a candidate.

**Reading against the pre-registered matrix — not forced.** Bhairavi C2 vs C1 is
correct +1, wrong −3, unknown +2; overall is correct flat, wrong −3, unknown +3.
The matrix rows use "improves", "flat" and "degrades" without defining them for
this case, and the wrong-to-unknown conversions (3 of 3 Bhairavi gains) are
precisely where the definition matters. No threshold is supplied here (§5).
*Observed fact:* wrongs fell by 3 overall and in Bhairavi, one Bhairavi unknown
became correct, one Thodi correct became unknown, and none of the six wrongs
became correct. The row of the matrix that applies is **a decision for the
researcher**, not an inference from this entry.

**Limits (labelled).**
- *Scientific interpretation not made:* no rank or outcome change is called
  causal; no diagnosis of why PCD selects Saveri/Thodi (still unexplained, the
  six PCD-driven wrongs remain open).
- n = 11, a change of 1–3 clips is not statistically meaningful; no significance
  test was run or is claimed. γ is data-derived by a pre-registered formula.
- Carried forward: 6 of 11 Bhairavi clips have no recoverable composition,
  performer or source identity; one Mohanam-labelled clip (Brochevarevarura)
  matches a Saraga record whose raga is kamas (audit 2026-11-16), left as
  labelled.
- ADR-005 revisit gate is unmet (Bhairavi 11 clips < 15–20): **no production
  change follows.**

### Phase 1-D — matrix reading decided (2026-11-19, researcher-approved)

The "not forced" paragraph above left the matrix reading to the researcher. On
2026-11-19 the researcher approved this reading:

- **Decision:** a wrong-to-UNKNOWN conversion is **not** counted as "improves".
  Phase 1-D (C2 vs C1) is recorded as **flat on correct answers** (Bhairavi
  1 -> 2, overall 25 -> 25) **with fewer wrong answers via abstention** (wrong
  -14 -> 11 overall; Bhairavi 6 -> 3).
- **Why:** the matrix defined none of its terms, and defining "improves" after the
  result would be a retroactive threshold (CLAUDE.md §5, §19). The Bhairavi gain
  is three wrongs becoming UNKNOWN, which lowers the error rate but does not
  recognise Bhairavi; none of the six wrongs became correct, and Thodi lost one
  correct answer.
- **Not diagnosed:** the six PCD-driven Bhairavi wrongs remain unexplained.
  Q-003 stays open.
- **For future pre-registrations:** define "improves", "flat" and "degrades"
  before the run, with correct and wrong tracked in separate columns.
- No successor phase is authorised by this entry.

---

## Phase 1-E — PCD winner diagnostic for the six Bhairavi wrongs (EXECUTED 2026-12-13)

**Provenance.** Pre-registration `docs/research/Q-003/RESEARCH_PLAN.md`, commit
`4582e76`. Script `scripts/sandbox_q003_phase1e_pcd_winner.py`, commit `096d226`,
sha256 `6a0279803f85dff75c79ea33566ae82ae63c60bc50c6696d52818b4e474c055f`.
Run on a clean tree at `096d226` (feature cache 76 files, fingerprint unchanged
after the run), Python 3.14 / numpy only, deterministic, no seed. Artifacts:
`Q003 Bhairavi Diagnosis results/run_20261213_012254_phase1e/` (gitignored).
Authorised by the researcher in session, 2026-12-13. Diagnostic only; ADR-005
blocks any production change.

**Controls (all passed before any interpretation).** C1 reproduces 25 / 14 / 31
and Bhairavi 1 / 6 / 4; the wrong set is exactly the six clips named in the plan;
0.8 x weighted-PCD similarity reproduces the Phase 1-D C0 scores (max difference
4.985e-11 over 70 clips x 7 ragas); shift 0 reproduces the unshifted similarity
exactly; nothing modified.

### Results (per-clip flags as fixed in the plan; counts are k of 6)

| Measurement | Result | Pre-registered term |
|---|---|---|
| E1 tonic-shift scan | 0/6 | "not implicated"; control 4/35 = 0.114, Bhairavi fraction 0.000 not above it, so "non-specific" |
| E2 weighted-cosine rank | **3/6** (`clean_3`, `Chintayama`, `Amba Kamakshi`: Bhairavi cosine rank 1) | partial |
| E4 nearest clip (cosine) | 1/6; excluding the two leakage-possible clips 1/4 (`Amba Kamakshi` -> `Bhairavi_clean_4`) | partial |
| E5 unweighted PCD, cosine | **5/6** (all but `Amba Kamakshi`: Thodi top, Bhairavi rank 2) | partial |
| E3 covariates | gated frames r = +0.067, gating_ratio r = -0.333, sa_hz r = -0.067 (+ = wrong clips higher; n = 6 vs 5) | descriptive only |

`H_NULL` (k = 0 on E1, E2, E4, E5) is **false**.

**E1 detail.** `R_null` = 35 bins (583 cents), logged before any wrong-clip flag.
The 25 calibration shifts are widely scattered: `[-25, -18, 2, 2, 3, 3, 3, 3, 3,
3, 3, 4, 4, 4, 4, 4, 5, 5, 15, 24, 27, 31, 32, 32, 35]`. The plan defined only
`R_null` = 36 as "not testable"; 35 is not that, so the label above is the
pre-registered one. *Observed fact, recorded for reading the result:* with
`R_null` = 35 the flag needs |s| = 36, a single shift, so it was almost
unsatisfiable; and the true raga ranks first at some shift within range for
**35/35** control clips and **6/6** Bhairavi wrongs. The 72-shift scan can
promote any raga. **E1 is therefore not informative either way**; "0/6" is not
evidence that tonic error is absent.

**E1b (descriptive, no flag).** `sa_hz` against `tonics.yaml` for the 18 varnam
files whose filename names a listed performer (performer from the filename: an
inference). No Bhairavi clip is in this set. Octave-folded differences: 4 files
within 40 cents (-38.0, -17.5, -27.5, -19.9), 5 between 200 and 400 cents (+217.7,
+200.3, +400.6, +352.4, +373.1), **9 between 462 and 500 cents** (+500.3, +487.5,
-490.3, -492.1, -488.0, -462.4, -464.7, -479.5, -472.0). *Not established:* that
the extractor is wrong in any file. The yaml holds **one tonic per performer**,
and a performer may have sung different recordings at different tonics.

### Post-run descriptive counts (NOT pre-registered; read from `per_clip_pcd_diagnostic.csv`)

Recorded because they bear on how to read E2 and E5. They add no flag and no
threshold.

| PCD-channel top equals the true raga (70 clips) | Count |
|---|---|
| weighted dot (production PCD channel) | 36 |
| weighted cosine | 40 |
| unweighted cosine | 36 |

Top-raga distribution over the 70 clips under weighted dot: Saveri **17** (it has
8 clips), Kalyani 16, Thodi 12, Abhogi 11, Shankarabharanam 8, Bhairavi **5**,
Mohanam 1. Under unweighted cosine: Kalyani 18, Thodi 16, Bhairavi **15**, Saveri
**6**, Shankarabharanam 8, Abhogi 5, Mohanam 2. Moving from weighted dot to
unweighted cosine, 12 clips lose a correct top (Kalyani 4, Thodi 3, Abhogi 2,
Saveri 2, Shankarabharanam 1) and 12 gain one (Bhairavi 5, Kalyani 3, Thodi 2,
Mohanam 1, Shankarabharanam 1); and Bhairavi becomes the top raga for **6 of the 59
non-Bhairavi clips** (weighted dot: 1; weighted cosine: 3).

### Reading (labelled)

- *Observed fact.* Replacing the weighted dot product with a scale-free score
  (E2) moves Bhairavi to first in 3 of the six wrongs, and dropping the IDF x
  Variance weighting (E5) does so in 5 of 6. In the production PCD channel
  Saveri is the top raga for 17 of 70 clips although it has 8.
- *Statistical inference / not made.* No test run. E5's 5/6 is **not specific to
  Bhairavi's wrongs**: the same change reshuffles correct tops one-for-one (12
  lost, 12 gained, net 0) and turns Bhairavi into a new attractor for non-Bhairavi
  clips. E2 is the cleaner of the two: it raises the PCD-channel top-1 count from
  36 to 40 overall.
- *Scientific interpretation, tentative.* E2 and E5 are consistent with the PCD
  dot product carrying a model-dependent bias (a hub effect) that favours Saveri,
  as the dyad channel did in Phase 1-C. They show a score form **could** account
  for 3 to 5 of the six wrongs, not that it does, and not that it would survive
  fusion with the dyad channel and the production margins. **Not established:**
  any end-to-end accuracy under a scale-free PCD score.
- *Hypothesis status.* `H_PCDSCALE` and `H_WEIGHT`: partly supported at channel-rank
  level, specificity unresolved. `H_MEANMODEL` (E4): weakly implicated, 1 clip.
  `H_TONIC`: **untested in effect** (E1 uninformative). `H_CLIP`: no clear
  separation at n = 6 vs 5. `H_DATA` / `H_SHARED-intrinsic`: untouched.
- *Relation to the record.* This partly answers the Phase 1-B question left in the
  plan ("tension"): per clip, scoring form matters for the PCD channel, which
  1-B's mean-similarity reading did not show. BUG-010 (hubness, parked 2026-03-12)
  is **not reopened** here; reopening is a decision for the researcher.

### Limits and carried-forward caveats

- n = 6 wrong clips, n = 11 Bhairavi clips, 70 total. One clip moves a rate by
  9 points. No significance test is run or claimed.
- 6 of 11 Bhairavi clips have no recoverable source; E4 leakage caveat stands.
- The E1b yaml scope is one value per performer; see above.
- Phase 1-D's carried caveats (Mohanam / kamas clip, 76 vs 75 feature files) are
  unchanged.

### Decision

**Phase 1-E COMPLETE.** Nothing modified, no production change, **no successor
phase authorised.** Candidate questions this raises, none designed: whether a
scale-free PCD score survives fusion with the dyad channel (an end-to-end test of
the kind Phase 1-D was); whether the Sa extractor disagrees with annotation in a
way that matters (E1b); and whether to append a Phase 1-B correction note. Each
needs the researcher's decision.

---

## Phase 1-F — scale-free PCD channel, end to end (EXECUTED 2026-12-13)

Pre-registration `7604e00` (RESEARCH_PLAN.md, "Phase 1-F"); script `2408e88`
(sha256 `a6f3e6bf...e581a`); researcher authorisation "Approved, write the Phase
1-F script and run it". Run on a clean tree at `2408e88`, Python 3.14.7, output
`Q003 Bhairavi Diagnosis results/run_20261213_231204_phase1f/` (gitignored).
Diagnostic only; ADR-005 blocks production change. **Exploratory:** the cosine
choice followed Phase 1-E on the same 70 clips (disclosed in the pre-registration).

### Controls (all passed)
L-056 assertions passed (70 clips, 70 folds, 7 ragas, models non-empty and
finite); cosine zero-norm count 0; F0 reproduced 25/14/31 and Bhairavi 1/6/4;
feature cache unchanged (76 files). `kappa` = 0.0308468 (per-fold ratio range
0.01635 to 0.07826), logged before any outcome.

### Observed facts (correct / wrong / UNKNOWN; argmax top-1; Saveri as top raga)
| Arm | c/w/u | argmax-correct | Saveri-top |
|---|---|---|---|
| F0 dot (control) | 25/14/31 | 40/70 | 16 |
| F1 cosine, literal thresholds | 40/29/1 | 41/70 | 10 |
| F2 cosine x kappa (primary) | 25/11/34 | 41/70 | 13 |
| F3 unweighted cosine (descr.) | 36/33/1 | 36/70 | 6 |

Paired F2 vs F0: gained-correct 5, lost-correct 5 (net 0); wrong->UNKNOWN 5,
correct->UNKNOWN 5, UNKNOWN->wrong 2, UNKNOWN->correct 5; correct->wrong 0,
wrong->correct 0. Lost-correct by raga: Abhogi 1, Kalyani 2, Saveri 1, Thodi 1.
Bhairavi under F2: 3/4/4 (F0 1/6/4). Of the six Bhairavi wrongs under F2:
three became UNKNOWN (clean_3, Chintayama, Amba Kamakshi), three stayed wrong
(clean_5, Nee Sari, Sri Raghuvara); none became correct.

### Verdict (rule fixed before the run): **Refuted**
Net correct +0 (rule: Refuted if <= 0). The wrong condition passed (11 <= 14);
the per-raga condition (<= 1 lost per raga) also failed (Kalyani lost 2), though
it was moot once net <= 0.

### Reading (labelled)
- *Observed.* With thresholds held fixed, scale-matching the cosine leaves
  correct unchanged and lowers wrongs from 14 to 11 only through abstention
  (decided accuracy 25/36 = 69.4% vs 25/39 = 64.1%). Per the Phase 1-D decision
  this is not an improvement in recognition. Argmax top-1 moves 40 -> 41, i.e. the
  ranking is essentially unchanged end to end.
- *Observed, F1.* Literal cosine collapses UNKNOWN (31 -> 1): correct 40 but
  wrong 29 (decided accuracy 40/69 = 58.0%, below baseline). This is the
  scale/threshold effect the pre-registration predicted; F1 carries no verdict.
- *Observed, F3.* Unweighted cosine: Bhairavi 9/2/0 but overall 36/33/1 and
  argmax 36/70 (below F0); Phase 1-E's E5 signal does not survive as a better
  classifier.
- *Interpretation (not a diagnosis).* Phase 1-E's channel-level PCD cosine signal
  (3 to 5 of 6 Bhairavi winners displaced) does not translate into an end-to-end
  gain once fused with the dyad channel under the frozen thresholds. Saveri's
  top count falls (16 -> 13 under F2) without raising correct.
- *Not established.* Whether a different dyad weight or threshold recovers the
  channel-level gain; that would be a new pre-registered phase, and any such
  retuning after seeing these results is barred by §19.

### Limits
n = 70, 11 Bhairavi clips; one clip is 1.4 points. `kappa` is label-free but is
computed on the same 70 held-out score vectors it is applied to (stated in the
plan); the per-fold ratio varies about 5x, so a single constant is a coarse
match. Exploratory (forking path disclosed). Phase 1-D carried caveats unchanged.

### Decision
**Phase 1-F COMPLETE.** Nothing modified, no production change, **no successor
phase authorised.** Hubness (BUG-010) is not reopened; that remains the
researcher's decision.

---

## Observation 2026-12-24: all phases above rest on an unchecked Sa

No phase is rewritten and no figure changes. On the 69-clip version our Sa differs from an outside
value on 26 of 44 checkable clips, including 4 of the 5 checkable Bhairavi clips, where ours sits on
Pa (`.ai-memory/bugs.md` BUG-020; `scripts/sandbox_tonic_evidence.py`). The six "clean" Bhairavi clips
are unchecked. The phase conclusions are therefore conditional on that Sa.

RESEARCH_PLAN.md (Phase 1-E limits) excluded a tonic cross-check for Bhairavi clips because the
Saraga values are automatic. The researcher approved using them on 2026-12-24, after they were
compared with the labelled scale. This is an observation, not a diagnosis of Bhairavi's failures.
Work: `docs/research/TONIC/ACTION_BOARD.md`.

**Later the same day.** All six "clean" Bhairavi clips also had an Sa that differs from the drone. With correct Sa,
Bhairavi still ranks first on only 3 of its 11 clips; Saveri is no longer its main confuser (4 to 2 of its misses in arm T1), Abhogi is
(`docs/research/TONIC/PRE_REGISTRATION.md` s.7). *Interpretation:* wrong Sa explains part of the Saveri pattern
described in Phases 1-A to 1-F, not Bhairavi's low result. Q-003 stays open; no phase is authorised.

## Check of the working swara table against a printed source (2027-01-02)

**Status.** A source check authorised by the researcher (work plan 3.3). No phase is authorised, no result is re-run, no script is changed, Q-003 stays open.

**Source.** Subbarama Dikshitar, *Sangita Sampradaya Pradarsini* (the title page of the translation gives 1905, its web page 1904), English web edition, Volume I, January 2008, sections 15.23 (Saveri, p. 248) and 20.9 (Bhairavi, pp. 389-390):
https://ibiblio.org/guruguha/ssp_cakram1-4.pdf. Read directly. It has no entry for Abhogi in that volume. Online pages for comparison: Wikipedia, "List of Janya ragas". *Limit:* one book of one tradition, and a modern translation; no teacher was asked.

**The table** is `RAGA_SWARAS` in `scripts/sandbox_absent_swara_v2.py`. Limitation 3 of Phase 1-C already called it a working definition.

| Raga | Table | Printed source | Online list | Finding |
|---|---|---|---|---|
| Bhairavi | R1 G2 M1 P D1 N2 | scale of mela 20 (R2 G2 M1 P D1 N2); the higher dha (D2) "in some places" | R2 G2 M1 P D2 N2 up, D1 down | **Table wrong: R1 should be R2, and D2 is missing** |
| Saveri | R1 M1 P D1, "G3, N3 sparingly" | ga and ni left out going up; going down, by tradition mostly the lower ga and ni (G2, N2), with G3 in some phrases | G3 and N3 going down | **Table incomplete, and the sources differ on which ga and ni** |
| Abhogi | R2 G2 **M2** D2 | not in this volume | R2 G2 M1 D2 | M2 does not match; already noted in L-046 |

**Consequences (labelled).**
- *Observed:* the table gives Bhairavi and Thodi the same notes. By both sources they differ in ri (R2 against R1), and Bhairavi also has D2. Any sentence that treats the two as identical in notes rests on a wrong table.
- *Observed:* the bin ranges beside the table are wrong as well (Pa at 450-517 cents; L-046).
- *No number changes.* The phase results compare measured histograms and note pairs, not this table. The Dhaivatam check (2026-10-28) set its windows independently of it.
- *Hypothesis, not tested:* if Saveri is mostly sung with the lower ga and ni, its notes are those of Thodi. That would fit the two models' near-equal histograms (correlation 0.97, `docs/research/TONIC/UNKNOWN_RAGA.md`) and Thodi clips taken for Saveri.
  If so, no histogram could separate the two well, and movement between notes would be needed. It could be tested on the existing clips by measuring the steady pitch of ga and ni in Saveri; that needs its own authorisation.

## Saveri: lower or higher ga and ni? (2027-01-02)

**Status.** Check of the hypothesis in the entry above, authorised by the researcher. Exploratory, on recordings already seen. Script: `scripts/sandbox_q003_saveri_bug025.py saveri`; its reading was fixed in the script before the run.
No phase is authorised, Q-003 stays open.

Share of the **lower** note (G2 against G3, N2 against N3; within 50 cents) among steady frames, middle clip (lowest to highest):

| Raga | ga, our clips + 25 new | ga, 62 outside recordings | ni, our clips + 25 new | ni, 62 outside recordings |
|---|---|---|---|---|
| **Saveri** | **0.21** (0.09 to 0.30) | **0.22** (0.17 to 0.36) | **0.22** (0.07 to 0.42) | **0.30** (0.21 to 0.35) |
| Shankarabharanam (G3, N3) | 0.18 | 0.20 | 0.27 | 0.33 |
| Thodi (G2, N2) | 0.51 | 0.48 | 0.57 | 0.51 |
| Bhairavi (G2, N2) | 0.68 | 0.62 | 0.54 | 0.50 |

- *Observed:* in none of the 24 Saveri recordings is the lower ga or ni in the majority. Saveri's shares are those of Shankarabharanam, not of Thodi.
- **The hypothesis is not supported.** By the fixed rule the measurement is only partly trusted: Thodi's ga should lie above 0.5 in the middle clip and gives 0.48 in one of the two groups, probably because its ga swings far up (*inference*). So: evidence against the hypothesis, not a clean refutation.
- *Not settled:* the printed book says the lower notes come **going down**. Too few steady notes remain when movements are split by direction (1 to 5 Saveri clips for ga, none for ni).
- *Consequence:* the near-equal average histograms of Saveri and Thodi (0.97, `TONIC/UNKNOWN_RAGA.md`) are not explained by a shared lower ga and ni. The cause stays open.

**Correction to the Saveri entry above, 2027-01-02, same day.** The script's rule, fixed before the run, was that Shankarabharanam and Thodi "must come out on their own sides, or the measurement is not trusted". For ga among the 62 outside recordings Thodi gave 0.48, so **that control failed** and that group's ga figures are not to be used.
What is left: ga in our clips and the 25 new ones (Saveri 0.21, Thodi 0.51, a narrow pass), and ni in both groups (Saveri 0.22 and 0.30, Thodi 0.57 and 0.51). These still speak against the hypothesis; "partly trusted" was too mild. The "Consequence" line holds only for steady frames in those groups, and movement going down remains unmeasured.
