# One-time edits, kept for the record

Sixteen scripts of March 2026 that rewrote production code, documentation or settings once. Their work is done and in the Git history; nothing live imports them. Moved here from `scripts/` on 2027-01-02 (work plan 5.3).
Run today, they would overwrite current files with old text, and `_lock_v13.py` would also move files. Several use fixed `D:\Swaragam` paths or paths relative to the old folder.

Each stops at once. To run one anyway, set the environment variable `SWARAGAM_RUN_ONE_TIME_EDIT` to its file name. `scripts/_cleanup_duplicates.py` (March 2026) has the same guard but stays in place, because `CLAUDE.md` section 7 refers to it there.
