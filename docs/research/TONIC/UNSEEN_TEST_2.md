# v1.5.0 on new concert recordings (Saraga Audiovisual): test rules

**Written 2027-01-01, before any of these recordings was measured or scored.** The researcher authorised the download and adding the recordings to the
dataset. They are unseen only once, so they are **tested first and added afterwards**. Scripts: `scripts/fetch_saraga_audiovisual.py`,
`scripts/sandbox_saraga_av_test.py`.

## 1. Data
Saraga Audiovisual, Zenodo record 17405610, CC BY-NC 4.0 as stated there. Audio on `G:\Swaragam\Datasets\Audio\saraga_audiovisual\` with source, size, CRC and SHA-256 per
file; never in the repository (ADR-022). The test reads the first 365 s of each file (`first_6_min/`, fetched first because the complete files take hours); the
extractor and the drone method use 360 s. The complete files, when there, must start with the same samples. All recordings whose published metadata names exactly one of our seven ragas under the spelling we use: 26.
- **Left out now, 1:** *Sri Vishwanatham Bhaje* (S Pavani), labelled Bhairavi. It is a garland of fourteen ragas
  ([discussion and text](https://gayathrigirish.blogspot.com/2009/07/shri-vishvanatham-bhajeham-part-1.html)), so one label cannot be right. **25 remain.**
- The other raga labels are Saraga's. Checked by title against song catalogues, mainly karnatik.com, before scoring: 23 of 24 titles are listed in the labelled raga. **One conflicts:** *Gati
  Neeye* (labelled Thodi) is listed in [Sahana](https://karnatik.com/c6267.shtml); a similar title, *Gati neevani*, is in Thodi. It stays in the main count, a second count leaves it out, and it does not enter
  the dataset. *Seethapati* and *Vanajaksha Ninne* fit songs in more than one raga. A catalogue shows the song's usual raga, not what was sung. None is dropped after scoring.
- No lead singer matches a Saraga 1.5 concert (names compared). The JSON `mbid` is the singer's, so it cannot show duplicates; melody overlap is used (section 2).
- **Song also in our 69, by title (5):** Nannu Brova (Abhogi), Vanajaksha Ninne, Sarasuda, Koluvamaragada, Pullum Silambine. Other performances, so kept, and reported apart. The songs of
  20 of our 69 are unknown, so more may repeat. *Devi Pavane* occurs twice within the 25.

## 2. Preparation (no raga score; its output is read before scoring)
- **Sa:** the frozen drone method (`DRONE_METHOD.md` section 1, all its development recordings) on the first 360 s of the **full mix**. Settled at margin 0.20 or more. **Unsettled recordings
  are left out and listed**, not guessed. Two recordings of one singer should have the same Sa; a difference over 50 cents is
  reported and changes nothing, since either value may be the wrong one.
- **Pitch:** the separate voice track, first 360 s, as `beta_recognize.extract`. It is a stage microphone track, so other instruments may be audible; it is not cleaned.
- **Gate:** repaired gate; under 200 steady frames or under 5% kept counts as *refused*, as in the dataset build.
- **Same recording as one of ours:** best-aligned melody share of 0.5 or more stops the test for that recording. Known copies gave 0.607 or more and others 0.378 or less;
  different clips within our 69 reach 0.476, a hit is left out and named in the output, so that it can be looked at.

## 3. Scoring, once, on all prepared recordings
- **Arm 1:** the saved v1.5.0 models (`v150_models.load()`). **Arm 2:** the v1.4 models the home beta uses, its own path. Margins 0.001 / 0.003. None of the 25 is in a model. The beta's path
  also refuses takes with fewer than 3 different steady notes; arm 1 does not.
- **Arms 3 and 4, added later the same day, still before any score:** BC and TDMS of `BETTER_SCORES.md`, with its reading (section 2, item 2: *confirmed*, *consistent* or *not confirmed*; not an adoption decision). Right raga first only; they have no UNKNOWN rule.
- Reported: correct / wrong / UNKNOWN / refused, right raga first with a 95% Wilson interval, per raga, and the same without the 5 repeated songs, and without *Gati Neeye*.
- A refused recording counts as not first in every arm and stays in the total.
- **No pass mark for v1.5.0 or v1.4, and no adoption decision follows.** With 25 or fewer, two or three from a raga, it can show a large failure, not a small difference. Per-raga figures are anecdotes.
- Afterwards these recordings are seen: later choices must not be tuned on them and then reported on them.

## 4. Stops
Files incomplete or hash different; rules or script uncommitted, or tracked files modified; scoring already run.

## 5. Result (2027-01-01, scored once)
Preparation: Sa settled for 25 of 25, identical for both recordings of each of the 6 singers who have two, none refused, none a copy of ours. Run `Tonic results/run_20270101_185700_saraga_av_test`.

| Arm | Correct / wrong / UNKNOWN | Right raga first, 25 (95%) | Song not in our 69, 20 | Against v1.5.0: gained, lost, p over singers | Reading |
|---|---|---|---|---|---|
| v1.5.0 | **16 / 0 / 9** | 21 (65-94%) | 17 | | |
| v1.4 (home beta) | 15 / 1 / 9 | 19 (57-89%) | 15 | 0, 2, 0.50 | |
| BC | no rule yet | 21 (65-94%) | 16 | 1, 1, 1.00 | **not confirmed** |
| TDMS | no rule yet | **23** (75-98%) | 18 | 2, 0, 0.50 | **consistent**, not confirmed |

- Without *Gati Neeye*: 20, 18, 20 and 22 of 24.
- Right raga first per raga, v1.5.0 / TDMS: Abhogi 3/3 of 3, Bhairavi 1/1 of 1, Kalyani 4/4 of 4, Mohanam 1/2 of 2, Saveri 5/5 of 5, Shankarabharanam 1/2 of 4, Thodi 6/6 of 6.
- TDMS misses two Shankarabharanam recordings: *Venkata Ramanane* (Thodi first) and *Seethapati* (Kalyani first).
- **Interpretation.** v1.5.0 works on new concert recordings of these ragas with a voice microphone: no wrong name in 25. v1.5.0 left little room to improve (4 misses), and the one Bhairavi recording was right in every
  arm but v1.4, so this set could not show the gain seen for Bhairavi on the 62. It neither confirms nor refutes it.
- These are ragas the system knows. It says nothing about other ragas or home singing. These 25 are now seen.
