# Q-003 — Research Plan

**Gate question.** Is Bhairavi (14% LOO, the weakest raga) limited by
**representation** or by **dataset diversity**?

**Purpose.** Q-003 is a diagnostic gate placed **before** any ML or feature
investment. The goal is not higher accuracy; it is identifying the bottleneck
correctly.

**Status of the gate: ACTIVE — UNANSWERED.** Current state is owned by
`PROJECT_STATUS.md` → Research Gates. The detailed phase record is
`docs/research/Q-003/PHASE_LOG.md`. This document holds **methodology for the
next phase only**; it does not restate results.

> **Why this file exists.** `CLAUDE.md` §4a places "the active research plan" at
> level 3 of the source-of-truth hierarchy. Q-003 had no such document — its
> plan lived in successive external directives, which meant it did not survive
> between sessions. Recorded as finding **H-2** in
> `docs/repository-consistency-audit.md`. This file closes that gap.

---

## Phase 1-D — pre-registration (DESIGNED, AUDITED, **NOT EXECUTED**)

**Question.** Does normalised dyad similarity materially change **recognition**
— not channel rank — when its influence on the score is held constant?

> **Update 2026-11-19: EXECUTED** on the researcher's authorisation, at script
> commit `700906d`. The text below is the unchanged pre-registration; results are
> in `PHASE_LOG.md` ("Phase 1-D — model-norm dyads at matched influence").

**Authorisation status (as of design, superseded by the note above): NOT AUTHORISED.** Designed and design-audited. Two
required corrections (F1, F2 below) were identified by the audit and are folded
into the design as written here. Execution needs separate, explicit approval.

### Starting evidence

From verified Phase 1-C (`run_20260825_202704_phase1c/`, commit `18b1eaf`):

- dyads explain **3 of 4** Bhairavi UNKNOWNs and **0 of 6** wrong answers;
- `pcd_top` equals the winner in **6/6** wrong clips;
- cosine moves Bhairavi **0/11 → 8/11** channel leadership, Saveri 8/11 → 2/11;
- **per-clip cosine values and margins were not captured** and are unrecoverable
  without a rerun.

### Hypotheses

Kept strictly separate. None is selected by this phase.

| | Hypothesis |
|---|---|
| `H_SCORE-practical` | The dyad channel's information loss is a scoring artifact that **materially changes classifications** when corrected at matched influence |
| `H_SCORE-cosmetic` | The channel reordering is real but too small at `DYAD_WEIGHT = 0.2` to change decisions |
| `H_TRADE` | Normalisation redistributes error — Bhairavi improves, other ragas degrade |

`H_DATA`, `H_REP`, `H_SHARED-measured` and `H_SHARED-intrinsic` are **not under
test here**; their status carries forward from Phase 1-C unchanged.

### The scale problem this phase exists to avoid

Raw dyad similarities span **0.0014–0.0094**; weighted PCD similarities are
**~0.016–0.020**. At `DYAD_WEIGHT = 0.2` the dyad channel contributes roughly
**2–12%** of score magnitude. Cosine similarities are order **0.1–1.0** —
roughly **100× larger**.

**Substituting cosine at the unchanged weight would test re-weighting
confounded with normalisation, not normalisation.**

### Experimental conditions

| | Condition | Dyad similarity | Weight | Role |
|---|---|---|---|---|
| **C0** | PCD ONLY | — | `DYAD_WEIGHT = 0` | **Effect ceiling.** Bounds the entire phase |
| **C1** | BASELINE | `0.5·(dot(x_up, m_up) + dot(x_dn, m_dn))` | 0.2 | Production. **Must reproduce 25c/14w/31u** |
| **C2** | MODEL-NORM, MATCHED | `γ · 0.5·(dot(x_up, m_up/‖m_up‖) + dot(x_dn, m_dn/‖m_dn‖))` | 0.2 | **Primary test** |
| **C3** | MODEL-NORM, NAIVE | same as C2 with `γ = 1` | 0.2 | **Control only. NEVER a promotion candidate** |

**What C1 → C2 → C3 decomposes into.** Because ranks are invariant under
multiplication by a positive scalar, **C2 and C3 produce identical dyad-channel
rankings**. Therefore:

