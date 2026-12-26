# Is the spread histogram still steadier on recordings we have never used? Test rules

**Written 2026-12-26, before any raga score was computed on these recordings.** Download and test authorised by the researcher the same
day. Follows `BINS_TEST.md` section 6. Scripts: `scripts/sandbox_external_common.py` (loader and checks), `scripts/sandbox_external_test.py`.

## 1. Data
Indian Art Music Raga Recognition Dataset (features) v1.0, Gulati, Serra, Ganguli, Senturk and Serra (2016), Zenodo,
doi 10.5281/zenodo.7278506, CC BY 4.0. 3,612,501,746 bytes, MD5 `5dfc26dd1c2652ab75a62faec7f45f08`, equal to the Zenodo record. Pitch and
tonic only, no audio. Kept in `datasets/raga_recognition_features/` (gitignored); nothing from it enters the repository (ADR-022).
Six of our seven ragas are in it, 12 recordings each (Abhogi is not). The other 34 Carnatic ragas were not scored and stay unseen.

## 2. Checks already done (no raga score used)
Run `Tonic results/run_20261226_234835_external_overlap`.
- **Already ours: 10**, by MusicBrainz id. A melody match (best-aligned share of equal semitones, 60 s overlap or more) gives them 0.607 to
  0.724, all aligned at the start; the other 62 give 0.378 at most. So none of the 62 is a copy of any of our 69, including the clips of unknown
  origin. Limit: a copy changed in pitch or speed would be missed. **62 unseen recordings.**
- **Pitch grid:** all voiced pitches of all 72 lie within 0.035 cents of our tracker's 10-cent grid, so S72 applies unchanged.
- **Conversion**, on the 10 shared recordings: their tonic and our Sa differ by 0.4 to 14.6 cents; histograms correlate 0.61 to 0.98. Theirs is the
  melody of the full mix from a different tracker, ours is mostly from separated vocals, so equality is not expected.

## 3. Procedure
- **Models:** our 69 clips, v1.4.0, all 7 ragas (Abhogi can be a wrong answer). None of the 62 is ever in a model.
- **Input:** published pitch at our frame step, first 360 s as in our extractor, drum solos unvoiced, published fine tonic as Sa, repaired
  gate, at least 200 kept frames.
- **Arms:** B72 (current) and S72 (`BINS_TEST.md`). Same weights and margins as there.
- **Shifts:** Sa of every clip, ours and theirs, moved at random within +/-3 and +/-9 cents, 200 draws each, seed 0, same draws for both arms.

## 4. Reading, fixed now (the rule of `BINS_TEST.md` section 4)
- **S72 is confirmed** only if, at both shift sizes, its mean number of top-raga changes on the 62 is below B72's 5th percentile **and** its mean
  right raga first is not below B72's. Otherwise it is not confirmed.
- Reported, not deciding: recordings that change less or more often under S72; right raga first per raga, unshifted and shifted; correct /
  wrong / UNKNOWN; the subset whose song is not in our 69 (8 by title removed, one of them, `Sariyevaramma`, uncertain); the same with models from the
  old Sa, to see whether correct Sa helps on unseen recordings.
- **Expected:** lower accuracy than on our own clips, since these are full mixes and mix audio did badly before (`datasets.md`, March 2026 blind
  test). A low number is not evidence against S72, and it does not isolate a cause.
- Confirmation is not adoption: that needs the researcher, an ADR, and margins set for the new scale. After this run these 62 are no longer unseen.

## 5. Stops
Tracked files modified or these files uncommitted; B72 on our 69 is not 32/8/29; not 62 recordings; a frozen cache changes.

## 6. Results (2026-12-26)
Run `Tonic results/run_20261226_234929_external_test`, commit `29128b7`, run once; controls passed, no recording too short.

| Models | Arm | Unshifted c/w/U, right raga first of 62 | Top raga changes, +/-3 | +/-9 | Right raga first, +/-3 | +/-9 |
|---|---|---|---|---|---|---|
| Correct Sa | B72 | 25/2/35, **50** | 13.4 (8-19) | 16.0 (11-21) | 43.8 (38-50) | 41.9 (36-47) |
| Correct Sa | S72 | 22/3/37, **46** | **4.2 (2-7)** | **7.9 (5-12)** | 46.5 (43-50) | 43.8 (39-48) |
| Old Sa | B72 | 16/3/43, 39 | 12.3 (7-18) | 17.2 (12-24) | 35.2 (31-39) | 34.7 (30-39) |
| Old Sa | S72 | 20/3/39, 38 | 3.9 (1-6) | 9.7 (5-15) | 38.2 (36-40) | 37.1 (34-41) |

**Verdict by section 4: S72 is confirmed.** Changes 4.17 (needed below 8) and 7.89 (needed below 11); mean right raga first 46.48 against 43.78 and 43.76
against 41.88. At +/-3 cents 49 of 62 recordings change less often under S72 and 3 more often; at +/-9, 51 and 5.

**S72 is steadier, not more accurate (observed).** Unshifted, B72 has 4 more right raga first (7 recordings against 3, sign test p = 0.34). B72's unshifted 50 lies at
the top of its own shifted range (38-50), so 50 is a favourable draw for B72; about 44 is its typical figure.

**The method carries over to new recordings (observed).** Right raga first on 50 of 62 (B72; 95% interval 69-89%) and 46 of 62 (S72; 62-83%), with
chance at 1 in 7. When it named a raga it was right 25 of 27 times (S72 22 of 25), but it said UNKNOWN on more than half. Songs not in our 69 (54):
44 and 41 first.

| Right raga first, correct Sa | Bhairavi | Kalyani | Mohanam | Saveri | Shankarabharanam | Thodi |
|---|---|---|---|---|---|---|
| B72 | 3/10 | 9/9 | 10/10 | 11/11 | 8/11 | 9/11 |
| S72 | 4/10 | 9/9 | 8/10 | 10/11 | 6/11 | 9/11 |
| B72, old-Sa models | 3/10 | 9/9 | 0/10 | 7/11 | 10/11 | 10/11 |

**Correct Sa helps on new recordings, mainly in Mohanam (observed).** B72 50 against 39: 16 recordings gained, 5 lost (sign test p = 0.03; S72 46 against 38, 14 and 6,
p = 0.12). Mohanam goes from 0 to 10 of 10; over the other five ragas together it is 40 against 39 of 52. Saveri gains 4, Shankarabharanam loses 2, Thodi 1.

**Bhairavi stays weak** on new recordings too (3 of 10; 4 of the 7 misses go to Abhogi). Cause not established.

**Limits.** Published Sa was supplied; the app's own Sa finding was not tested. Pitch comes from another tracker on full mixes, not from our audio path. Several recordings
share a singer or concert, so the intervals and p values, which assume independence, are too narrow or too small. Six ragas only, no recordings outside our ragas, so
wrong names for other ragas were not measured. These 62 are now seen: later choices must not be tuned on them and then reported on them.
