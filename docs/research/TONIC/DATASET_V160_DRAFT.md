# Candidate dataset v1.6.0: v1.4.0 plus the new concert recordings

**Written 2027-01-01, before the new recordings were scored.** The researcher asked that day for the recordings to be downloaded, added to the dataset and used. v1.4.0
and its files stay as they are; this is a new version beside it, **a candidate, not adopted**. v1.3.2 stays canonical. Built only after `UNSEEN_TEST_2.md` has been run.
Scripts: `scripts/build_dataset_v160.py`, `scripts/sandbox_v160_growth.py`. Complete recordings instead of their first 6 minutes: sections 6 and 7.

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

## 3. Result of section 2 (2027-01-01, run once)
Built: **93 clips, 24 of them new** (added: Abhogi 3, Bhairavi 1, Kalyani 4, Mohanam 2, Saveri 5, Shankarabharanam 4, Thodi 5). Run `Tonic results/run_20270101_185727_v160_growth`; control passed.

| v1.5.0 comparison | Models from the 69 | With the new recordings |
|---|---|---|
| 69 clips, leave-one-out: correct / wrong / UNKNOWN, right first | 33 / 4 / 32, 48 | 33 / 2 / 34, 49 (gained 3, lost 2) |
| Named with own raga removed, of 69 | 39 | 35 |
| 62 external, seen before | 22 / 3 / 37, 46 | 24 / 5 / 33, **39** |

Leave-one-out on all 93: 50 / 2 / 41, right first 69; the 24 new ones 17 / 0 / 7, 19.

## 5. Result of section 4 (2027-01-01, run once)
Run `Tonic results/run_20270101_185815_v160_better`; all six controls passed. Right raga first, 69 alone to with new (gained, lost, p):

| | v1.5.0 | BC | TDMS |
|---|---|---|---|
| 69 clips | 48 to 49 (3, 2) | 61 to 62 (1, 0) | 64 to 65 (1, 0) |
| 62 external | **46 to 39** (1, 8, p = 0.039) | 59 to 58 (2, 3) | 58 to 60 (3, 1) |

- **More clips did not help the v1.5.0 comparison and lowered it on the external recordings (observed)**, most for Bhairavi (4 to 1), Mohanam and Shankarabharanam (2 each). The p is one of six looked at. Why is not
  established; an average model moves when recordings of another kind are added, a nearest-clip library only gains entries (hypothesis).
- **BC and TDMS were not harmed.** No gain is shown either: every other change is within 2 clips.
- **Recommendation:** use the 93 clips together with TDMS, not with v1.5.0's models. Needs the researcher and an ADR.

## 6. Complete recordings in place of the first 6 minutes (rule written 2027-01-01, before any of it was extracted)
Sections 3 and 5 used the first 6 minutes of each new recording. The researcher asked for the whole recordings to be extracted, turned into histograms, added and the model run again, and whether
that raises its "probability". The system gives **no probability**, only a margin (v1.5.0) or a distance ratio (TDMS), so what is measured is stated here. Script: `scripts/sandbox_v160_full.py`.
- **Extraction:** the complete voice track in consecutive 360 s windows, each with the unchanged settings; window 1 must equal the cached first 6 minutes exactly, or stop. Windows are joined with a 13-frame
  silent gap (the TDMS lag; longer than a gate window). Sa is the settled value already held. Files are checked against the recorded SHA-256. The same 24 recordings go in, **one entry each**. Those
  shorter than 6 minutes cannot change. New feature folder `features_v16_full` and manifest `manifest_v160_full_candidate.csv`; nothing earlier is touched.
- **Does the added material help?** Three libraries: the 69; 69 + first 6 minutes; 69 + complete. Scored on the 69 (leave-one-out, new recordings of the same song left out) and the 62 external, with v1.5.0, BC,
  TDMS, and TDMS with the ratio rule (R = 0.7549, unchanged). Controls: the recorded counts of the first two libraries must come back, or stop.
- **Does listening longer help?** The 25 test recordings against the 69 only, first 6 minutes against complete. Controls: 16/0/9, right first 21 / 21 / 23, ratio rule 20/0/5 and 3.
- **Reported:** right raga first (**the main figure**) with gained, lost and sign test; correct / wrong / UNKNOWN; number named with the clip's own raga removed; and, as the nearest thing to
  "probability", the lead of the true raga over the best other one (v1.5.0, BC: score difference; TDMS: log of the distance ratio): median, and how many clips went up and down. Adding clips changes the
  scale of the v1.5.0 margin, so a larger lead without more right answers is not an improvement.