- **C1 → C2** = the normalisation effect, at matched channel influence
- **C2 → C3** = the pure effective-weight effect, at fixed normalisation

That is an orthogonal factorisation, and it is the design's main strength.

**C3 and L-017.** C3 knowingly reproduces the dyad-heavy configuration L-017
rejected ("Don't increase dyad weight until training data is sufficient —
15-20 clips minimum"). It is a control that quantifies the confound C2 removes.
It must never be read as a tested candidate.

### Scale-control method (pre-registered formula)

What moves rankings is not a channel's magnitude but its **spread across
candidate ragas within a fold**.

```
For LOO fold f over the 7 candidate ragas r:
    S_raw(f) = std_r[ d_raw(f, r) ]
    S_nrm(f) = std_r[ d_nrm(f, r) ]

    γ = mean_f[ S_raw(f) ] / mean_f[ S_nrm(f) ]     ← one global scalar
```

- γ is computed deterministically from all 70 folds **before any accuracy is
  computed**, so it cannot be tuned to an outcome.
- It equalises the dyad channel's mean cross-raga spread between C1 and C2 —
  matched influence on score *differences*.
- **PCD, weights, margins, `ALPHA` and every production parameter are
  untouched.** `DYAD_WEIGHT` stays 0.2.
- γ's value must be reported.

**Pre-registered sensitivity variants** (reported, not separate conditions):
per-fold `γ(f) = S_raw(f)/S_nrm(f)`, and the same matching using `max−min`
instead of `std`. Both named now so neither is a post-hoc choice.

### Required corrections from the design audit

| | Change | Status |
|---|---|---|
| **F1** | **C2 must be model-norm-only, not full cosine.** Full cosine divides by `‖m_r‖` (per-raga, rank-changing — the mechanism) **and** by `‖x‖` (constant across ragas, rank-neutral, but it rescales the channel per clip against the **absolute** thresholds `MARGIN_STRICT`/`MIN_MARGIN_FINAL`). Phase 1-C's 8/11 is attributable **entirely** to the model-norm term; the clip-norm term played no part in it and would contaminate an end-to-end measurement | **REQUIRED — folded in above** |
| **F2** | Import `MIN_STABLE_FRAMES` from `recognize_raga_v12.py:27` rather than redeclaring it. ADR-015 is **ACTIVE, locked**; the Phase 1-C script violated it at line 69 and that violation is preserved for provenance, but Phase 1-D must not repeat it | **REQUIRED** |
| **F3** | Capture per-clip **values**, not only ranks — all conditions, all seven ragas, plus per-clip margins, γ, and per-fold `S_raw`/`S_nrm`. Closes the Phase 1-C gap | **REQUIRED** |
| **F4** | Consider matching on the **decision-relevant** statistic. The decision rule consumes top1−top2 of the combined score and the dyad channel enters additively, so its decision-relevant contribution is its own top1−top2 gap, not its σ across all seven ragas | **RECOMMENDED** |
| **F5** | Add **C0 = PCD only**. `L-045` swept 0.6/0.4, 0.7/0.3 and 0.8/0.2 but **never tested PCD-only**, so this is new information and it bounds the phase: if C0 ≈ C1 the dyad channel is nearly inert at weight 0.2 and no dyad-side change can exceed that difference | **RECOMMENDED — folded in above** |

### Free correctness check the design must exploit

A model-norm-only C2 **must reproduce Phase 1-C's dyad ranks exactly**:

```
Bhairavi 8/11 · Thodi 5/11 · Kalyani 9/14 · Saveri 5/8
Shankarabharanam 4/9 · Mohanam 3/10 · Abhogi 1/7
```

If it does not, the implementation is wrong. See Stop condition 3.

### Metrics

**Per clip, per condition:** dyad similarity for all 7 ragas; dyad rank of the
true raga; dyad leader; final score per raga; final margin; tier; predicted;
outcome.

**Aggregate:** C/W/U per raga and overall, every condition.

**Bhairavi-specific:** C/W/U; dyad rank distribution; dyad leader distribution.

**Saveri attraction, specifically:** Bhairavi clips where Saveri leads the dyad
channel; Bhairavi wrongs predicted Saveri; Saveri's total incoming errors.

**Alternative-explanation test.** Report **delta versus concentration rank**.
Dividing by `‖m_r‖` could simply install a diffuse-favouring prior with Bhairavi
incidentally diffuse. Phase 1-C's own numbers argue against it — concentration
ascending is Mohanam 0.0602 < Abhogi 0.0700 < **Bhairavi 0.0792** < Kalyani
0.0847 < Shankarabharanam 0.0912 < Thodi 0.0989 < Saveri 0.1377, while deltas
are Mohanam +1, Abhogi +1, **Bhairavi +8**, Kalyani −1, Shankarabharanam 0,
Thodi −2, Saveri −1. **Not monotone in diffuseness.** This must be reported
explicitly; it is the strongest available discriminator between "corrects a
distortion" and "changes the prior".

**Optional:** dyad discrimination ratio per raga per condition, using the
repository's own definition (`L-026`: self-similarity ÷ mean-other-similarity;
>1.5× useful, >2× strong). Bears on ADR-005's revisit gate, which is closed
regardless.

