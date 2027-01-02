# v1.7.0 staging draft (2027-01-02) - **not adopted, nothing built**

Asked for by the researcher on 2027-01-02, after the sealed test was finished. v1.3.2 and v1.4.0 are untouched; no audio was downloaded and no feature made.
List: `docs/benchmark/staging_v170_draft.csv` (one row per clip, with source, licence and what is still missing). Script: `scripts/plan_dataset_v170.py`.
Source of the new rows: metadata and file index of Zenodo 17405610, Saraga Audiovisual, CC BY-NC 4.0 by its record. Raga labels and titles are the collection's own.

## 1. The three corrections are already in v1.4.0
`Brochevarevarura` left out; the 5 Thodi clips gated like all others (BUG-019); `Nannu Brova Neeku` points to the archive file it was really made from. v1.7.0 inherits them. The 5 Thodi clips are also among the 25 without a licence and would leave.

## 2. Replacing the 25 clips without a licence: 16 can be, 9 cannot
| Raga | Stays (v1.4.0) | Leaves | Replaced | Not replaced | Additions | Clips after |
|---|---|---|---|---|---|---|
| Abhogi | 7 | 0 | 0 | 0 | 3 | 10 |
| Bhairavi | 5 | 6 | 1 | **5** | 0 | 6 |
| Kalyani | 8 | 6 | 4 | **2** | 0 | 12 |
| Mohanam | 8 | 1 | 1 | 0 | 1 | 10 |
| Saveri | 8 | 0 | 0 | 0 | 5 | 13 |
| Shankarabharanam | 3 | 6 | 5 | **1** | 0 | 8 |
| Thodi | 5 | 6 | 5 | **1** | 0 | 10 |
| **Total** | 44 | 25 | 16 | **9** | 9 | **69** |

- "Replaced" means same raga, one for one. Only `05-Koluvamaregada-MalladiBros` is replaced by the same song; the other pairs are in list order and mean nothing more.
- **Bhairavi is the gap:** the collection has one usable Bhairavi recording. The other is a garland of fourteen ragas.
- **One recording is new to us:** *Swara Raga Sudha* (Chandana Bala), which the collection spells "Shankarabharnam", so the download by exact name missed it. Not downloaded. The other 24 are on `G:` with settled Sa.
- Of the 44 that stay, 26 wait for MTG's licence answer (`Q-004/LICENCE_PREP.md` s.16) and 18 rest on a second-hand licence note.

## 3. New ragas: at least 5 singers and 5 songs (limit set by the researcher)
Counted only where a separate voice track exists; near-identical titles count as one song.
| Raga | Voice tracks | Singers | Songs | |
|---|---|---|---|---|
| Behag (not on the list, found on the way) | 9 | 9 | 8 | enough |
| Hindolam | 8 | 8 | 8 | **enough** |
| Purvikalyani (two spellings) | 7 | 7 | 7 | **enough** |
| Varali | 7 | 7 | 5 | **enough, just** |
| Kharaharapriya | 6 | 6 | 5 | **enough, just** |
| Hamsadhwani | 4 | 4 | 4 | too few |
| Reetigowla | 3 | 3 | 3 | too few; Saraga 1.5 has 3 more, licence open |
| Khamas | 2 (of 3) | 2 | 2 | too few |
| Mayamalavagowla | 1 | 1 | 1 | too few |

**For beginners at home this source does not help:** neither Mayamalavagowla nor Hamsadhwani reaches 5. The home pilot is the likelier source for them.

## 4. What leaving out the 25 clips costs (observed, on recordings seen before)
62 outside recordings of our seven ragas; the 24 recordings by their first 6 minutes.
| Library | v1.5.0: right raga first; correct / wrong / no name | TDMS: right first; with R |
|---|---|---|
| 69 clips of v1.4.0 | 46; 22 / 3 / 37 | 58; 48 / 1 / 13 |
| 44 that stay | 41; 20 / 4 / 38 | 56; 41 / 1 / 20 |
| 44 + the 24 recordings | 41; 24 / 4 / 34 | 58; 46 / 0 / 16 |

*Interpretation:* the melody method loses almost nothing without the 25 clips; the averaged v1.5.0 models lose 5 of 46. Exploratory, no decision follows by itself.

## 5. Before anything is built
1. The researcher approves the clip list, the ragas and the version name. A new dataset needs its own pre-registration (`PLAN_DRAFT.md`).
2. New recordings: download, Sa from the drone, copy check against our clips, and a second source for each raga label (one label in this collection was already contradicted).
3. A test set must be set aside first. The 34 outside ragas of Zenodo 7278506 are all seen, and Behag, Khamas, Varali, Purvikalyani, Kharaharapriya and Reetigowla are among them: a raga that joins the library can no longer count as an outside raga.
4. Length of library clips: see `TONIC/LENGTH_DIAGNOSTIC.md`.

## 6. Decisions of the researcher, 2027-01-02 (later the same day)
- **This stays a staging draft.** v1.4.0 stays intact for internal research while the licence answer is awaited. **Bhairavi is not reduced:** it keeps its 11 clips for now, so the table of section 2 ("6 clips after") is not carried out.
- **No new raga joins until a second sealed set is fixed.** It is fixed since (`TONIC/SEALED_SET_2.md`), and it holds **Hindolam and Hamsadhwani: neither can join v1.7.0.** The 8 Hindolam rows of the list now read "held back: sealed set 2"; `plan_dataset_v170.py` does the same by itself.
- Still free by section 3, because they were opened earlier: Behag, Purvikalyani, Varali, Kharaharapriya. Adding them is not decided.
- **Library clips: at most 6 minutes each** (`TONIC/LENGTH_DIAGNOSTIC.md` s.4).
