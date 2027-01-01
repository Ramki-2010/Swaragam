# Next dataset version -- plan (DRAFT 2026-12-21, **NOT AUTHORISED, NOTHING RUNS**)

**Status.** A planning draft for the researcher. It decides nothing. The next dataset
version is a **new dataset definition**: it needs its own pre-registration and the
researcher's approval (CLAUDE.md 5, 17a). The frozen 70-clip v1.3.2 baseline
(25 correct / 14 wrong / 31 UNKNOWN) is **never overwritten**; any new figure is reported
beside it, not instead of it. Version name: to be assigned by the researcher.

## 1. Already decided (do not reopen here)
- `Brochevarevarura` stays flagged in the frozen baseline and is **excluded in this version**
  (researcher decision 2026-12-20; `.ai-memory/dataset-chronicle.md`).

## 2. Defects measured and ready to fix in this version
| Item | Evidence | Proposed fix (researcher to approve) |
|---|---|---|
| 5 external Thodi clips ungated (BUG-019) | `.ai-memory/bugs.md`; diagnostic gave 25/13/32 | re-extract through `extract_pitch_batch_v12.py` (production gate) |
| `Nannu Brova Neeku.vocal` feature came from a Saraga stem, not the seed file beside it | `LICENCE_PREP.md` s.12 | restore the seed file as the zip's `multitrack-vocal.mp3` (byte-identical copy); keep the stored feature |
| Same `v1.2` stamp for two pipelines (L-058) | `.ai-memory/lessons.md` | record the extractor and gating parameters per file; do not reuse the stamp for a different pipeline |

## 3. Arithmetic: what each option yields (read from `docs/benchmark/manifest.csv`)
Per-raga clip counts (`established` = byte-verified or source-present; `unestablished` = no
source or licence):
| Raga | Now | Drop Brochevarevarura | Established only |
|---|---|---|---|
| Abhogi | 7 | 7 | 7 |
| Bhairavi | 11 | 11 | 5 |
| Kalyani | 14 | 14 | 8 |
| Mohanam | 10 | 9 | 8 (9 minus Brochevarevarura) |
| Saveri | 8 | 8 | 8 |
| Shankarabharanam | 9 | 9 | **3 (below the 5-clip guardrail)** |
| Thodi | 11 | 11 | 5 |
| **Total** | 70 | **69** | 41 across 6 ragas |
("Established only" = 45 established clips, minus Shankarabharanam's 3, minus `Brochevarevarura`.)

## 4. Options (no recommendation made until the researcher answers section 6)
- **A. Same seven ragas, 69 clips, research-only.** Apply section 1 and 2 only. The 25
  unestablished clips stay for research and stay out of every public licence statement
  (ADR-022). Comparable to v1.3.2 apart from the stated changes. Not usable commercially.
- **B. Established-source subset, 6 ragas, 41 clips.** Every clip has a source record. Drops
  Shankarabharanam (3 clips) and thins Bhairavi to 5. A different experiment from v1.3.2, not a
  like-for-like baseline. Closer to a licence-clean research set, but still CC BY-NC(-SA/-ND).
- **C. A or B plus new clips** (for example independent Abhogi compositions for Q-001B-B).
  Each added clip needs a recorded licence, provenance and the CLAUDE.md section 7 duplicate checks
  first. Nothing is added until then; Track 2 (commercially cleared recordings) stays a
  separate partition.

**Researcher's choice for planning (2026-12-23): option A** -- seven ragas, 69 clips,
research-only. It authorises planning only; nothing runs. Contents of A: the frozen 70
minus `Brochevarevarura`; the five Thodi clips re-extracted through the production
extractor; the `Nannu Brova Neeku` seed file restored from the Saraga stem. Origin of the
25 unsourced clips (LICENCE_PREP s.14): 18 YouTube (researcher recollection, videos not
identified), 5 external Thodi as tagged, 2 `.mp4` not remembered. None is licensed.

## 5. Controls when it is eventually pre-registered
Pin the clip list by manifest SHA-256; verify the frozen v1.3.2 control (25/14/31) still
reproduces on the old population in the same run; report old and new baselines side by side;
no threshold, weight or scoring change in the same step (CLAUDE.md 19); per-raga outcomes with
correct, wrong and UNKNOWN as separate columns; wrong to UNKNOWN is not an improvement; L-056
count assertions; ADR-005 still blocks production change.

## 6. What the researcher must supply or decide
1. ~~Option A, B or C~~ -- A chosen for planning (2026-12-23).
2. ~~Origin of the unsourced clips~~ -- answered (section 4 note); no licence results.
3. Whether to approve the section 2 fixes as part of this version. The
   pre-registration is **drafted** (2026-12-23, `PRE_REGISTRATION.md`; not approved). Its
   section 9 proposes a different handling of the `Nannu Brova Neeku` seed file.

Nothing in this document modifies a dataset, a feature or a baseline.

**Update 2026-12-23:** option A was approved, built and run (`PRE_REGISTRATION.md` s.12-14).
This plan is kept as the design record.

**2027-01-02:** a clip list for a possible v1.7.0 is in `V170_STAGING_DRAFT.md` (draft, not adopted).
