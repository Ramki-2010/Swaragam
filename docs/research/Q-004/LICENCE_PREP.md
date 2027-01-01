# Q-004 -- licence preparation and ADR skeleton

**Status (updated 2026-12-20).** Sections 1-6 are the preparation written
2026-12-13 and are kept as written. **The decision is now recorded as ADR-022
(2026-12-20), Option C: manifest, not data.** Section 7 below adds the
"commercial later" analysis and the redesigned approach. This is not legal
advice; interpreting a licence is the researcher's call, ideally with qualified
advice. Nothing is being commercialised.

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

---

## 7. Commercial-later design (added 2026-12-20)

**Researcher's stated position (2026-12-20):** nothing is commercialised yet; a
commercial product (a recognition app) is a possible later goal. The repository
is MIT (`LICENSE`).

### What is and is not free to use (general legal knowledge, NOT verified in this
repository, not legal advice)
- Ragas and talas as concepts are not owned by anyone.
- Compositions by composers long dead (e.g. the Trinity) are generally out of
  copyright; the Indian term is life plus 60 years.
- **Not free:** each recording (about 60 years from publication), performers'
  rights (about 50 years), dataset annotations and compilations (the CC terms in
  section 1), and compositions by recently deceased composers.
- So "the tradition cannot be copyrighted" is true of the tradition, not of the
  specific recordings in the 70-clip set.

### Answers needed before any commercial use
1. Which assets feed the product: the MIT code, the trained prototypes/models,
   the data. The data is the asset at risk.
2. Whether a model or features derived from NC/ND data may be used commercially.
   **Not established**; for MTG/UPF or qualified legal advice.
3. A written licence or release for every clip kept, including the "clean wav"
   and "additional Zenodo" clips whose provenance is **not established**.
4. Which compositions are public domain, and a written release from every
   performer.
5. Commercial-use terms of the tools in the pipeline (e.g. the Demucs model
   weights); **not read**.

### Redesigned approach (two tracks, never mixed)
- **Track 1, research benchmark (now; ADR-022).** The 70 clips stay research-only.
  The artifact is a manifest (names, md5, source, licence) plus acquisition
  instructions; no data in the repo. Option B (fetch via `benchmark.py`) is a
  possible later addition if the Dunya terms allow automated fetching.
- **Track 2, commercially cleared dataset (future; NOT authorised, NOT started).**
  New recordings of public-domain compositions with written performer releases
  that cover commercial use of the recordings and of models trained on them.
  It would also address Q-001B-B (Abhogi has only 2 independent compositions).
  It would be a new dataset definition, kept apart from the frozen 70-clip
  baseline, and needs its own pre-registration and the §7 duplicate checks.

### Recommendations (adopted as ADR-022 where marked)
1. Option C for the research benchmark (ADR-022).
2. Treat the stricter CC BY-NC-SA reading as the working assumption for planning
   until the unread sources are checked (ADR-022).
3. Do not use anything derived from the 70 clips commercially without written
   permission or replacement by Track 2 data (ADR-022).
4. Keep Track 2 separate from the baseline (ADR-022).
5. Get qualified legal advice before any launch: models trained on NC data,
   performer releases, composition terms. Not yet done.

### Still open
Dunya terms of use, Zenodo concept record 1256126 and the Saraga site (to settle
CC BY-NC vs BY-NC-SA); provenance of the "clean wav" and "additional Zenodo"
clips; the manifest and `benchmark.py`; any contact with MTG/UPF.

---

## 8. Clip provenance trace (2026-12-20)

Script: `scripts/sandbox_q004_provenance_trace.py` (read-only; the 70 clips are the
canonical LOO population; output in the gitignored results folder). Evidence
labels follow CLAUDE.md section 6: a filename alone never establishes provenance.

