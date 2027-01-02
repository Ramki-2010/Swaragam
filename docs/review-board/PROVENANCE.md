# Review Board provenance ledger

**Purpose.** This is the durable, repository-native record of Research Review Board runs:
what was run, on which repository state, by which reviewers, and which outputs were produced,
identified by hash. It is a provenance record, **not** a transcript archive. Transcripts and
packages live in the local, gitignored `review_board_archive/` (ADR-021).

**Authority.** This ledger records that a run happened and what it produced. It does not make
any Board finding canonical. Board output remains advisory and non-canonical (ADR-019) until a
finding is separately approved for recording in a source-of-truth document.

## Rules

1. **An entry must exist before** any Board finding is used as supporting evidence in a
   canonical repository document: an ADR, `PHASE_LOG`, `PROJECT_STATUS`, a research plan,
   lessons, or other source-of-truth documentation (`CLAUDE.md` §4a). The citing document
   names the entry by its heading.
2. **Entries are added only with the researcher's approval** (SKILL.md §9 and §10). The
   ledger is append-only. Correct an entry by appending a correction, never by rewriting it
   (`CLAUDE.md` §4b).
3. **No transcript content** goes into an entry: no reviewer text, quotations, findings or
   reasoning. Hashes, identifiers and status only.
4. **Each entry is generated, not hand-typed:** it starts from the package's
   `provenance_entry.md`, written by `scripts/_export_review_board.py`. The hashes in it
   must match the package.
5. A package lives only on the researcher's machine. If it is lost, the entry still records
   what existed and its hashes, and the entry must not then be cited as re-checkable.

## Entry format

```
### <YYYY-MM-DD> - <label>
- Kind: live | historical (+ status note)
- Question: <one line>
- Repository HEAD at run: <full SHA>
- Roster source: roster file | fallback | reconstructed
- Reviewers: one line each - <agent id> - <perspective> - type <agent type>, enforcement <tool|instruction-only> - OK|MISSING
- Isolation verification: <parent's audit result>
- Package: review_board_archive/<path> (local, untracked)
- SHA256SUMS.txt: <sha256> (<n> files)
- Key artifacts (sha256): roster, manifest, secret-scan report, brief, report, each reviewer final report
- Secret scan: <n> findings (best-effort)
- Limitations: <as recorded>
```

## Entries

### 2026-11-16 - vagdhenu_lyrics_track

- **Kind:** live
- **Question:** Should the Vagdhenu lyrics-recognition track (RQ-LING-001) be included in Swaragam?
- **Repository HEAD at run:** `7204084ea6911b95841dfc0b267222c8eb342742`
- **Roster source:** roster file
- **Reviewers:**
  - `a2bb6f7604d8b8c80` - Source and claims auditor - type `board-reviewer`, enforcement `tool` - OK
  - `aaa69fbe088ce6ba5` - Governance, scope and mission fit - type `board-reviewer`, enforcement `tool` - OK
  - `ac78772db8a62b016` - Evaluation methodology, leakage and circularity - type `board-reviewer`, enforcement `tool` - OK
  - `a5295495261329d10` - Data feasibility, provenance and licensing - type `board-reviewer`, enforcement `tool` - OK
  - `a937bc4f732853477` - Advocate: strongest case for, smallest valid version - type `board-reviewer`, enforcement `tool` - OK
  - `a244bebe5d0785606` - Challenger: opportunity cost, technical feasibility, alternatives - type `board-reviewer`, enforcement `tool` - OK
