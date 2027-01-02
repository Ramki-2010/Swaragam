# TONIC corrections: action board

**The one place that tracks these items.** `PROJECT_STATUS.md` links here. Plan approved by the
researcher on 2026-12-24. Evidence: `scripts/sandbox_tonic_evidence.py` (exploratory; output under
`Tonic results/`, gitignored). A Research Review Board run on 2026-12-23 prompted this work; its
provenance is recorded in `docs/review-board/PROVENANCE.md`, entry "2026-12-24 - tonic_first". The evidence
here still rests on the scripts, not on the Board (ADR-019).

**Decision rule (researcher, 2026-12-24).** A corrected Sa goes into the next dataset version because
it is correct, not because accuracy rises. The accuracy effect is reported either way.

| # | Problem | Action | Record | Status |
|---|---|---|---|---|
| 1 | Our Sa differs from an outside value on 26 of 44 checkable clips | Test, then correct in the next dataset version | BUG-020 | Tested 2026-12-24 (`PRE_REGISTRATION.md` s.7) and 2026-12-26 on all 69 (s.8); corrected in v1.4.0, built 2026-12-26 (`CORRECTED_VERSION_DRAFT.md`); v1.3.2 and the app unchanged |
| 2 | The stability gate keeps silence as Sa and drops steady notes around Sa | Test a repaired gate | BUG-021 | Tested 2026-12-24: little effect alone; repaired gate used in v1.4.0 on correctness |
| 3 | `recognize_raga()` skips the gate its models were built with | Test which way to align; fix later | BUG-022 | Tested 2026-12-24 with matched ungated models (arm T4); fix not authorised in production. Done in the home-beta path only, 2026-12-26 (`BETA.md`) |
| 4 | 25 clips have no outside Sa | Measure from the drone; researcher settles unclear ones by ear | `DRONE_METHOD.md` | Done 2026-12-26: 24 from the drone, `Kalyani_clean_3` sung by the researcher and in agreement with the drone |
| 5 | L-046 looked for Abhogi's absent Pa at 450-517 cents (Pa is about 702) | Dated correction; not reopened | L-046 | Done 2026-12-24 |
| 6 | Status page: Abhogi "subset of Kalyani"; Q-001A "adequate"; stale lines | Dated corrections | `PROJECT_STATUS.md` | Done 2026-12-24 |
| 7 | Three `.vocal` clips are full mixes (Kamakshi, Amba Kamakshi, Evarura) | Recorded | `datasets.md` | Done 2026-12-24 |
| 8 | Batch timeout does not stop a hung file | Logged | BUG-023 | Logged; fix not authorised |
| 9 | Extraction runs one file at a time | Parallel runner, byte-identical output required | `scripts/extract_parallel.py` | Done 2026-12-24: 69 of 69 byte-identical, 1142 s with 8 workers |
| 10 | Earlier results used an unchecked Sa | One dated caveat; no old number changes | Q-003 PHASE_LOG, `PROJECT_STATUS.md` | Done 2026-12-24 |
| 11 | "Clean" files had no known source | Likely YouTube matches recorded | `LICENCE_PREP.md` s.15 | Done 2026-12-24 |
| 12 | Sa changes of a few cents change about 15 of 69 outcomes | Find the cause before comparing variants or tuning | `FRAGILITY_TEST.md`, L-060 | Cause found 2026-12-26: 10-cent pitch steps against 16.67-cent bins, plus thin margins. Fix tested (`BINS_TEST.md`): spreading frames over their step (S72) is steadier, confirmed on 62 unseen recordings (`UNSEEN_TEST.md`); not adopted. Margin rule written and committed 2026-12-28 before any S72 margin was seen (`MARGIN_RULE.md`); run once 2026-12-28: the cut-offs came out far lower, naming more clips and more of them wrongly (s.9). Researcher kept 0.001 / 0.003 after seeing that result; ADR-023; shared function `scripts/s72_features.py` built and checked (`scripts/sandbox_s72_verify.py`). Accepted as v1.5.0 on 2026-12-29 (ADR-023); models built 2027-01-01, in no app. Grid guard tightened 2026-12-29: slightly jittered pitch, which yields few or no steady notes, is now refused |
| 13 | The margin does not recognise ragas the system was never taught | Measure on real outside ragas; a distance-based UNKNOWN rule | `ROBUSTNESS_CHECKS.md`, `UNKNOWN_RAGA.md`, `BETTER_SCORES.md` | Measured 2027-01-01 by removing each clip's raga: 39 of 69 still named. Best candidate so far: TDMS with a ratio rule, 16 of 62 and 3 of 25 named with the raga removed (v1.5.0: 30 and 15). Not adopted. **2027-01-02, on 17 real outside ragas:** v1.5.0 names 36 to 45%, the ratio rule 7 to 20% by length of take; limits 5% and 10% set by the researcher, met by no rule (`OUTSIDE_RAGAS_DRAFT.md` s.6). **Final rule B on the 17 sealed ragas, once: failed,** 7.0 / 5.9 / 7.8% named (s.8). Then, same day: a second sealed set fixed (`SEALED_SET_2.md`, unopened); Sriranjani added to the "none of these" set: fewer false names, a fifth to a half fewer right ones (s.9), candidate only. Open |
| 14 | Up and down of note pairs read after octave folding | Logged | BUG-025 | Logged 2027-01-01. Measured 2027-01-02: no effect on right ragas. **Closed for v1.5.0, BC and TDMS** by the researcher the same day; v1.4 path unverified |

**Authorised 2026-12-26:** a home-only beta recogniser (`BETA.md`).

**Each needs its own go-ahead:** the app fix (one shared feature function, plus an Sa source for new
audio); using the v1.5.0 models (built 2027-01-01) in any app; (the 34 other ragas of Zenodo 7278506 were all opened on 2027-01-02, `OUTSIDE_RAGAS_DRAFT.md`); more Abhogi data; a narrower pitch
range or coarser steps (changes features, so only together with a new version). v1.3.2 stays canonical.

**Note for a future Sa source (2026-12-28, not a test authorisation).** If an automatic Sa estimator is built
for new audio, one cheap acceptance check is to pitch-shift the audio by a known amount and confirm that the
estimated Sa moves by the same amount (compared modulo an octave). It shows consistency only; whether Sa is
right still needs known values. No standalone run on the current estimator: BUG-020 already shows it is wrong
on many clips.
