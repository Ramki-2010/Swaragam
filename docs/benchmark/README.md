# Benchmark data manifest (ADR-022, Option C)

`manifest.csv` lists the 70 evaluation clips with a SHA-256 for each seed audio
file, the source archive and entry it came from, and a licence-status string.
**No third-party audio, feature files or `.npz` are in this repository.** This is
not legal advice; see `docs/research/Q-004/LICENCE_PREP.md` for the sources and
open questions. Regenerate with `scripts/build_benchmark_manifest.py` (needs the
researcher's source archives).

Run the check: `my_virtual_env_swarag\Scripts\python.exe benchmark.py`

`manifest_next.csv` lists the separate 69-clip next version (research-only, **not the
canonical baseline**; `docs/research/DATASET-NEXT/PRE_REGISTRATION.md` s.14). `benchmark.py`
does not use it.

`manifest_v140.csv` lists dataset v1.4.0: the same 69 clips with a corrected Sa and the repaired gate
(research-only, **not the canonical baseline**; `docs/research/TONIC/CORRECTED_VERSION_DRAFT.md`). It names
where each Sa came from, not its value. `benchmark.py` does not use it.

## What `benchmark.py` does and does not do
It verifies your seed files against the manifest, checks that a feature file
exists for each clip, then runs `scripts/sandbox_loo_v131_canonical.py` and
compares the totals with the canonical figure in `PROJECT_STATUS.md`. It does
**not** extract features from audio, and the figure is reproduced only on a
machine that holds all 70 seed files and their features. Re-extraction was tested
separately (`docs/research/Q-004/LICENCE_PREP.md` s.12): 64 of 70 clips reproduce
byte for byte; 5 Thodi clips were produced by a different ungated extractor
(BUG-019) and 1 Abhogi clip's stored feature comes from a Saraga stem, so an
audio-to-figure run would not reproduce the stored features for those 6. It does not satisfy
ADR-016's "one command from a clean clone"; that stays unmet (ADR-022).

## Where the clips come from (by `source_group`)
| Group | Clips | How to obtain | Licence status (see manifest) |
|---|---|---|---|
| `varnam` | 18 | Carnatic Varnam Dataset, Zenodo record 1257118 (`carnatic_varnam_1.0.zip`, md5 `6875c31ce027754ef96f1b3412f7673e` per the Zenodo record) | CC BY-NC-ND 4.0 per the Zenodo record |
| `saraga` | 27 | Saraga 1.5 Carnatic, Zenodo record 4301737 (`saraga1.5_carnatic.zip`, about 14.4 GB, md5 `e4fcd380b4f6d025964cd16aee00273d` per the Zenodo record). 15 seed files are byte-identical to archive entries; 12 are derived (Demucs-separated) audio whose source recording is in the archive | CC BY-NC 4.0 per the Saraga repo; CC BY-NC-SA 4.0 per Zenodo; unresolved |
| `unestablished` | 25 | **No source established.** Nobody can fetch these from this manifest: 18 "clean wav" (from YouTube per the researcher, videos not identified), 5 external Thodi mp3s, 2 `.mp4` | none; no licence statement covers them |

The 12 derived Saraga clips and the 25 unestablished clips cannot be recreated
from a public archive by following this manifest, so a third party cannot
reproduce the canonical figure from it. Only the holder of the same seed files
can. One row (`Brochevarevarura`) carries a disputed raga label (Saraga: Kamas;
labelled Mohanam here); it is not relabelled.