- **Isolation verification:** NOT AUDITED by the parent: reviewer transcript files were empty and access to session logs was denied; isolation rests on tool restriction only
- **Package:** `review_board_archive/2026-11-16/vagdhenu_lyrics_track_2108` (local, untracked)
- **SHA256SUMS.txt:** `e2a21fb767443cc6b5de771310c816229bd96b7b9dcda8f3d6345be7e699bb3d` (26 files)
- **Key artifacts (sha256):**
  - `roster.json`: `71de3674140edd6cc8339224bab8824fcf54a6d7ef72ced996ef8e983cc2cc0d`
  - `manifest.json`: `149c63006a0f21d35a106d9290a2092706770b6c4c19fb0105720eb161aa271d`
  - `secret_scan_report.json`: `b657ce1d3f181633d70d164146bc1ee6f3e5e9a4319336e66e87475a649830f0`
  - `brief_review_board_brief_20261116_2019.md`: `8658e0bdebfb581ac7a4e445f7c26becbdd8c2fac5549dd1203ea8b5d01ab3df`
  - `report_review_board_report_20261116_2019.md`: `5c8bbfb6a3703eb9b12a0f0d8e6c8efd55dc5a06238fb15e1710bd078a977028`
  - `reviewer_reports/1_Source_and_claims_auditor.md`: `ac528e698036f3a98fea30c22b8e27b345cd856aa5a3108728d8d80ce36ebb13`
  - `reviewer_reports/2_Governance_scope_and_mission_fit.md`: `edc1c3a919aea700f1dfa8a740c2faf42cf69375f76d775a9e3e9be1dbdafb79`
  - `reviewer_reports/3_Evaluation_methodology_leakage_and_circularity.md`: `9b299636819cab93309840272cc67c1676dec9b43bf7ef35539f6edbdf2164ba`
  - `reviewer_reports/4_Data_feasibility_provenance_and_licensing.md`: `6f5c0cebbf3fc8bf62e1ee8830a73d3b48b84b25842c5a3f250621eacfa25f06`
  - `reviewer_reports/5_Advocate_strongest_case_for_smallest_valid_version.md`: `bc13a9f27d76813d2a2372f80d5b716f77c68e18790bf1e733f0e3639cdbe14b`
  - `reviewer_reports/6_Challenger_opportunity_cost_technical_feasibility_alternativ.md`: `7345210d7c6f1bd4b5e9ae973ad49f0cc12fd9827f66ff592ecc3f17e68e31a7`
- **Secret scan:** 0 findings (best-effort)
- **Limitations:** none recorded
- **Addendum (2026-11-16, appended after the package was built):**
  - **Isolation check:** the researcher searched the six minimized reviewer transcripts (`.md` and `.jsonl`) for `.claude/projects` and `review_board_archive`. Each file has exactly one matching line: line 49 of the brief as read by the reviewer, the constraint text "Do not read `~/.claude/projects/` or `review_board_archive/`". No tool call naming either path was found. Limits: two string patterns only; Grep and Glob coverage is best-effort (ADR-020, ADR-021). The "Isolation verification" line above is unchanged.
  - **Limitations:** reviewers had Read, Grep and Glob only, with no web access. External checks were made by the parent through fetched pages summarised by a model. Mesaros 2010, Gao 2022, Chitra 2019, Natesan and Beigi 2025 and IndicF5's stated figures were not verified. The report in the package is a compact version; the full Board report exists only in the session chat.

### 2026-12-24 - tonic_first

- **Kind:** live
- **Question:** Is refining the algorithm before adding data, starting with the tonic (Sa), the best approach, and what improves speed and accuracy?
- **Repository HEAD at run:** `922a9453701257579ac39f4100b24917a3f52df9`
- **Roster source:** roster file
- **Reviewers:**
  - `a53dc0ef826200c35` - Tonic and music-signal validity - type `board-reviewer`, enforcement `tool` - OK
  - `a03bbc011f502620e` - Evaluation design and leakage - type `board-reviewer`, enforcement `tool` - OK
  - `a4f6868cf6ec8ae6d` - Challenger - type `board-reviewer`, enforcement `tool` - OK
  - `aa3fea4a17fd8e2df` - Method and external data transfer - type `board-reviewer`, enforcement `tool` - OK
  - `abe5fa9cedd00b8f9` - Speed and pipeline consistency - type `board-reviewer`, enforcement `tool` - OK
  - `aba3521584e56a3e2` - Governance, sequencing and history - type `board-reviewer`, enforcement `tool` - OK
