# v1.5.0: same-singer and same-song clips, take length, and ragas it does not know

**Written 2027-01-01, before any of these figures was computed.** Run under the researcher's general go-ahead of that day; no
specific approval was given. Script: `scripts/sandbox_v150_robustness.py`. In memory, on the 69 v1.4.0 clips only; the 62 external recordings and
the 34 unseen ragas are not used. **Descriptive: no pass mark, nothing is tuned, adopted or replaced on the result.**

Everywhere: v1.5.0 features and scoring (`scripts/v150_models.py`), leave-one-out, margins 0.001 / 0.003. Reported: correct / wrong / UNKNOWN and
right raga first. Control for the whole script: plain leave-one-out is 33/4/32 with 48 first, or it stops.

## A. Clips that share a song or a singer
Groups: `docs/benchmark/groups_v140.csv`, compiled by a research agent from file records, file names and `LICENCE_PREP.md` s.14-15; each label
carries its evidence. The singer labels marked *inferred* rest on matches of raga and video length, not on listening.
- For each held-out clip, also remove from **its own raga's** model every clip with the same song, the same singer, or either.
- Each is run with established labels only (record, filename), then with inferred ones added.
- **Control for having fewer clips:** remove equally many clips of that raga that share neither label, drawn at random, 200 draws, seed 0. Where a
  raga has too few such clips, the control removes as many as there are, and the number of such held-out clips is reported.
- Known already: same song removed on v1.4.0 gave 29/8/32 (`CORRECTED_VERSION_DRAFT.md`).
- **Reading:** a fall clearly below the control's range means shared songs or singers helped the score. A fall inside it is explained by fewer clips. No fall
  means none was detected among labelled clips; 20 songs and 4 singers are unknown, so "leak-free" cannot be concluded.

## B. Length of the take
For each held-out clip use the first 30, 60, 120 and 240 s of its stored pitch, gated again, against full-length models. Under 200 steady
frames counts as refused. Reported on all 69 and on the clips of at least 240 s, so that the same clips are compared. Limits: Sa is the full
recording's, pitch was decoded on the full recording, and openings are not typical passages; all three flatter or distort short takes.

## C. Ragas the system does not know
Remove a whole raga from the models (weights recomputed on the other six) and score its clips. Every name is then wrong. Reported: share named, by
raga, and which raga is named. With 7 ragas this stands in for unknown ragas only roughly: these seven were chosen, and some are close neighbours.

## Stops
Tracked files modified, or rules, script or labels not committed; control not 33/4/32/48; a clip name without a label row.

## Results (2027-01-01, run once)
Run `Tonic results/run_20270101_182131_v150_robustness`, rules and script committed first in `15bed55`, run on `74c4cd9`. Control passed (33/4/32, 48 first).

**A. No effect of shared songs or singers was detected among labelled clips (observed).** Same song removed 32/4/33, 48 first; same singer 33/4/32, 48;
either 32/4/33, 48, all inside the random-removal range (either: 32-34 / 3-4 / 31-34, first 46-49). Limits: for 12 clips too few other clips were left
for an equal control, 20 songs are unknown, and the singer part rests on 6 to 10 clips. It does not show the score is free of leakage.

**B. Every shortened take names fewer clips than the full one, without a steady trend, and the shortest put the right raga first less often (observed).** On the same 61 clips of 240 s or more:

| First seconds | correct / wrong / UNKNOWN | right raga first |
|---|---|---|
| 30 | 21 / 6 / 34 | 33 |
| 60 | 25 / 4 / 32 | 32 |
| 120 | 26 / 4 / 31 | 40 |
| 240 | 24 / 2 / 35 | 43 |
| full (to 360) | 29 / 4 / 28 | 43 |

From about 2 minutes the right raga is first nearly as often as with the full clip. One run on openings only; no minimum length is set from it.

**C. The margin does not recognise an unfamiliar raga (observed). This is the most important result here.** With its own raga removed, v1.5.0 still named a raga for
**39 of 69** clips, always wrongly; with it present it names 37 of 69. Saveri 8 of 8 (all as Thodi), Thodi 10 of 11 (all as Saveri), Shankarabharanam 7 of 9 (6 as
Mohanam), Kalyani 5 of 14, Bhairavi 4 of 11, Mohanam 3 of 9, Abhogi 2 of 7. So a raga outside the seven can be expected to get a wrong name often. How often, for real
outside ragas, is not established.
