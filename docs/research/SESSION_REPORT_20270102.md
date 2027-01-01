# Session report, 2027-01-02

Work on the researcher's written plan of 2027-01-02. Figures are in the linked records; only those needed to decide are repeated here.

## 1. Result that matters most
**The system was tested for the first time on real ragas it was never taught** (17 ragas, 204 concert recordings; `TONIC/OUTSIDE_RAGAS_DRAFT.md` section 6). Share that got a name, always a wrong one:

| | First 30 s | First 60 s | Up to 6 minutes | Right names on our ragas, up to 6 minutes (of 156) |
|---|---|---|---|---|
| v1.4, the home beta | 45% | 49% | 38% | 72 |
| v1.5.0 | 44% | 45% | 36% | 71 |
| TDMS, R = 0.7549 | 7% | 12% | 20% | 115 |
| TDMS, cut-offs fitted here (A) | 5% | 5% | 5% | 83 |
| TDMS with a "none of these" set (B) | 5% | 5% | 5% | 88 |

- R fails the 5% limit at every length. A and B reach 5% on the ragas they were fitted on but lose more than 10% of R's right names (18 to 28% and 11 to 23%), and reach 4.9 to 5.9% when a raga is judged with the cut-off of the others.
- So **no rule is final and the 17 sealed ragas were not opened**, as the plan required.
- TDMS is clearly better than v1.5.0 on this question; that no longer rests on imitated unknown ragas.

## 2. Done
| Plan | What | Record |
|---|---|---|
| 1.1 | `auto/2027-01-01-workplan` merged into local `main` (fast-forward); v1.5.0 build confirmed | `PROJECT_STATUS.md` |
| 1.4 | The beta asks "Is your raga one of these seven?"; "I don't know" gives a stronger warning with the measured figure; "No" stops the analysis | `TONIC/BETA.md` |
| 2.1, 2.2 | Limits entered, split drawn with seed 0, rules committed before opening, development half scored once, recounted with separate code (R, A and B) | `TONIC/OUTSIDE_RAGAS_DRAFT.md` |
| 5.2 | Paths and import-time folders fixed in five production scripts. Identical before and after: path constants, 14 aggregated model files, one sample extraction, leave-one-out output of v1.3.2 and v1.4.0 | commit history |
| 5.3 | 16 one-time scripts archived behind a guard, one guarded in place; all 17 stop at once | `scripts/archive/one_time_edits/README.md` |
| 5.1 | Test workflow for GitHub; 26 unit tests (5 new) pass here and in a clean export | `.github/workflows/tests.yml` |
| 3.3 | Swara table checked against a printed book: Bhairavi, Saveri and Abhogi rows wrong or incomplete | `Q-003/PHASE_LOG.md`, last entry |
| 4.1, 4.2, 5.5 | Pilot protocol, consent text, Sa check with a small script | `TONIC/HOME_PILOT.md` |
| 4.3 | Page audit; three faults fixed | `TONIC/BETA.md`, last section |
| 5.4 | Licence checklist with a draft letter; nothing sent | `Q-004/LICENCE_PREP.md` section 16 |

## 3. Decisions made without asking
- **v1.4 was scored too,** because the beta uses it.
- "Full-length" means the first 6 minutes, the most the system listens to.
- "Lost right names" are counted against those R gives at the same length.
- **A condition was added before opening:** a cut-off must also hold on ragas it was not set on (carry-over check). It did not decide the outcome: both rules also fail the 10% limit.
- The beta's check for 3 different notes was left out of the test: it refused most short takes of published pitch. Decided on recordings already seen.
- The list of close relatives comes from Wikipedia and ragasurabhi.com, not from a teacher. It only balances the two halves.
- "No, it is another raga" stops the analysis on the page; the plan did not say what it should do.
- New work is on its own branch, because only the 2027-01-01 branch was named for merging.

## 4. Not done or not verified
- The GitHub workflow has never run; it starts with the first push.
- On the page, the way from an uploaded song to its result was tried with a stand-in answer only: uploading through the test browser needed an approval at the computer. The server itself passes all its checks.
- No real phone, no screen reader, no singer.
- No teacher was asked about the swara table; the book is one tradition.
- `scripts/apply_fixes.py`, a local file Git ignores, also rewrites code. It was left alone.

## 5. Access and use
Four subagents, all for reading web pages. Web: Wikipedia, ragasurabhi.com, ibiblio.org (one PDF of the printed book), Zenodo, GitHub, and search results on Indian data law. No project or personal detail was sent. No push, no message, no deletion of project files.
Not touched: v1.3.2, v1.4.0, `adr.md`, the margins, `.ai-memory/evaluation-protocol.md`, datasets.

## 6. Decisions for the researcher
1. **Unknown ragas.** (a) Accept 20 to 25% fewer right names for about 5% false ones: rule A or B. At full length both beat v1.5.0 on both counts; at 60 s they give fewer right names than v1.5.0 (50 against 61) but a ninth of its false ones. (b) Allow 10 to 15% false names and lose only 10% of right ones. (c) Keep both limits and look for a better rule on the 17 opened ragas.
   The sealed half needs a final rule first. My recommendation is (a) with rule B, asking singers for takes longer than a minute. Two things come with it: the carry-over check needs a decision too (B reaches 5.1% at 30 s and 5.4% at full length), and cut-offs exist only for 30 s, 60 s and 6 minutes, so lengths between need one.
2. Merge `auto/2027-01-02-outside-ragas`, and whether to push.
3. The pilot: fill section 6 of `TONIC/HOME_PILOT.md`.
4. Whether to send the licence question to MTG.
5. Whether to test the Saveri hypothesis of the Q-003 log (ga and ni sung low, as in Thodi).