| Source group | Clips | Evidence | What was checked |
|---|---|---|---|
| Carnatic Varnam (Zenodo 1257118) | 18 | **RECORD (byte-level)** | Each seed file's CRC32 and size equal the entry in the local `carnatic_varnam_1.0.zip`; the zip's size and md5 equal the Zenodo record's (md5 `6875c31c...f7673e`; the Zenodo values are second-hand, from the 2026-12-13 fetch) |
| Saraga-derived (`.vocal`, `.vocal-s`, `.demucs-vocal`) | 25 | **METADATA** | A Saraga metadata JSON in `datasets/staging_metadata/` matches the title (and artist when the name carries one) and the raga. This ties the clip to a Saraga record, **not** to the audio bytes: the Saraga audio archive is not on this machine |
| Saraga-derived, raga mismatch | 1 | PARTIAL | `Brochevarevarura.vocal` matches a Saraga record whose raga is `Kamas`; the clip is labelled Mohanam (already open, not relabelled) |
| "clean wav" (`Bhairavi_clean_1-6`, `Kalyani_clean_1-6`, `Shankarabharanam_1-6`) | 18 | **NONE: origin not established** | Seed files exist; no committed record names who recorded them. `debug-playbook.md` calls them "Original seed ... clean vocal"; the project began 2025-12-26 |
| Other named clips | 8 | **NONE: origin not established** | `05-Koluvamaregada-MalladiBros`, `19b_FILLER_gajavadana_thodi_krithi-ssi-c09`, `MS Subbulakshmi-Dasharathi Ni Runamu-...`, `kamalambike`, `nI-vantidaivamu-HydBros`, `Thodi kirthi`, `mohanam kirthi`, `Shloka Namaste Sarvalokaanam.vocal-s`. `datasets.md` records the five Thodi ones only as "external" mp3s on an `H:` drive path, with no URL or licence; the two `kirthi` seed files are `.mp4` |

Totals reconcile: 18 + 25 + 1 + 18 + 8 = 70.

### What this means for the licence statement
- **18 clips** are covered by a verified source: CC BY-NC-ND 4.0 (Zenodo, second-hand).
- **26 clips** are linked to a Saraga record (CC BY-NC per repo, CC BY-NC-SA per
  Zenodo; unresolved), 25 by metadata only.
- **26 clips (37%)** have **no established source or licence**. No licence
  statement covers them, and nothing here supports a licence claim for them.

### Documentation conflict found (reported, original line not rewritten)
`.ai-memory/datasets.md` lists Mohanam as "4 varnam + 2 demucs + 4 additional
(Zenodo)". The trace does not support "Zenodo" for those four: the Mohanam
clips that are not varnam files are `Ashwath Narayanan - Evarura`,
`Brochevarevarura`, `Chaitra Sairam - Rakta Ganapatim`, `Mati Matiki` (all
Saraga-style names; three matched to Saraga records), `Shloka Namaste
Sarvalokaanam` (no record) and `mohanam kirthi` (no record). A dated note was
added beside the original line in `datasets.md`.

### Limits
- The Saraga audio archive and the Saraga Zenodo zip are not on this machine, so
  the 25 METADATA links are not byte-verified.
- A title and raga match does not exclude a different performance of the same
  piece.
- Origin of the 26 unestablished clips could be recovered from the researcher's
  own records (download history, the `H:` drive); that is not in the repository.

---

## 9. Terms read 2026-12-20 (second-hand: fetched by subagents, not by me)

| Source | What it says | Gaps |
|---|---|---|
| Zenodo record 1256126 (concept DOI) | Resolves to the one listed version, v1.5 (recid 4301737): `license.id = cc-by-nc-sa-4.0`, `access_right = open`, no `rights` text, no redistribution or commercial-use statement. The record asks users to email mtg-info@upf.edu about their research use (a request, not a licence term). | `/versions` endpoint returned 404, so no other versions' licences could be listed; only one version appears in `relations.version` |
| Saraga site (`mtg.github.io/saraga/`, home page last updated 04 Apr 2022) and GitHub `LICENSE.md` | Audio, manual and automatic annotations: **CC BY-NC 4.0** (verbatim from `LICENSE.md`); code: AGPL-3.0. "ShareAlike"/"SA" appears on **no page read**. No separate licence is stated for editorial metadata or derived files (pitch, tonic). The site says the data can be downloaded directly from Zenodo (record 4301737) and lists mirdata and compiam loaders; the PyCompMusic-API scripts are marked discontinued. No API token or form is mentioned on the pages read. Cite Srinivasamurthy et al., Empirical Musicology Review 16(1), 2021. | Contact page and `contributors.md` not read. The repo's local `docs/access.md` still describes the Dunya token/form route, so the local copy is older than the site |
| Dunya (`dunya.compmusic.upf.edu`) | **Not read.** The site returned HTTP 503 with `Retry-After: 3600`; no retry was made. pycompmusic (MIT code) requires a registered Dunya account and token; its README says nothing on audio download terms, redistribution, commercial use, derived data or rate limits. | Terms of use unknown; whether any exist is **not established** |