**Reported constants:** γ, mean `S_raw`, mean `S_nrm`.

### Outcome stratification

**correct / wrong / unknown reported separately and never pooled** — overall,
per raga, and for Bhairavi. Plus a **condition transition matrix**: every clip
that changes category, with direction.

**Pre-registered primaries:** Bhairavi and the 70-clip overall. Everything else
is context. With 4 conditions × 7 ragas × 3 outcome categories the over-reading
risk is real and no significance test is available to restrain it.

### Controls

1. **C1 must reproduce the canonical baseline exactly** — 25c/14w/31u; Bhairavi
   1/6/4; Saveri 4 / Thodi 2 (`evaluation-protocol.md` §7b).
2. Raw-count replication check, as Phase 1-C (`np.allclose` on all 70 clips).
3. **All seven ragas reported**, not only Bhairavi — Phase 1-C showed
   normalisation *costs* Thodi (−2), Kalyani (−1), Saveri (−1) at channel level.
4. Thodi retained as the n=11 matched control.

### Confounds — stated, not solved

1. **Intrinsic and unavoidable:** normalisation changes the channel's *geometry*,
   not only its scale. Scale can be matched; geometry cannot. This phase isolates
   "normalised vs not, at matched influence" — the closest achievable to the
   question, **not** a clean decomposition.
2. γ is data-derived. The pre-registered formula prevents tuning; it remains
   data-dependent.
3. A global γ over- or under-matches individual folds. The per-fold sensitivity
   check bounds this; it does not remove it.
4. **Bhairavi provenance: 6 of 11 clips (`Bhairavi_clean_1..6`) have no
   recoverable composition, performer or source identity.** Carried forward.
5. **n = 11. A change of 1–3 clips is not statistically meaningful.** No
   significance test is available or claimed. Every comparison is descriptive.
6. LOO's one-fewer-clip disadvantage for the true raga is identical across
   conditions — it cancels in the comparison, not in absolute figures.

### Interpretation matrix — fixed before execution

| Bhairavi C2 vs C1 | Overall (70 clips) C2 vs C1 | Reading |
|---|---|---|
| improves | improves or flat | **`H_SCORE-practical` supported.** A candidate correction — still requires its own ADR and separate authorisation |
| improves | degrades | **`H_TRADE` supported.** Not a fix; error redistribution |
| unchanged | any | **`H_SCORE-cosmetic` supported.** Channel reordering does not survive to decisions |
| degrades | any | **Contradicts the Phase 1-C channel finding. Report the contradiction; do not rationalise it** |

**C3 is read only as** the magnitude of the confound the matching removed. Never
as a result about normalisation.

**Fixed non-inferences:**

- No rank change may be called causal.
- No accuracy claim without the end-to-end numbers.
- **Phase 1-D may observe changes among the six wrong clips but may not diagnose
  why PCD selects Saveri/Thodi.** That is a separate unresolved question. The
  tension is real — cosine ranks Bhairavi #1 in 6/6 wrong clips, so movement
  there is possible; movement is an observation, not an explanation.
