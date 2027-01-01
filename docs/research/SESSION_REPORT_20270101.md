# Session report, 2027-01-01 (about 18:00 to 19:00 IST)

**A record of one work session, not a source of current state** (that is `PROJECT_STATUS.md`). The researcher was away and gave a general go-ahead for the session. Everything is on the local branch
**`auto/2027-01-01-workplan`**, which is checked out in `D:\Swaragam`. **Nothing was pushed or merged, and no one was contacted.** v1.3.2 is still the canonical version.

## 1. The short version
1. **The app would often give a confident wrong name to a raga it does not know.** With a clip's own raga taken out, v1.5.0 still named a raga for 39 of 69 clips, always wrongly. This matters most before anyone uses it at home.
2. **On ragas it knows, v1.5.0 did well on new recordings:** 25 concert recordings never used before gave 16 correct, **0 wrong**, 9 "not sure".
3. **A better way to compare recordings was found: the melody surface (TDMS).** It records which pitch follows which, 0.3 seconds later. It put the right raga first on 58 of 62 recordings (v1.5.0: 46) and on 23 of the 25 new ones (v1.5.0: 21).
   The second result points the same way but is too small to confirm it.
4. **The new recordings were added as a candidate dataset, v1.6.0 (93 clips).** More data did not help the present method (46 down to 39 on the 62), and did not harm TDMS (58 to 60).
5. **The home beta is faster and safer:** about 8 seconds instead of 66 for a 5-minute take, and it refuses a single held note.

*Right raga first* means the right raga scored highest, whether or not the system was sure enough to name it.

## 2. Results

### 2.1 New recordings, tested once before being added (`TONIC/UNSEEN_TEST_2.md`)
| Method | Correct / wrong / not sure | Right raga first, of 25 | Reading, fixed beforehand |
|---|---|---|---|
| v1.5.0 | 16 / 0 / 9 | 21 | |
| v1.4 (in the home beta now) | 15 / 1 / 9 | 19 | |
| BC (a smaller change to the score) | no rule yet | 21 | not confirmed |
| TDMS, right raga first | no rule yet | 23 | consistent, not confirmed |
| TDMS with a first "not sure" rule | 22 / 1 / 2 | 23 | descriptive |

### 2.2 Earlier recordings (`TONIC/BETTER_SCORES.md`)
| Right raga first | v1.5.0 | BC | TDMS |
|---|---|---|---|
| Our 69 clips, each held out | 48 | 61 | 64 |
| 62 external recordings (seen before) | 46 | 59 | 58 |
| of which Bhairavi, 10 | 4 | 10 | 10 |
| 62, Sa wrong by up to 9 cents | 44 | 57 | 58 |
| 69, first 30 seconds only | 40 | 50 | 46 |
| 69, first 30 seconds and Sa 30 cents off | 30 | 41 | 42 |

These recordings were used to find the methods, so this table alone is not proof.

### 2.3 Ragas the system does not know: still names one, always wrong
| Own raga removed | v1.5.0 | TDMS with its first rule |
|---|---|---|
| 69 clips | 39 | 12 (rule set on these) |
| 62 external | 30 | 29 |
| 25 new | 15 | 9 |

**Not solved.** TDMS helps on two sets and not on the third. The same rule would answer "not sure" to every take of 30 or 60 seconds, so it cannot be used at home as it is. Measured by removing known ragas; real outside ragas are untested.

### 2.4 Larger dataset (`TONIC/DATASET_V160_DRAFT.md`)
| Right raga first, 69 clips alone to 93 clips | v1.5.0 | BC | TDMS |
|---|---|---|---|
| 69 clips | 48 to 49 | 61 to 62 | 64 to 65 |
| 62 external | **46 to 39** | 59 to 58 | 58 to 60 |

### 2.5 Other checks
- **Shared songs and singers** do not explain v1.5.0's results: removing them changed about one clip (`TONIC/ROBUSTNESS_CHECKS.md`).
- **Length:** right raga first on 33 of 61 clips at 30 s, 40 at 2 minutes, 43 in full.
- **A simple distance rule for unknown ragas failed:** it stopped 1 of 30 wrong names (`TONIC/UNKNOWN_RAGA.md`).
- **New fault, BUG-025:** 31% of note pairs are stored in the wrong direction (up for down), because direction is read after folding octaves. Not fixed; effect on accuracy not established.

## 3. Research
**63 agents were used, not 100:** 57 for research and review, 6 as the advisor board. I stopped starting new ones to keep enough of the usage limit to finish and record the work. What they reported was checked by me only where
it says so; the rest is agent-reported.