- **Limits:** every recording here has been seen before, so this describes, it does not test. Complete concert pieces may hold drum solos, other instruments' bleed and passages in other ragas, with no
  annotations to remove them; voiced and kept shares are reported per window and no window is dropped. No choice of dataset follows by itself. If it does not help, no variants are tried.

## 7. Result of section 6 (2027-01-01, scored once)
(2027-01-02: why complete recordings bring more false names on outside ragas: `LENGTH_DIAGNOSTIC.md`.)
Extracted: 105 windows from 25 complete files, all matching their SHA-256; window 1 equalled the cached first 6 minutes in all 25. 18 of the 24 added recordings gained material. Run
`Tonic results/run_20270101_225811_v160_full`; every recorded count of the two earlier libraries came back. Manifest `docs/benchmark/manifest_v160_full_candidate.csv`; histograms per raga `v160_histograms.png`.

| | 69 alone | 69 + first 6 min | 69 + complete |
|---|---|---|---|
| **69 clips**, right raga first: v1.5.0 / BC / TDMS | 48 / 61 / 64 | 49 / 62 / 65 | 49 / 63 / 64 |
| **62 external**, right raga first: v1.5.0 / BC / TDMS | 46 / 59 / 58 | 39 / 58 / 60 | **38** / 59 / 60 |
| 69 clips, v1.5.0 correct / wrong / UNKNOWN; named with raga removed | 33 / 4 / 32; 39 | 33 / 2 / 34; 35 | 33 / 2 / 34; 36 |
| 62 external, the same | 22 / 3 / 37; 30 | 24 / 5 / 33; 30 | 23 / 4 / 35; 31 |
| 69 clips, TDMS with the ratio rule, the same | 47 / 1 / 21; 21 | 49 / 1 / 19; 17 | **53 / 1 / 15**; 20 |
| 62 external, the same | 48 / 1 / 13; 16 | 48 / 0 / 14; 13 | **52 / 0 / 10**; 15 |

Lead of the true raga, 69 alone to 69 + complete (the nearest thing to "probability"): v1.5.0 up on 39 and down on 30 of the 69, up 26 and down 36 of the 62; TDMS up 34 and down 17, up 37 and down 14, the rest unchanged.

Listening to the complete recording instead of its first 6 minutes (25 recordings, the 69 as library): v1.5.0 15 / 0 / 10 against 16 / 0 / 9, right first 20 against 21; BC 22 against 21; TDMS 23 and 20 / 0 / 5 both times, but
6 named with the raga removed against 3.

- **v1.5.0 is not improved, and stays worse on the external recordings (observed):** 46 to 38, gained 1, lost 9, p = 0.021 (one of 15 comparisons looked at, not corrected).
- **TDMS ranks no better with the complete recordings, but is sure more often (observed):** right raga first is unchanged within 1 clip of the 6-minute library, while 4 more clips in each set are named correctly.
  Not established: clip by clip, correct names gained and lost are 9 and 3 (p = 0.15) and 6 and 2 (p = 0.29) against the 69 alone, 7 and 3 (p = 0.34) and 4 and 0 (p = 0.13) against the 6-minute library.
- **Part of that is naming more freely:** with the raga removed, 3 and 2 more are named than with the 6-minute library, though still no more than with the 69 alone.
- **Listening longer than 6 minutes does not help.** These pieces' later windows hold less voice (down to 9% of a window), as expected if they contain drum solos (not checked by ear).
- **Recommendation:** with TDMS, the complete recordings are the better candidate of the two; with v1.5.0, neither. Needs the researcher and an ADR. No further variants were tried.

**Added 2027-01-02, against section 7's preference for the complete version:** with the ratio rule at full length, the complete version names 54 of 204 recordings of ragas never taught, the first-6-minute version 33, the 69 clips alone 41
(`OUTSIDE_RAGAS_DRAFT.md` section 6). Which version is the better candidate is open again. The researcher decided that v1.6.0 is not adopted with v1.5.0.

**2027-01-02, decided by the researcher:** library clips are at most 6 minutes long (`LENGTH_DIAGNOSTIC.md` s.4). This overrides section 7's preference for the complete version.
