# Guard added 2027-01-02: this script rewrites or moves project files and its one job is done.
import os as _os, sys as _sys
if _os.environ.get("SWARAGAM_RUN_ONE_TIME_EDIT") != _os.path.basename(__file__):
    _sys.exit("STOP: %s changes project files and was meant to run once. Read it first; see scripts/archive/one_time_edits/README.md." % _os.path.basename(__file__))

"""Update AGG paths to latest run."""
new_agg = r"D:\Swaragam\pcd_results\aggregation\v1.2\run_20260321_125111"

for fname in ["batch_evaluate.py", "batch_evaluate_random.py"]:
    with open(fname, "r", encoding="utf-8") as f:
        lines = f.readlines()
    for i, line in enumerate(lines):
        if "AGG_FOLDER" in line and "=" in line and 'r"' in line:
            lines[i] = 'AGG_FOLDER   = r"' + new_agg + '"  # 5 ragas, 56 clips (Harikambhoji cleaned)\n'
            print("Updated:", fname)
            break
    with open(fname, "w", encoding="utf-8") as f:
        f.writelines(lines)
print("Done.")
