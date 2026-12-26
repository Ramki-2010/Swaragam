# Home-beta recogniser

Authorised by the researcher 2026-12-26: a recogniser that takes the singer's Sa, with separate beta
models, **for home testing only**. Production code, the frozen cache and the v1.3.2 baseline are
unchanged. Nothing is replaced, so no ADR.

## What it is
- `scripts/beta_build_models.py`: per-raga means of dataset v1.4.0 into `pcd_results/beta_models/v1.4/` (local).
- `scripts/beta_recognize.py`: Sa required (note name or Hz), extraction settings as for the models, repaired
  gate (BUG-021, BUG-022), production scoring, weights and margins. Answers: named, cant_tell, couldnt_process.
  The 72-bin histogram is unchanged (S72 of `BINS_TEST.md` is not used).

## Checks (2026-12-26, `scripts/sandbox_beta_checks.py`, output under `Tonic results/`)
1. Leave-one-out through the beta code gives 32/8/29 of 69, right raga first 48: equal to v1.4.0.
2. From audio, `f0` and gated cents equal the stored arrays on 3 clips (Mohanam, Kalyani, Saveri).
3. **Exploratory**, rule in the script before the run, nothing tuned: replacing only the held-out clip's Sa by
   the nearest equal-tempered semitone (a 12-note picker) gives 29/14/26, right raga first 42. Sa moved by a
   median 9 cents, at most 49. *Interpretation:* twelve buttons are too coarse on these clips; the app should
   measure the singer's Sa. These clips were not tuned to A4 = 440 by intention, and the outcomes are fragile
   (L-060), so the size of the loss on a home singer with a shruti box is not established.

## Not established
Accuracy on phone or home recordings. The check script was committed after its run, so check 3's rule has no
commit stamp from before the run.