### Reading (labelled)
- **Observed:** the two Saraga licence statements still disagree. GitHub/site
  say CC BY-NC (no SA); Zenodo v1.5 says CC BY-NC-SA. Reading the three sources
  did **not** resolve the conflict; it narrowed it to those two statements.
- **Inference (not established):** the Zenodo record's licence field may have been
  set differently from the repository text; which one governs the audio is for
  MTG/UPF to say. ADR-022's working assumption (plan on the stricter BY-NC-SA)
  stands.
- **Consequence for ADR-022 Option B:** Saraga audio is available as an open
  Zenodo download (carnatic zip about 14.4 GB), so a fetch step would not
  depend on Dunya's terms. That changes the Dunya question from "gates fetching"
  to "relevant only if the API route is used". The size makes a one-command
  benchmark heavy; it is a design point, not a decision.
- **Opportunity:** that Zenodo zip is the source record that would let the 25
  Saraga-derived clips be byte-verified (section 8). Downloading it needs the
  researcher's permission (about 14.4 GB).

### Still open (current)
Dunya terms (retry after the 503 clears, or check the site directly); which
Saraga licence governs (a written position from MTG/UPF would settle it);
provenance of the 26 unestablished clips (researcher's own records); the
Mohanam/Kamas label; the manifest and `benchmark.py`; qualified legal advice
before any commercial use.

---

## 10. Byte-level check against the researcher's own copies (2026-12-20)

The researcher already holds the source archives at `G:\Swaragam\Datasets\Audio`
(`saraga1.5_carnatic.zip`, `carnatic_varnam_1.0.zip`, `archive.zip`, a `Thodi`
folder). Nothing was downloaded. `scripts/sandbox_q004_provenance_trace.py` was
extended to compare the seed files with these. **This section corrects
section 8**, which was written before the zip was checked; section 8 is kept as
the record of what was believed at the time.

**Observed facts**
- `saraga1.5_carnatic.zip`: 14,376,627,433 bytes and md5
  `e4fcd380b4f6d025964cd16aee00273d`, both equal to what the Zenodo record reports
  (the Zenodo values are second-hand). `carnatic_varnam_1.0.zip` likewise (section 8).
- `scripts/extract_saraga_audio.py` (committed) reads this zip and writes into
  `datasets/seed_carnatic/`: an extraction record for the Saraga-derived clips.
- Of the 27 Saraga-style clips, **15 are byte-identical** (CRC32 and size) to a zip
  entry (a multitrack vocal stem, or the mix copy), and **12** have their title in
  the zip but the seed audio is not byte-identical: consistent with the Demucs
  separation recorded for them (`debug-playbook.md`), not proof of it.
- Result across the 70 clips: **33 byte-verified** (18 Varnam, 15 Saraga),
  **12 source recording present in the Saraga zip** (derived audio), and
  **25 with no established source** (18 "clean wav", 7 other).

**Corrections to section 8**
- `Shloka Namaste Sarvalokaanam` is in the Saraga zip (stem byte-identical), so it
  is Saraga-derived. The 8 "other" clips are now 7.
- `.ai-memory/datasets.md` lists Mohanam as "4 varnam + 2 demucs + 4 additional
  (Zenodo)". Saraga itself is hosted on Zenodo, so "Zenodo" is consistent with
  Saraga for 5 of the 6 non-varnam Mohanam clips (Evarura, Brochevarevarura,
  Mati Matiki, Shloka Namaste byte-identical or title-matched; Rakta Ganapatim
  title-matched). Only `mohanam kirthi` is unestablished. The conflict reported in
  section 8 therefore reduces to: that the 4 "additional" clips are Saraga, not
  Varnam, and that one Mohanam clip has no source.
- **`Brochevarevarura` is byte-identical to a Saraga stem whose Saraga metadata
  gives the raga as Kamas, while it is labelled Mohanam here.** The label conflict
  now rests on a verified source. It is **not relabelled**; relabelling is a
  methodology change for the researcher (and, for the musicology, a specialist).

**The 25 unestablished clips (not covered by any licence statement)**
- 18 "clean wav" (`Bhairavi_clean_1-6`, `Kalyani_clean_1-6`, `Shankarabharanam_1-6`):
  no source record anywhere in the repository or the G: archives.
- Five Thodi clips whose source mp3s are in `G:\...\Thodi`
  (`05-Koluvamaregada-MalladiBros`, `19b_FILLER_gajavadana_thodi_krithi-ssi-c09`,
  `MS Subbulakshmi-Dasharathi Ni Runamu-...`, `kamalambike`, `nI-vantidaivamu-HydBros`).
  They are **not** in `archive.zip` (CRC/size compared). The folder also holds three
  `.ram` stream pointers to `http://www.shivkumar.org/music/*.rm`
  (`gajavadana-thodi`, `kaddanuvariki`, `ninnuvina`). **Inference, not
  established:** `gajavadana-thodi` may be the origin of the `19b_FILLER_gajavadana`
  clip; the other two are not among the 70. A personal website's recordings carry
  whatever copyright its holder has; **no licence is established**, and none
  should be assumed open.
- `Thodi kirthi` and `mohanam kirthi` (`.mp4` seed files): no source record.

**Limits.** The 12 ZIP-TITLE clips are not byte-verified; a different performance
of the same title is excluded only by the Saraga metadata and by the extraction
script, not by bytes. `archive.zip` was checked only against the five Thodi mp3s.
The origin of the 25 can be recovered only from the researcher's own records.

---

## 11. Manifest and `benchmark.py` built (2026-12-20)

Implements ADR-022's artifact. Files: `scripts/build_benchmark_manifest.py`
(generator), `docs/benchmark/manifest.csv` (70 rows), `docs/benchmark/README.md`,
and `benchmark.py` at the repository root.

**What exists.** The manifest holds names, SHA-256 of each seed file, source
archive and entry, and a licence-status string; no third-party data. `benchmark.py`
checks your seed files against it, checks a feature file exists per clip, then
runs the canonical LOO and compares the totals. On the researcher's machine all
70 seed files verify and the canonical figure is reproduced (25/14/31).

**What this does not do (stated plainly).**
- It does **not** make ADR-016's "one command from a clean clone" true. A clean
  clone has neither the audio nor the features; `benchmark.py` then stops at the
  integrity step (exit 2) and does not claim the figure.
- It does not run feature extraction from audio. Whether extraction reproduces the
  stored features is **not established** (not tested).
- A third party cannot reproduce the figure from the manifest: 25 clips have no
  established source and 12 are Demucs-derived audio. The manifest still lists all
  70, because the canonical 64.1% needs all 70; a 45-clip public subset would
  compute a different number (some ragas fall under the 5-clip guardrail), so it
  was not offered as "the benchmark".
- `Nannu Brova Neeku.vocal` (feature file name) is linked to the seed file
  `Nannu Brova Neeku.demucs-vocal.wav` by title only; the manifest says so.

**Open.** Extraction-determinism test; the 25 unestablished clips; the
`Brochevarevarura` label; MTG/UPF's position on which Saraga licence governs;
Dunya terms (503); legal advice before any commercial use.

---

## 12. Extraction reproducibility (2026-12-20)

Script `scripts/sandbox_q004_extraction_reproducibility.py` (commit `e587af1`, clean tree);
results `run_20261220_230018_q004_extraction_repro` (gitignored). It imports the production `process_file` unchanged, re-points
only its output folder at a new directory, re-extracts all 70 manifest clips on Python
3.14.7 / numpy 2.3.2 / librosa 0.11.0, and compares each file with the stored cache key by
key. The real cache fingerprint was identical before and after (76 files).

**Observed**
- **64 of 70 clips are byte-identical** in every key (all 18 Varnam, 26 of 27 Saraga, 20 of
  25 unestablished, including the two `.mp4` clips). No value-identical-but-different-bytes
  case and no small float drift appeared: a clip either matched exactly or differed for a
  structural reason, below. 72-bin PCD exactly identical for those 64.
- **5 Thodi clips** (BUG-019): `f0`, `voiced_flag`, `sa_hz` byte-identical (so the stored features
  do come from the current seed audio), but `cents_gated`, `gating_ratio` and the stored gating
  parameters differ: they were made by `scripts/extract_new_thodi.py` (no stability gate).
- **`Nannu Brova Neeku.vocal`**: `f0` differs in 9272 of 15504 frames, so the stored feature
  was **not** extracted from the current seed file `Nannu Brova Neeku.demucs-vocal.wav`. A
  follow-up re-extraction from the Saraga zip's `multitrack-vocal.mp3` stem reproduced the
  stored file **byte for byte in every key**. So its source is established at byte level, but
  it is the stem, not the seed file the manifest listed.

**Reading**
- Interpretation: extraction itself is reproducible across the Python 3.10 to 3.14 move for
  the 64 gated-pipeline clips, which is stronger than the earlier 6-file sample.
- Not established: whether the 5 ungated Thodi features change the canonical 25/14/31 (not
  computed), and why the separate extractor was used.
- **Consequence for `benchmark.py`:** extraction from audio can now be tested end to end
  for 64 clips, but a full audio-to-figure run would not reproduce the stored features for
  6 of 70, so it is **not** added; ADR-016's clean-clone requirement stays unmet.

**Update 2026-12-20 (later):** the BUG-019 diagnostic measured whether the five ungated Thodi clips
change the baseline: 25/14/31 became 25/13/32 (label Indeterminate); details in `.ai-memory/bugs.md`.
The "not computed" statement above is the state at the time it was written.

---

## 13. Outreach for new Abhogi data (2026-12-20)

The Vaak archive site could not be read from this machine (TLS handshake failure, and the built-in
browser was not approved), so whether it can supply recordings is **not established**. A draft
permission request is in `docs/research/Q-004/VAAK_PERMISSION_REQUEST_DRAFT.md` (**not sent**; contact
route not established). Any reply must be recorded here with its date and scope before a clip is used.

**What an article by Vaak's founder says (read 2026-12-20 in the built-in browser;
Medium, "Listening with the Eyes", Shreeraam Shankar, 28 Jul 2025).** Summarised, not copied:
- Vaak curates and presents **archival concerts from the 1950s and 60s**, with designed posters.
  The article's embedded videos indicate the recordings are **published as YouTube videos**; it
  says 288 videos had been published as of that date and mentions a Vaak "Revive" series on YouTube.