- **No production change follows from Phase 1-D alone.** See ADR-005 below.

### Stop conditions

1. C1 fails to reproduce the canonical baseline → **STOP**, emit nothing
   interpretive.
2. Raw-count replication fails on any clip → **STOP**.
3. **C2's dyad ranks do not reproduce Phase 1-C's** (Bhairavi 8/11 etc.) →
   **STOP**; the implementation is wrong.
4. `S_nrm(f) ≈ 0` in any fold, making γ degenerate → **STOP** and report.
5. Any production, dataset, feature-cache or artifact file shows modified →
   **STOP**.
6. Regardless of outcome: **report and stop.** No promotion, no production edit,
   no documentation edit without separate authorisation.

### ADR-005 forecloses promotion regardless of outcome

`adr.md` ADR-005 is **ACTIVE**, and its revisit gate reads:

> *"Revisit when per-raga clip counts reach **15-20+** and dyad discrimination
> ratio exceeds **2.0x**."*

Both conditions must hold. **Bhairavi has 11 clips — the first condition is
unmet.** Therefore **even a strongly positive C2 cannot license a production
change.** Phase 1-D is diagnostic only, and its report must say so. This is
pre-registered, not to be discovered afterwards.

### Required artifacts

`per_clip_by_condition.csv` · `condition_transitions.csv` ·
`phase1d_measurements.json` · `run_metadata.json` — the last recording γ, mean
`S_raw`, mean `S_nrm`, all imported constants, commit, software versions, and
every negative assertion (`modified_production_code: false`, etc.) as Phase 1-C
did.

### Reproducibility requirements

- The sandbox must be **committed with or before execution** — Phase 1-B and 1-C
  were pinned retroactively in `9b1dd6d`; Phase 1-D should not repeat that.
- Constants **imported, never re-declared** — ADR-015 (see F2).
- Fully deterministic: LOO is exhaustive and Phase 1-D introduces **no
  sampling**, so no seed is required. Any future sampling must pre-register one.

### Exact execution command

```
cd D:\Swaragam\scripts
PYTHONIOENCODING=utf-8 ..\my_virtual_env_swarag\Scripts\python.exe sandbox_q003_phase1d_normalized_dyads.py
```

### Design-audit verdict

**Ready to execute after F1 and F2**, which are folded into the design above.

Why the corrected design is valid: the PCD channel is **provably invariant**
across conditions (`idf_var_weights()` at `confusion_matrix_audit.py:96-103`
reads only `m["pcd"]`), so any difference is attributable to the dyad channel
alone; C1→C2 isolates the model-norm correction at matched influence; C2→C3
isolates effective weight at fixed normalisation; C2 carries a free correctness
check against Phase 1-C's published ranks; outcomes are stratified; and every
conclusion is fenced by ADR-005 and by the n=11 descriptive-only constraint.

---

## After Phase 1-D

**The six PCD-driven wrong answers remain unexplained and hold the majority of
Bhairavi's failure mass.** Phase 1-A eliminated PCD *overlap*; Phase 1-C showed
PCD nonetheless selects all six winners. No phase has explained them, and
Phase 1-D is explicitly barred from doing so.

That investigation is the natural successor and has **not** been designed.
Sequencing is a decision for the researcher, not an inference from this plan.

> **Update 2026-11-19:** the successor is now designed as Phase 1-E, below,
> **not executed and not authorised**.

---

## Phase 1-E — pre-registration (DESIGNED, **NOT EXECUTED, NOT AUTHORISED**)

> **Update 2026-12-13: EXECUTED** on the researcher's authorisation (script
> `096d226`). The text below is the unchanged pre-registration; results are in
> `PHASE_LOG.md` ("Phase 1-E"). "NOT AUTHORISED" in the heading describes the
> state at design time.

**Question.** Why does the **PCD channel** put Saveri or Thodi above Bhairavi on
the six clips Bhairavi gets wrong? This is the gap left open by Phase 1-A
(overlap eliminated), 1-C (PCD selects all six winners) and 1-D (barred from
explaining them).

**Status.** Designed 2026-11-19 at the researcher's request. Designing a phase
does not authorise running it (CLAUDE.md §17a). The script does not exist yet; it
is written and committed **before** the run, as in Phase 1-D. ADR-005 blocks any
production change regardless of outcome: **diagnostic only.**

