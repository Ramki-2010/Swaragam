# Recognising a raga the system was not taught: a first rule

**Written 2027-01-01, before the rule was computed.** Cause: `ROBUSTNESS_CHECKS.md` C (39 of 69 clips named although their raga was removed). Run under the researcher's
general go-ahead; nothing is adopted. Script: `scripts/sandbox_v150_typicality.py`.

**Known beforehand (an exploratory look the same day, all 69 clips):** score, margin and relative margin do not separate present from absent ragas (AUC 0.43-0.45); the
Bhattacharyya distance between the clip's histogram and the winning model does, moderately (0.72). So arm B below was chosen partly on these clips.

## Rule (no number to tune)
After the normal decision, a **named** clip is withheld if it lies further from the winning raga's model than **every one of that raga's own clips** lies from the model of
the others. Two distances, both reported:
- **A:** distance in the score's own space, `k(x,x) - 2 score + k(m,m)`, with `k` the v1.5.0 score (weights from the models in use).
- **B:** Bhattacharyya distance, `-ln sum sqrt(p q)`, between the two 72-bin histograms.

## Test
1. **The 69, in sample:** held-out clip, raga present (33/4/32 before) and raga removed (39 named before). The held-out clip is never among the own clips.
2. **The 62 external recordings:** the same with models from the 69: raga present (22/3/37 before) and raga removed. They were used before for S72, not for this rule; their pitch
   comes from another tracker on full mixes, which alone may make them look distant.
Reported: correct names lost, wrong names removed, for present and removed. **Descriptive, no pass mark.** A rule is worth taking further only if it removes a clearly larger share of the
wrong names than of the correct ones; whether the price is acceptable is the researcher's choice. Real outside ragas (the 34 sealed ones) stay unopened.
