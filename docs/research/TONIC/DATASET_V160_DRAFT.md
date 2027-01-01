# Candidate dataset v1.6.0: v1.4.0 plus the new concert recordings

**Written 2027-01-01, before the new recordings were scored.** The researcher asked that day for the recordings to be downloaded, added to the dataset and used. v1.4.0
and its files stay as they are; this is a new version beside it, **a candidate, not adopted**. v1.3.2 stays canonical. Built only after `UNSEEN_TEST_2.md` has been run.
Scripts: `scripts/build_dataset_v160.py`, `scripts/sandbox_v160_growth.py`.

## 1. What goes in
The 69 clips of v1.4.0, unchanged, and every recording of `UNSEEN_TEST_2.md` that has a settled Sa, passes the gate limits, is not a copy of one of ours, and whose label no
independent source contradicts (contradicted: *Gati Neeye*, labelled Thodi, listed in Sahana). **The test result plays no part**: a recording that was named wrongly goes in all the same.
Features as in v1.4.0 (same extraction, repaired gate), so the feature version stays `v1.4`. Manifest `docs/benchmark/manifest_v160_candidate.csv`; Sa values stay in the
local files. Audio stays on `G:` (ADR-022). Kind of audio: raw stage microphone track, not cleaned.

## 2. Does it help? (fixed now; v1.5.0 features, weights and margins)
- **Main comparison, same 69 held-out clips:** models from the other 68, against models from the other 68 plus the new recordings, leaving out new recordings of the held-out clip's
  song (the 5 titles in `UNSEEN_TEST_2.md`). Control: the first must give 33/4/32, 48 first.
- Reported: correct / wrong / UNKNOWN, right raga first, clips gained and lost with a sign test, per raga. Also leave-one-out over the whole candidate, and the naming rate with the clip's own raga
  removed (`ROBUSTNESS_CHECKS.md` C; 39 of 69 before).
- The 62 external recordings (seen before) are scored with both sets of models, as a reproduction and a second look, not a test.
- **Reading:** more clips also change the margins' scale, so correct / wrong / UNKNOWN can move without better ranking; right raga first is the fairer figure. 69 inspected clips cannot
  show a small gain. No pass mark; adoption needs the researcher and an ADR.

## 4. The enlarged dataset with BC and TDMS (rule written after section 2 was run, before this was)
Section 2 uses the v1.5.0 comparison. The same question for BC and TDMS, since an average model and a nearest-clip library can react differently to added clips: right raga first on the 69 (leave-one-out, new
recordings of the held-out clip's song left out) and on the 62 external recordings, with the 69 alone and with all 93. Controls: 48, 61, 64 and 46, 59, 58. Sign test of gained against lost. Descriptive; no choice of
dataset follows from it alone. Script: `scripts/sandbox_v160_better.py`.