### Starting evidence (read from `run_20261119_182322_phase1d/per_clip_by_condition.csv`, condition C0)

*Observed fact.* The six wrong clips under the canonical C1 run are
`Bhairavi_clean_3`, `Bhairavi_clean_5`, `Nee Sari evvaramma`,
`Rithvik Raja - Chintayama Kanda`, `Sanjay Subrahmanyan - Sri Raghuvara Sugunaal`,
`Vignesh Ishwar - Amba Kamakshi`. On the PCD score alone (C0 score = 0.8 x
weighted PCD similarity) Bhairavi is **rank 2 in five of the six** and rank 5 in
`clean_5`; the gap to the winner is 0.0009-0.0030 in score units. Winners: Saveri
4 (`clean_3`, `clean_5`, `Chintayama`, `Amba Kamakshi`), Thodi 2 (`Nee Sari`,
`Sri Raghuvara`). *Not established:* why.

### Relation to the earlier record (checked 2026-11-19, not silently reconciled)

- **Phase 1-B, mechanisms A and B ("weighted PCD magnitude / similarity: NOT
  SUPPORTED").** E2 and E5 below partly revisit this, at **per-clip rank** level
  rather than 1-B's mean similarity and n = 6 correlations. 1-B measured a
  weighted-PCD L2 ratio Saveri/Bhairavi of **1.12x** (vs 1.76x for dyads), so a
  weak E2 signal is the prior expectation; this phase does not assume it.
- **Tension, reported not edited.** 1-B concluded "PCD similarity is not the
  mechanism" from Bhairavi's *mean* weighted PCD similarity (0.020005 vs Saveri
  0.019748). Its own per-clip table shows PCD ranks Bhairavi first in only 4 of 11
  clips, and Phase 1-C then showed PCD selects all six wrong winners. 1-B's
  sentence therefore holds for the mean and not per clip. The log is append-only;
  a correction note is a separate decision for the researcher.
- Phases 1-A (overlap), 1-C (dyad channel) and Corrections C-6/C-7/C-8 were read;
  none is repeated or contradicted by E1-E5 apart from the point above.

### Hypotheses (distinct; the run selects none)

| ID | Statement | Measurement |
|---|---|---|
| `H_TONIC` | The clip's PCD is rotated relative to the model (Sa error) | E1 |
| `H_PCDSCALE` | PCD dot-product rewards model concentration, as the dyad channel does (1-C) | E2 |
| `H_WEIGHT` | The IDF x Variance weighting, unique to the PCD channel, is what favours the winner | E5 |
| `H_MEANMODEL` | Bhairavi is not well described by one mean PCD; single clips would match | E4 |
| `H_CLIP` | The wrong clips differ in measurable signal quality | E3 (descriptive) |
| `H_NULL` | None implicated | all |

### Common machinery

Imported, never re-declared (ADR-015): `N_BINS, EPS, PCD_WEIGHT` from
`recognize_raga_v12`; `load_clips, compute_features, idf_var_weights` from
`confusion_matrix_audit`; run scaffolding (`BASE_DIR, RESULTS_ROOT, _versions,
_git_commit`) from the Phase 1-D script. Exhaustive LOO over the canonical 70
clips; per fold, models and IDF x Variance weights are rebuilt from the other 69
clips (as in `run_loo_cm` of `confusion_matrix_audit.py`). numpy only
(`scipy.stats` is blocked on this machine). Deterministic, no seed. Output to a new
timestamped `run_<ts>_phase1e/` (never overwritten).

### Measurements

**E1 — tonic-shift scan (`H_TONIC`).** A tonic error rotates the *whole* clip, so
the test is applied to the clip against **all seven** models at the same shift.
For each held-out clip, roll its raw PCD by every integer shift s in -36..+35
bins (1 bin = 1200/72 cents; s = 0 is the unshifted clip), apply the fold weights
and score against each raga model exactly as production does.
- *Calibration, computed and logged first, before any wrong clip's E1 values:*
  for each of the 25 clips correct under C1, s* = the shift that maximises the
  similarity to its **true** raga (ties to the smaller |s|); `R_null` = max
  circular |s*| over those 25. All 25 values are logged. **Degenerate case:** if
  `R_null` = 36 (the maximum possible) the flag below cannot be satisfied and E1 is
  reported **"not testable"**, not "not implicated".
