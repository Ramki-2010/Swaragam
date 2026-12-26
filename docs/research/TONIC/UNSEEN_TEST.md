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
