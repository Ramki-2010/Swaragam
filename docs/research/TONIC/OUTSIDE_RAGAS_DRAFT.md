# Test on ragas the system was never taught -- DRAFT, not approved, nothing opened

**Written 2027-01-01.** The 34 other Carnatic ragas of Zenodo 7278506 stay sealed: no pitch file read, no score, until the researcher approves this text and the open points in section 5 are filled in.
Why: `BETTER_SCORES.md` sections 9 to 11. Removing one of our seven ragas only imitates an unknown raga.

## 1. Question
How often does each method give a name to a recording whose raga is none of the seven? Every such name is wrong.

## 2. Methods, all frozen before opening
1. TDMS with the ratio rule, R = 0.7549 (`BETTER_SCORES.md` section 9), library of the 69 clips of v1.4.0. **Primary.**
2. The same with the 93 clips of candidate v1.6.0.
3. v1.5.0 with margins 0.001 / 0.003, for comparison.

## 3. Data
- Prepared exactly as the 62 external recordings (`scripts/sandbox_external_common.py`): published pitch and Sa, first 360 s, percussion solos removed.
- **Split by raga, not by recording:** 17 development ragas and 17 sealed ragas. Close relatives of our seven are listed first, from raga names and a printed source or teacher only, and divided evenly; the rest are drawn with seed 0.
  The list and the draw are committed before any pitch file is read.
- A recording whose raga turns out to be one of ours under another spelling is removed, by name, before scoring.

## 4. Steps and reading
1. **Development half, once:** the share named by each method; per raga; which of the seven is named; relatives and others apart. Interval: bootstrap over ragas (recordings of one raga are not independent). About 15 points either way is
   expected near 50%.
2. **If the primary method names no more than the limit in section 5,** nothing is changed and it goes to step 4.
3. **If it names more,** a new cut-off, or a "none of these" set, may be developed on this half only. What it costs in right names is measured on the 69, the 62 and the 25, all of them already seen.
4. **Sealed half, once,** with everything frozen: same figures. **Passed** if the share named is at or below the limit and the right names lost are within the price, both from section 5.
5. Reported whatever comes out. Afterwards both halves are seen.

It says nothing about home singing: these are concert recordings with a known Sa.

## 5. For the researcher to decide before opening
| Open point | Why it cannot be filled in here |
|---|---|
| The highest acceptable share of outside ragas that get a name | A judgement about what a singer can accept; no project document sets one |
| How many right names may be lost for it | The same. Today: 48 of 62 and 20 of 25 named rightly |
| The list of close relatives | Needs a teacher or a printed source |
| Approval to open the development half | They can be unseen only once |