- *Implicated, per wrong clip:* there is a shift s with circular |s| > `R_null`
  at which Bhairavi has the highest similarity of the seven ragas.
- *Also recorded, never flagged:* whether Bhairavi ranks first at some shift with
  0 < |s| <= `R_null` (ordinary jitter range).
- *Permissivity control:* the same rule applied, for the true raga, to every
  non-correct clip that is **not Bhairavi** (the 8 non-Bhairavi wrongs and the 27
  non-Bhairavi UNKNOWNs). E1 is reported **specific** only if the Bhairavi-wrong
  implicated fraction is strictly greater than the control fraction; otherwise
  **non-specific** (a 72-shift scan can raise any score).
- *E1b, descriptive calibration, no flag:* `datasets/carnatic_varnam_1.0/
  Notations_Annotations/annotations/tonics.yaml` lists one tonic (Hz) for each of
  six performers. For the 18 feature files whose filenames name one of those
  performers (**provenance by filename, an inference**; no Bhairavi clip is among
  them), report the circular octave-folded difference in cents between `sa_hz` and
  that tonic. The yaml gives one value per performer, so a disagreement is **not**
  evidence of extractor error: the performer may have used another tonic.

**E2 — scale-free PCD rank (`H_PCDSCALE`).** Per fold, replace the weighted dot
product with the weighted cosine (clip and model vectors as produced by the
production weighting, divided by their L2 norms). Only the **rank** is read, so no
scale matching is needed. Record the true raga's cosine rank, whether the cosine
top differs from the dot top, and per-raga mean model L2 norm.
- *Implicated, per wrong clip:* Bhairavi is cosine rank 1.
- *Base rate:* over all 70 clips, how often the cosine top differs from the dot top
  and how often that change lands on the true raga.

**E3 — clip covariates (`H_CLIP`, descriptive only).** For the 11 Bhairavi clips:
gated-frame count (`len(cents_gated)`), `gating_ratio`, `sa_hz`. Six wrong vs five
others, rank-biserial effect size only. No p-value, no threshold, no flag; n = 6
vs 5.

**E4 — nearest clip vs mean model (`H_MEANMODEL`).** Per fold, weighted-normalise
every training clip's PCD with the fold weights and compute its **cosine**
similarity to the held-out clip (so that E4 does not inherit the concentration
effect E2 tests); report the dot-product 1-NN beside it as description only. Read
the 1-NN raga.
- *Implicated, per wrong clip:* the cosine 1-NN raga is Bhairavi.
- *Base rate:* 1-NN correct / wrong over all 70 clips beside the centroid
  baseline. A nearest neighbour is a maximum over each class's clips, which favours
  larger classes (Kalyani 14 vs Saveri 8); recorded as a confound.
- *Leakage caveat, applied in advance:* `Bhairavi_clean_1..6` have no recoverable
  source identity (PROJECT_STATUS composition-identity audit), so a neighbouring
  clip may come from the same recording. An E4 flag on `clean_3` or `clean_5` is
  recorded but labelled **leakage-possible**.

**E5 — unweighted PCD rank (`H_WEIGHT`).** Rank the true raga using the plain mean
PCD models with **no** IDF x Variance weighting, by dot product and by cosine.
- *Implicated, per wrong clip:* Bhairavi is rank 1 under the unweighted **cosine**
  (the unweighted dot product is reported beside it).
- *Base rate:* over all 70 clips, the number whose top raga changes relative to the
  weighted dot top, and how many of those land on the true raga.

### Reporting rules (fixed now, so nothing is defined after the result)

- Per wrong clip: one row of E1, E2, E4, E5 flags plus E3 covariates. Summaries are
  counts k out of 6, **reported twice for E4: k_all, and k excluding the two
  leakage-possible clips (out of 4)**. Terms: **k = 0** "not implicated";
  **0 < k < n** "partial"; **k = n** "consistent with being the sole mechanism".
  These describe a count; no hypothesis is accepted or rejected on k.