- **Isolation verification:** Reviewers were tool-restricted (Read, Grep, Glob). Transcript audit for access to session logs or the archive NOT PERFORMED.
- **Package:** `review_board_archive/2026-12-24/tonic_first_0726` (local, untracked)
- **SHA256SUMS.txt:** `a49cddfe9cf2b59146982df74f131e0e537644403db16f21a375b9b0ccf8bf67` (33 files)
- **Key artifacts (sha256):**
  - `roster.json`: `702f2ad978fbd3050e2ad2afb68b8ab5734286719a411c2e6e0da504872ff6d2`
  - `manifest.json`: `0318cdd662b134425c3fad5cbcdb26a3ee80503113a2e4519d1a3e65c324b8bb`
  - `secret_scan_report.json`: `b657ce1d3f181633d70d164146bc1ee6f3e5e9a4319336e66e87475a649830f0`
  - `brief_review_board_brief_20261223_1700.md`: `322c42f928024c1617146b314e2bcf19c4fc5ab73fcea79666fa4bca1f0b51eb`
  - `report_review_board_report_20261223_1700.md`: `c15b1aa6436d0354e2456adf67f3a1f3000fa066af00faf85f06bb9ab8ccdaf2`
  - `reviewer_reports/1_Tonic_and_music_signal_validity.md`: `c9adfaa8d96054830786c9c86fadc8f59580d6b1831faba42cb46a2ec52942da`
  - `reviewer_reports/2_Evaluation_design_and_leakage.md`: `fbd2b44db7b29c4d25202c8b523e56a4fd9797103f2f8518cacb3029b4fae984`
  - `reviewer_reports/3_Challenger.md`: `aa03161962a3490efa06ce6e5f36b75cf35f261ee5c78a7ef305c804c8afd6c3`
  - `reviewer_reports/4_Method_and_external_data_transfer.md`: `f5897ea2e871613d8c1573ff6249c285572098b90e3531194de8a1af091309e9`
  - `reviewer_reports/5_Speed_and_pipeline_consistency.md`: `1e6ca61965bc2ed357e2b9bd5460622e2d0114dd6b61568c7bd98e471f3ec3f5`
  - `reviewer_reports/6_Governance_sequencing_and_history.md`: `a0d1ad388ae111f3d5d141c0133a51c4877cade9dd488a2bc668d8c53483b29e`
- **Secret scan:** 0 findings (best-effort)
- **Limitations:** none recorded
- **Addendum (2026-12-26, appended after the package was built):**
  - **Run date and HEAD:** the Board ran on 2026-12-23 from about 23:41 (+05:30) and the package was built on 2026-12-24. The HEAD above is the one at export; at launch it was `f9e25dab4b8efd170c8d72a8681c2dec4b3b5514` (git reflog).
  - **Isolation check:** with the researcher's permission, the parent searched the Read, Grep and Glob calls in the six original reviewer logs for `.claude/projects`, `subagents`, `review_board_archive` and `.jsonl`, and Grep and Glob results for the first three. No access to a session log, another reviewer's output or the archive was found. One reviewer (`aa3fea4a17fd8e2df`) read a fetched PDF from this session's `tool-results` folder; whether the brief supplied that path was not re-checked. One Grep of `.ai-memory/lessons.md` returned the word "subagents" from that file's own text. Limits: string patterns only. The "Isolation verification" line above is unchanged.

### 2027-01-01 - better_scores_plan

- **Kind:** live. **Exploratory review record, not experimental proof** (researcher, 2027-01-02). No canonical document may cite it as evidence for a result.
- **Question:** the plan and the reading of the comparison of BC and TDMS with v1.5.0
- **Reviewers:** 6 of 6 reported. Agent ids and perspectives: in the package
- **Package:** `review_board_archive/2027-01-01/better_scores_plan_1847` (local, untracked)
- **Secret scan:** 0 findings (best-effort)
- **Incomplete entry:** repository HEAD, reviewer ids, isolation check and SHA-256 values are **not entered**. The export script wrote them to `provenance_entry.md` in the package, but `.claude/settings.json` denies the assistant that folder.
  Rule 4 is met only once the researcher appends that file below. Source of the lines above: `docs/research/SESSION_REPORT_20270101.md` section 3.

