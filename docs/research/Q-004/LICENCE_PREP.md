# Q-004 — licence preparation and ADR skeleton (DRAFT, NO DECISION)

**Status.** Preparation only, written 2026-12-13. It records facts and open
questions so the researcher can decide. **No decision is made here, no ADR is
recorded, and `adr.md` is not modified** (CLAUDE.md §13: an ADR needs an actual
decision). This is not legal advice; interpreting a licence is the researcher's
call, ideally with qualified advice.

**Question (PROJECT_STATUS Q-004).** What is the legally permissible
reproducibility artifact for Saraga-derived data: audio, or derived features
only? It gates the *form* of ADR-016's one-command benchmark, whose data
requirement is recorded there as currently unmet.

---

## 1. Facts found, with source and evidence label

| # | Fact | Source | Label |
|---|---|---|---|
| 1 | Saraga repo `LICENSE.md` says its audio, manual annotations and automatic annotations are CC BY-NC 4.0; code is AGPL-3.0 | `datasets/saraga-master/saraga-master/LICENSE.md` (read directly) | Observed |
| 2 | The Zenodo record for Saraga v1.5 (recid 4301737) has `license.id = cc-by-nc-sa-4.0` (**ShareAlike**), `access_right = open`, no restrictions field | Zenodo API JSON, read by a fetch subagent, not by me directly | Observed (second-hand) |
| 3 | The Zenodo record's description does not say whether the licence covers audio specifically, and says nothing on redistribution | same | Observed (second-hand) |
| 4 | Saraga repo `docs/access.md`: audio and pitch files are not in the repo; access is via the PyCompMusic API with a Dunya account and token, or a zip archive on request via a form | `docs/access.md` (read directly) | Observed |
| 5 | Carnatic Varnam Dataset (Zenodo recid 1257118) has `license.id = cc-by-nc-nd-4.0` (**NoDerivatives**), `access_right = open`; 28 solo vocal recordings, 1 zip of ~247.6 MB | Zenodo API JSON via fetch subagent | Observed (second-hand) |
| 6 | The local varnam folder has no LICENSE file | `datasets/carnatic_varnam_1.0/` listing | Observed |
| 7 | No audio and no feature `.npz` is tracked in git (0 tracked files of those types); `pcd_results/` is gitignored | `git ls-files`, `.gitignore` | Observed |
| 8 | Feature `.npz` files contain frame-level `f0` (e.g. 15,504 frames in one file) and `cents_gated`, plus `sa_hz` and scalars; no waveform | one file inspected | Observed (one file) |
| 9 | The 70 evaluation clips come from Saraga stems / Demucs-separated Saraga audio, varnam files, and "clean wav" files; the provenance of the "clean wav" and "additional (Zenodo)" clips is **not established here** | `.ai-memory/datasets.md` counts only | Not established |

## 2. Conflicts and gaps (stated, not resolved)

- **Saraga licence disagrees between two sources:** repo `LICENSE.md` says
  CC BY-NC 4.0; the Zenodo v1.5 record says CC BY-NC-**SA** 4.0. Which governs
  the audio, and whether versions differ, is not established. The Zenodo
  concept record (1256126), the Saraga site and the Dunya terms of use were
  **not** read.
- **The varnam licence (NoDerivatives) is stricter than Saraga's in one respect
  that matters here:** whether pitch-contour features, or Demucs-separated
  stems, count as "adapted material" under CC is a legal-interpretation question
  that this repository cannot answer. Nothing here establishes that features are
  or are not derivatives.
- **Dunya access terms** (a registered account and token) may add conditions
  beyond the CC licence. Not read.
- **Provenance of non-Saraga, non-varnam clips** (item 9) must be traced
  from committed manifests before any licence statement covers all 70 clips
  (CLAUDE.md §6: never from filenames alone).
- **Zenodo descriptions of both records ask users to email mtg-info@upf.edu and
  report research use.** That is a request in the record, not a licence term.

## 3. Options for the decision (no recommendation made here)

| Option | What ships / is fetched | Depends on |
|---|---|---|
| A. Features only | the derived `.npz` (f0, cents) or PCD vectors, with hashes | facts 2, 5: whether these are permitted derivatives under NC/SA/ND |
| B. Fetch audio from the official channel | no data in the repo; `benchmark.py` downloads audio (Dunya/Zenodo), runs extraction | Dunya terms; reproducibility depends on the third-party host staying available; the extraction/Demucs step must then be deterministic and one-command |
| C. Manifest only | file names, md5 checksums and a fetch script; the user supplies the data | weakest reproducibility; strongest on redistribution risk |
| D. Defer | keep ADR-016 as an aspirational standard, per its current wording | none |

Open for each: ADR-016 requires one-command reproduction from a clean clone; B
and C need that wording clarified for fetched data.

## 4. Questions only the researcher can answer
1. Is the benchmark artifact to be public, or private/collaborator-only?
   (Changes which licence conditions bite.)
2. Will the project ever be used commercially? (NC clause.)
3. Is the researcher willing to contact the dataset authors (MTG/UPF) for a
   written position on derived features? Their contact is in both records.
4. Which licence is treated as governing Saraga until clarified?

---

## 5. ADR skeleton — **not recorded; decision blank**

*Proposed number ADR-022 (next free after ADR-021). Do not add to `adr.md` until
a decision is made.*

```
### ADR-022: Reproducibility artifact for Saraga-derived data   [PROPOSED]
- **Context**: ADR-016 requires one-command reproducibility but its data
  requirement is unmet. Q-004 asks whether audio or derived features only may
  be shipped or fetched. Licence facts: see docs/research/Q-004/LICENCE_PREP.md
  (Saraga: CC BY-NC per repo, CC BY-NC-SA per Zenodo v1.5 -- conflict
  unresolved; Varnam: CC BY-NC-ND per Zenodo).
- **Decision**: <BLANK -- researcher to decide>
- **Consequence**: <BLANK>
- **Status**: <BLANK>
- **Source**: Q-004; ADR-016.
```

## 6. Suggested next steps (not authorised)
1. Researcher chooses the questions in section 4.
2. Read the unread sources (Zenodo concept record, Saraga site, Dunya terms)
   to settle the CC BY-NC vs BY-NC-SA conflict.
3. Trace provenance of the "clean wav" and "additional Zenodo" clips from
   committed manifests.
4. Only then record an ADR and, if chosen, build `benchmark.py`.