- Vaak also keeps a repository of concert and portrait **photographs**.
- Some recordings appear to be **shared by collectors** (one is credited to a named individual), so
  Vaak may not itself hold the rights to what it publishes. This is an inference.
- **Not stated:** any licence, copyright statement, permission process, research-use or data-access
  policy, download option, partner arrangement, or contact route.

**Fit with our needs (assessment, not established):**
- The material is full-ensemble concert audio from historic tapes (vocal plus violin, mridangam, etc.),
  not isolated vocals, so it would need vocal separation and may be noisy; the Demucs step already
  exists but its results on 1950s tapes are untested.
- Rights are the likelier obstacle than access: unpublished concert tapes can have several
  rights-holders (performers' estates, the tape owner), and a YouTube video is for streaming. Copying
  audio from YouTube is not assumed permissible; no step in this repository does it.
- **Contact route (checked 2026-12-21):** the Instagram account `@vaak_foundation` exists and links to the
  YouTube channel; no email is printed on the YouTube, Instagram or Facebook pages read, and an email
  supplied in chat is **unconfirmed**. See the draft's contact section.
- A possibly useful, lower-risk ask is a **listing** (raga, composition, performer, venue, year) for
  concerts that include Abhogi, which would show whether any independent Abhogi compositions exist
  before any audio question arises. Whether such a listing exists is not established.

---

## 14. Origin trace of the 25 unestablished clips (2026-12-21)

Method: read-only. Sources: embedded file tags and container metadata (`ffprobe`, ID3), the older
project copy at `G:\Swaragam\Project` (`Links.docx`, `pcd_results/Metadata/`), and the Dec 2025 chat
export saved there. Evidence labels: **observed** (read from a file), **inference** (not established).

**The 18 "clean wav" files (`Bhairavi_clean_1-6`, `Kalyani_clean_1-6`, `Shankarabharanam_1-6`)**
- Observed: stereo, 44.1 kHz, 16-bit WAV, 1 to 28 minutes long, no embedded tags; file dates
  27-28 Dec 2025; the extraction log shows `Bhairavi_clean_1` first processed 2025-12-28.
- Observed: the saved chat export shows the early guidance listed "Freesound Carnatic Varnam
  dataset" or "any clean YouTube rip (for learning only)" as sources, and the researcher writing
  "ok i have downloaded 2 .wav files for each raga". It names no website or video.
- `Links.docx` lists no source for them. **Origin: not established.** If they were ripped from
  streaming sites, that is inference only and would mean no licence applies.

**The two `.mp4` clips**
- `mohanam kirthi.mp4`: AAC audio only, 48 kHz stereo, 201 s; `creation_time` 2026-03-10;
  `com.android.version=16`; the header carries a **Google C2PA (content-credentials) signature
  from the Pixel signing chain**. Observed. **Inference:** recorded on a Google Pixel phone on
  2026-03-10.
- `Thodi kirthi.mp4`: AAC audio only, 32 kHz mono, 528 s; `creation_time` 2020-11-29;
  `com.android.version=11`; no other tags. **Inference:** recorded on an Android phone on 2020-11-29.
- Both look like **phone recordings**, not downloads. Who performed, and who holds the rights,
  is **not established**; if they are the researcher's own or a person who consents, they are
  potentially licensable by that person.

**The five external Thodi mp3s** (files in `G:\Swaragam\Datasets\Audio\Thodi`; tags decoded
by hand, so treat as indicative)
- `05-Koluvamaregada-MalladiBros`: encoder tag **"FreeRIP 2.945"** (a CD ripper), track 5.
  Inference: ripped from a commercial CD (Malladi Brothers).
- `19b_FILLER_gajavadana_thodi_krithi-ssi-c09`: artist tag "Semmangudi", an album tag, track 6.
  A `gajavadana-thodi.ram` stream pointer to `http://www.shivkumar.org/music/` sits in the same
  folder. Inference: from that site's concert collection.
- `kamalambike`: artist tag **"Shivkumar"**, album "Krithis", track 9, medium tag "MIC".
  Inference: from the same site; the performer may be the site's owner.
- `MS Subbulakshmi-Dasharathi Ni Runamu...`: encoded by **ffmpeg (Lavf 60.16.100)** from an
  MP4 container, so converted from a video file; source video unknown.
- `nI-vantidaivamu-HydBros`: artist tag "HydBros"; nothing else.
- None carries a licence. Inference: a CD rip and personal-website recordings are not openly
  licensed. **No licence established for any.**

**Questions only the researcher can answer** (a short answer to each is enough)
1. Where did you download the 18 "clean wav" files (site or video, roughly when)?
2. Are the two `.mp4` clips recordings you made, or someone else's? Who is singing or playing?
3. For the five Thodi files: where did each come from (site, CD, video)?
4. Do you still have download history, browser bookmarks or a Downloads folder from Dec 2025?

**Researcher's answers (2026-12-23).** These are the researcher's recollection, not
file-level proof; no video or page URL is recorded.
1. The 18 "clean wav" files came from **YouTube videos** (which videos: not identified).
2. The two `.mp4` clips: **does not remember** who made them. The phone-recording reading
   stays an inference; performer and rights stay not established.
3. The five external Thodi files: the tag evidence above **is right** (CD rip,
   `shivkumar.org`, converted video).

Consequence: **no licence is established for any of the 25**, so their status does not
change. YouTube and CD sources give no permission to redistribute or use commercially
(general understanding, not legal advice); they remain research-only and outside every
public licence statement (ADR-022). Note the dependence: 6 of 11 Bhairavi, 6 of 14
Kalyani and 6 of 9 Shankarabharanam clips are YouTube-sourced.

## 15. Likely YouTube sources of 17 clips (2026-12-24)

Method: YouTube searches by raga name; a video is listed when its raga matches and its length is
within 1.5 s of the seed file. **INFERENCE, not proof:** no audio was compared, and a few length
matches could be coincidence. The Thodi file also matches on title and is linked from the
`shivkumar.org` index page. Singer names are as given by the video title or channel.

| Clip | Likely singer | Video |
|---|---|---|
| `Bhairavi_clean_1` | VoxGuru ft. Rathna Prabha | https://www.youtube.com/watch?v=YNvgx_KFiio |
| `Bhairavi_clean_3` | Sithara Krishnamoorthy | https://www.youtube.com/watch?v=GgNpoSm_AEY |
| `Bhairavi_clean_4` | Kalyanapuram S Aravind | https://www.youtube.com/watch?v=Skwq-YUyclY |
| `Bhairavi_clean_5` | T M Krishna | https://www.youtube.com/watch?v=L_GBDkjpYXA |
| `Kalyani_clean_1` | VoxGuru ft. Rathna Prabha | https://www.youtube.com/watch?v=D58QB7npY-o |
| `Kalyani_clean_2` | Sruthi Ramesh | https://www.youtube.com/watch?v=ynyBxTl0-FE |
| `Kalyani_clean_3` | Amrutha Venkatesh | https://www.youtube.com/watch?v=Ol51u5A6yK4 |
| `Kalyani_clean_4` | Sithara Krishnamoorthy | https://www.youtube.com/watch?v=FuzDhLB-vFg |
| `kalyani_clean_5` | Abhishek Raghuram | https://www.youtube.com/watch?v=AizTLgTYfnA |
| `Kalyani_clean_6` | Amrutha Venkatesh | https://www.youtube.com/watch?v=Uy8ZHWiborI |
| `Shankarabharanam_1` | Trichur Brothers | https://www.youtube.com/watch?v=CcKocZGZSV8 |
| `Shankarabharanam_2` | Semmangudi Srinivasa Iyer | https://www.youtube.com/watch?v=_pjyGClTg3w |
| `Shankarabharanam_3` | Sithara Krishnamoorthy | https://www.youtube.com/watch?v=Y1wuCrQSGTc |
| `Shankarabharanam_4` | Amrutha Venkatesh | https://www.youtube.com/watch?v=zhWsE0xpoKg |
| `Shankarabharanam_5` | Nedunuri Krishnamurthy ft. Malladi Suri Babu | https://www.youtube.com/watch?v=6I7dzgk69zE |
| `Shankarabharanam_6` | M S Subbulakshmi | https://www.youtube.com/watch?v=hECvvLVgDIU |
| `MS Subbulakshmi-Dasharathi Ni Runamu (Thodi)` | M S Subbulakshmi | https://www.youtube.com/watch?v=wHR0_eMIIJc |

Not matched: `Bhairavi_clean_2`, `Bhairavi_clean_6`. **No licence follows from any of this**; the
section 14 consequence is unchanged. Use: the singer names allow performer-held-out checks later.
No published Sa value was found for any of the 25 clips (dataset lists were only partly readable).

## 16. Checklist to settle the open licences (2027-01-02, work plan 5.4)

Prepared for the researcher; nothing was sent, removed or replaced. Not legal advice. The licence pages were read again on 2027-01-02 (through a subagent), with the same result as section 9:
Zenodo 4301737 says CC BY-NC-SA 4.0; `LICENSE.md` of github.com/MTG/saraga says CC BY-NC 4.0 for audio and annotations. Also: Zenodo 1257118 (varnam) CC BY-NC-ND 4.0, 17405610 (Saraga Audiovisual) CC BY-NC 4.0, 7278506 (features) CC BY 4.0.

### A. The Saraga conflict (26 clips)
- [ ] Until it is settled, keep to the stricter reading, CC BY-NC-SA 4.0 (ADR-022).
- [ ] The researcher sends the letter below to mtg-info@upf.edu (the address on the Zenodo record). Final text, 2027-01-02; not sent.

  > **Subject:** Saraga 1.5 (Carnatic): which Creative Commons licence applies?
  >
  > Dear MTG team,
  >
  > I use the Carnatic part of Saraga 1.5 in a private, non-commercial research project on recognising ragas. Thank you for making it available.
  >
  > I found two different licence statements:
  > - the Zenodo record (https://zenodo.org/records/4301737) says CC BY-NC-SA 4.0;
  > - LICENSE.md in https://github.com/MTG/saraga says CC BY-NC 4.0 for the audio and the annotations.
  >
  > Could you tell me:
  > 1. Which licence applies to the audio, and which to the annotations?
  > 2. Do you regard numerical features computed from the audio (pitch tracks, pitch histograms, averages over several recordings) as adapted material under that licence?
  > 3. If I publish results or such averaged features for non-commercial use, is citing the Saraga paper (Srinivasamurthy et al., Empirical Musicology Review 16(1), 2021) and the Zenodo record enough, or do you ask for anything more?
  >
  > Kind regards,
  > [name]

- [ ] File the answer here with its date. Change `licence_status` only in a new manifest version, never in `manifest_v140.csv` (its hash is pinned).
- [ ] No answer after about a month: record "asked, no answer" and keep the stricter reading.

### B. The 25 clips without an established licence
None can be cleared by more searching alone: a source found on YouTube or a CD brings no permission with it (section 14). For each, one of three endings: **permission in writing**, **replaced by a licensed clip**, or **research-only, never released**.

| Group | Clips | First step | Likely ending |
|---|---|---|---|
| Likely singer and video known (section 15) | `Bhairavi_clean_1, 3, 4, 5`; `Kalyani_clean_1` to `6`; `Shankarabharanam_1` to `6`; `MS Subbulakshmi-Dasharathi Ni Runamu` (17) | Confirm by listening to clip and video side by side; then ask the channel, or replace | Replace. Living singers can be asked; for M S Subbulakshmi and Semmangudi the rights lie with labels or heirs |
| CD or website copies, by tags | `05-Koluvamaregada-MalladiBros`, `19b_FILLER_gajavadana`, `kamalambike`, `nI-vantidaivamu-HydBros` (4) | Ask the label or shivkumar.org only if the clip is indispensable | Replace |
| Nothing known | `Bhairavi_clean_2`, `Bhairavi_clean_6`, `mohanam kirthi`, `Thodi kirthi` (4) | The researcher's own memory or download history; the two `.mp4` files have no known maker | Replace |

- [ ] Decide the purpose first: for private research nothing has to happen now; before any release of audio, features or models each clip needs one of the three endings.
- [ ] **Replacements at hand:** the 24 added recordings of candidate v1.6.0 (CC BY-NC 4.0). By raga the 25 are Kalyani 6, Bhairavi 6, Shankarabharanam 6, Thodi 6, Mohanam 1. The other 44 clips of v1.4.0 hold 3 to 8 per raga (Shankarabharanam 3); with the 24 every raga would have at least 6 (Bhairavi 6, Shankarabharanam 7).
- [ ] A dataset without the 25 is a **new version**, scored beside the old one. What dropping them costs is not measured. v1.3.2 and v1.4.0 stay as they are.
- [ ] Models are averages over these clips. Whether sharing them needs permission is a legal question: ask before any release.