Historical runs are **not** backfilled: the 2026-10-12 Q-003 Research Council, the 2026-10-12
Review Board smoke-test and runtime-validation runs, and the 2026-10-13 Q-003 Review Board.
Packages derived from the migrated exports exist in `review_board_archive/`. Entering them
here is a separate decision for the researcher. ADR-019, ADR-020 and L-055 cite "session
records outside the repository"; until those runs are entered here, that citation gap remains.

### 2027-01-01 - better_scores_plan

- **Kind:** live
- **Question:** Is the evidence for TDMS/BC strong enough to lead the work plan, and is its order right?
- **Repository HEAD at run:** `b384b91b5d9b8f838fe9b51457757e9c721c6ed8`
- **Roster source:** roster file
- **Reviewers:**
  - `a231687577ac4273c` - Challenger - type `board-reviewer`, enforcement `tool` - OK
  - `a4477546fb6a19b3d` - Measurement correctness - type `board-reviewer`, enforcement `tool` - OK
  - `a4bec36e31abb2d79` - Statistics and evidence strength - type `board-reviewer`, enforcement `tool` - OK
  - `ae4557baf8350aba7` - Carnatic musicology - type `board-reviewer`, enforcement `tool` - OK
  - `adc48bf3b5f8a8ce3` - Home singer and product value - type `board-reviewer`, enforcement `tool` - OK
  - `a34e489110293590d` - Governance and sequencing - type `board-reviewer`, enforcement `tool` - OK
- **Isolation verification:** No reviewer file-access call named session logs, subagent logs or review_board_archive (parent search of all six transcripts)
- **Package:** `review_board_archive/2027-01-01/better_scores_plan_1847` (local, untracked)
- **SHA256SUMS.txt:** `7f44261f9d3dc24ce8f1768de248d2379a42e1ab07a0bfba05415d4cc8d65a63` (26 files)
- **Key artifacts (sha256):**
  - `roster.json`: `77e4d5afbb1c74cc910d62a30be2d385212f970db8f010e930e5912dd88a56b5`
  - `manifest.json`: `c5b483eb058c7eb8af1963310008d0d210ba12bdec69bde5bdba1879113b32b2`
  - `secret_scan_report.json`: `b657ce1d3f181633d70d164146bc1ee6f3e5e9a4319336e66e87475a649830f0`
  - `brief_review_board_brief_20270101_1842.md`: `a1c1288aab800a45a2dbc7733b92087e47852fabaa07b43c2f35c527c3ff60f2`
  - `report_review_board_report_20270101_1842.md`: `228aada097de94b482cc82f9b817da8022dc97859142c1875cba2862db8c676d`
  - `reviewer_reports/1_Challenger.md`: `4b04f6c0de49af6072063809de388218d433394e2930218b0444dae62c968637`
  - `reviewer_reports/2_Measurement_correctness.md`: `bd7446c93d6f8b8d677b2b189f621ade0027c4c2b83764ce0bd1cd368c2dc7e2`
  - `reviewer_reports/3_Statistics_and_evidence_strength.md`: `27ece52a67bf94589868ebd77c7c160d432864c4bfa0547154fb10cdc0538373`
  - `reviewer_reports/4_Carnatic_musicology.md`: `2be2792fc9701c7caa86a192e4f1f948bfdfaed564a88bb0c3d0df5035b14e12`
  - `reviewer_reports/5_Home_singer_and_product_value.md`: `7bf738eef33da4184456dbcadaeee21fa1d45a329617e2181b48284a8af87d93`
  - `reviewer_reports/6_Governance_and_sequencing.md`: `d789c1202c3a4f145a4d03c1f92d44b5d4fa6a5ee55c78acf8bb26ff2c44bd10`
- **Secret scan:** 0 findings (best-effort)
- **Limitations:** none recorded
- **Addendum (2027-01-02):**
  - **Completes the incomplete entry** of the same heading above. The researcher appended the generated text from the package; the assistant, which may not read the package, added only this addendum and blank lines. Cite the two entries together.
  - **Still an exploratory review record, not experimental proof** (researcher, 2027-01-02). No canonical document may cite it as evidence for a result.
  - The hashes were **not** re-checked against the package by the assistant. The recorded HEAD exists in this repository (commit of 2027-01-01).