| Topic | Main finding | Checked |
|---|---|---|
| Comparison methods | TDMS, published in 2016: 86.7% on 40 ragas against 73.1% for pitch histograms. Led to 2.2 | result yes, paper figures no |
| Why Thodi and Saveri are confused | Their pitch histograms are almost the same (correlation 0.97) | yes |
| Why pairs add little | Most pair similarity comes from wobble around Sa | partly (led to BUG-025) |
| Finding Sa | Published methods are within 50 cents about 90% of the time; none tested on a solo phone take | no |
| More clips of the same ragas | Going from 5 to 6 clips per raga gained about one clip | no |
| Cleaning the voice track | No benefit found; few clips | no |
| Ragas to add | Purvikalyani, Kharaharapriya, Varali, Reetigowla, Khamas, Hindolam. Our seven cover about 12-15% of concert items | no |
| Labels of the new recordings | 23 of 24 titles agree with song catalogues; *Gati Neeye* does not. *Sri Vishwanatham Bhaje* is a garland of 14 ragas | sources linked in `UNSEEN_TEST_2.md` |
| Licences and law | 25 of our clips have no licence; whether models may be shared is unclear; Indian data law duties from about May 2027 | no; not legal advice |
| Publication | SMC 2027 deadline 26 March, according to its page | no |
| Repository | 17 old scripts could be archived, several are dangerous to run by accident; fixed `D:\` paths in production scripts | no change made |

**Advisor board.** Six reviewers with separate questions; all six reported. They found no leak in the code and could not break the main result, but called "clearly better" too strong. Their points led to: a stricter reading before the
new recordings were scored, three fixes to the test script, the short-take and wrong-Sa checks, and a new order in the plan. One disagreement stays open: whether TDMS is better than BC. Package, local only:
`review_board_archive/2027-01-01/better_scores_plan_1847` (6 of 6 reviewers; best-effort secret scan, 0 findings). Its ledger entry needs your approval, so no project document cites the board as evidence.

## 4. Decisions I made in your absence
| Decision | Why | To undo |
|---|---|---|
| Build the v1.5.0 models | You accepted v1.5.0 but had held back the build; I took the general go-ahead as covering it. **Please confirm** | Delete `pcd_results/beta_models/v1.5.0`; no app uses it |
| Test the new recordings first, add them second | They can be unseen only once | |
| Add them as a new candidate version, not into v1.4.0 | Earlier results stay reproducible | Ignore the candidate |
| Leave out *Sri Vishwanatham Bhaje* (14 ragas) from test and dataset, and *Gati Neeye* (label doubtful) from the dataset | Wrong labels would harm the models. Decided before scoring | Add it in a later version |
| Fetch the first 6 minutes first | The complete files take hours; only 6 minutes are used | Complete download started afterwards |
| Make the reading of the new test stricter | One extra recording should not count as proof. Done before scoring | |
| Recommend TDMS, not BC | Only TDMS gained on the new recordings, and it separates unknown ragas better | Your decision |
| Stop starting agents at 63 | Usage limit | |

**Left alone on purpose:** margins 0.001 and 0.003, v1.3.2, v1.4.0, the production scripts, `adr.md`, and the 34 sealed ragas, which were not opened.

## 5. Changes made
- **Home beta:** pitch tracking about 8 times faster with identical output on 68 of 68 clips; refuses a take with fewer than 3 different notes; names its seven ragas and says "closest of the seven"; server faults fixed
  (two copies on one port, slow uploads, file types checked by content). It still uses the v1.4 models.
- **v1.5.0:** builder and models. The first build stored data in the wrong shape; it was caught, kept as `v1.5.0.REJECTED_WRONG_SHAPE_20270101`, and rebuilt. Altered or mismatched models are refused.
- **Dataset:** candidate v1.6.0, 93 clips, `docs/benchmark/manifest_v160_candidate.csv`; song and singer labels for the 69, `docs/benchmark/groups_v140.csv`.
- **Tests:** 16 unit tests, all passing.
- **Documents:** project status, action board, dataset notes, architecture, README and report page corrected where out of date; new records linked above; work plan `WORKPLAN_20270101.md`.
- **Size:** 20 commits before this report, 38 files, about 2,500 lines added. The list: `git log e34e48e..auto/2027-01-01-workplan`.

## 6. Access used
- **Internet, reading only:** web searches and public pages by me and the agents. No project name or personal detail was meant to be sent; I did not audit every agent's search text.
- **Downloads:** Saraga Audiovisual from Zenodo (record 17405610, CC BY-NC 4.0 as stated there): its metadata, and 52 files (26 recordings, voice and mix, first 6 minutes) on
  `G:\Swaragam\Datasets\Audio\saraga_audiovisual\`. The complete files are downloading there in the background. The agents' page reader kept copies of a few papers in its cache.
- **This computer:** project folders on `D:` and `G:`; your saved home takes were analysed here and not sent out; one agent read the status of Tailscale without changing it.
- **Deleted:** only unfinished pieces of my own downloads.
- **Not used:** email, messages, accounts, payments, GitHub.

## 7. Not done, and limits
- No test with real home singers or with real ragas outside the seven. Both are needed before the app can be trusted.
- The beta page was not tried on a phone. 25 recordings are too few to settle TDMS against v1.5.0, and only one of them is Bhairavi.
- TDMS is in no app and has no "not sure" rule ready for use.

## 8. What needs you
1. Read this, then decide whether to **merge the branch** and confirm the v1.5.0 build.
2. Approve **TDMS as the direction**. I recommend it: steps in `WORKPLAN_20270101.md` 3.1.
3. Approve opening **half of the 34 sealed ragas** to measure and fix wrong names for unknown ragas. I recommend it as the next piece of work (2.1).
4. Find **3 people** to sing at home for a small pilot (4.1).
5. Approve the board's ledger entry, if its findings are to be cited.