- `H_NULL` (k = 0 on E1, E2, E4, E5) is a valid result and is reported as such. It
  would leave `H_DATA` and `H_SHARED-intrinsic` untested, not confirmed.
- **Abstention is not improvement** (researcher decision 2026-11-19): E1, E2, E4
  and E5 read ranks and per-clip similarities, so no wrong-to-UNKNOWN conversion
  enters any flag. Correct, wrong and UNKNOWN are never pooled.
- No significance test is run (n = 6, several measurements). Effect sizes only
  where stated (E3). No threshold is introduced anywhere except `R_null`, whose
  formula is fixed above.

### Stop conditions

1. C1 does not reproduce 25 correct / 14 wrong / 31 unknown, or the wrong set is
   not exactly the six clips named above.
2. 0.8 x weighted-PCD similarity does not reproduce the Phase 1-D C0 score for
   every raga on every clip (absolute difference <= 1e-9, a floating-point
   tolerance), or shift s = 0 does not reproduce the unshifted similarity exactly.
3. Dirty git tree at start, or the feature-cache fingerprint (file count and
   hashes) differs before vs after.
4. `R_null` is not logged before the wrong clips' E1 values are computed.
5. Any non-finite similarity or zero-norm vector in E2, E4 or E5.
6. Nothing modified (production code, features, datasets, thresholds, weights).
7. On completion: report and stop. No successor phase is proposed as authorised.

### Confounds (stated, not solved)

- Clip identity: 6 of 11 Bhairavi clips have no recoverable source; E4 leakage
  caveat. n = 11, so one clip moves a rate by 9 points.
- E1 uses 72 shifts: a best-shift score is a maximum over many, hence the
  permissivity control. A shift that helps a clip is not shown to be a tonic
  *error*. Independent tonic evidence is limited to what was checked: Saraga
  `.ctonic.txt` files are described as automatically extracted, and `tonics.yaml`
  gives six per-performer values, none for a Bhairavi clip. A tonic cross-check
  for Bhairavi clips is therefore **excluded**.
- E2, E4 and E5 hold the 69-clip fold weights fixed (E5 removes them), so none of
  them speaks to the weighting's *construction*, only to its presence.
- A flag shows that a hypothesis *could* account for a clip, not that it does.

### Required artifacts and reproducibility

`per_clip_pcd_diagnostic.csv`, `e1_shift_scan.csv`, `phase1e_measurements.json`,
`run_metadata.json` (git commit, script sha256, Python and numpy versions,
feature-cache fingerprint), preserved per CLAUDE.md §11. Script:
`scripts/sandbox_q003_phase1e_pcd_winner.py` (to be written and committed before
execution).

### Exact execution command (after approval and after the script is committed)

```
D:\Swaragam\my_virtual_env_swarag\Scripts\python.exe scripts\sandbox_q003_phase1e_pcd_winner.py
```

### Open decisions for the researcher

1. Authorise writing the script, committing it, and executing Phase 1-E.
2. Whether to append a correction note to Phase 1-B for the mean-vs-per-clip
   tension above.

---

## Phase 1-F — pre-registration (DRAFT 2026-12-13, **NOT EXECUTED, NOT AUTHORISED**)

> **Update 2026-12-13: EXECUTED** on the researcher's authorisation (script
> `2408e88`). The text below is the unchanged pre-registration; results are in
> `PHASE_LOG.md` ("Phase 1-F"); verdict **Refuted**. "DRAFT / NOT AUTHORISED"
> describes the state at design time.

**Status.** Draft for the researcher's review. Designing a phase does not
authorise running it (CLAUDE.md §17a). No script exists. Verdict rules below are
the drafter's proposal and are the researcher's to change *before* any run.
ADR-005 blocks production promotion regardless of outcome: **diagnostic only.**

**Question.** Does replacing the PCD channel's dot product with a cosine
(scale-free) change the end-to-end fused decision on the 70-clip LOO?

**Why this phase.** Phase 1-E (`PHASE_LOG.md`) observed, on the PCD channel only,
that cosine puts the true raga on top more often than the dot product
(40 vs 36 of 70, post-run count) and that Saveri is the dot-product top raga for
17 of 70 clips while having 8. That was a channel-level observation; no
end-to-end result exists. **Forking-path disclosure:** the cosine choice was made
after seeing Phase 1-E on these same 70 clips. This is exploratory, not
confirmatory.

### Hypotheses
- **H_SCALEFREE:** the dot product's magnitude sensitivity produces hub errors;
  a scale-free PCD channel gives more correct decisions without more wrongs.
- **H_NULL:** no net gain.

### Arms (all on the identical 72-bin IDF x variance weighted, L1-normalised
vectors and identical LOO folds as Phases 1-D/1-E; dyad channel = raw, unchanged)
- **F0 (control, dot):** `0.8*dot + 0.2*raw_dyad`. **Must reproduce 25/14/31**
  and Bhairavi 1/6/4 exactly, else STOP.
- **F1 (literal cosine):** PCD term = `cos(pcd_w, mw)` where
  `cos(a,b) = a.b / (||a||2 * ||b||2 + EPS)`, same fusion weights, margin
  thresholds unchanged (`MARGIN_STRICT=0.003`, `MIN_MARGIN_FINAL=0.001`).
- **F2 (scale-matched cosine, primary):** as F1 but the PCD cosine term is
  multiplied by one global constant `kappa`, computed **label-free** before
  scoring as the mean over the 70 folds of
  `std_over_ragas(dot score) / std_over_ragas(cos score)`. It is printed and
  logged before any outcome is tallied, and never adjusted afterwards. It uses
  only score spreads, never labels, outcomes or margins, and is not tuned to
  match thresholds. It is computed from the same 70 held-out score vectors being
  evaluated (no separate reference set exists), which is label-free but not
  independent of the evaluation data; this is stated as a limit.
  *Reason:* cosine values are far larger than L1-dot values, so F1's fixed
  thresholds would nearly eliminate UNKNOWN and convert abstentions into wrongs
  for scale reasons alone. F1 is kept so that effect is visible, not hidden.
- **F3 (descriptive only):** unweighted cosine (Phase 1-E's E5 variant).

**Zero-norm rule.** If any vector norm is below `EPS`, the cosine is defined as
0.0 and the event is counted and logged. Expected count 0; a non-zero count
STOPs the run for review.

### Reporting (fixed now)
Per arm: correct / wrong / UNKNOWN, overall and per raga, as separate columns;
**threshold-free argmax top-1 correct count** (so the scale shift cannot hide a
result); paired table versus F0 (clips gained correct, lost correct,
wrong->UNKNOWN, correct->UNKNOWN, UNKNOWN->wrong). Per Phase 1-D's recorded
decision, **wrong->UNKNOWN is not counted as an improvement**;
correct->UNKNOWN is a degradation. Sign test on discordant correct pairs is
reported (numpy, exact binomial; no `scipy.stats`) but the verdict is by counts
(L-052). Mechanism checks, not success criteria: count of clips with Saveri as
the top fused raga (F0 vs each arm); the six Bhairavi wrongs' outcomes under each
arm (post-hoc-selected set, not a verdict input).

### Proposed verdict (on F2 versus F0; researcher may change before the run)
| Verdict | Condition |
|---|---|
| Supported | net correct >= +3, wrong <= F0 wrong, no raga loses more than 1 correct clip |
| Inconclusive | net correct +1 or +2, or net >= +3 but a wrong/raga condition fails |
| Refuted | net correct <= 0 |

A one-clip change is 1.4 percentage points at n=70. F1, F3 and argmax counts
carry no verdict. No threshold, exclusion, weight or null is altered after the
run (§19).

### Stop conditions
F0 does not reproduce 25/14/31; dirty working tree; feature-cache fingerprint
changes; zero-norm count > 0; `kappa` non-finite. **L-056:** the script asserts,
before scoring, that the clip count is 70, there are 7 ragas, every raga model
is non-empty and finite, and the fold list is non-empty; any failure stops the
run so an empty load cannot masquerade as a match.

### Not decided here (researcher-owned)
Whether to run at all; the verdict table; any fusion or threshold retuning
(none proposed).
