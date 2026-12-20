"""
benchmark.py -- ADR-016 entry point, scoped by ADR-022 (manifest, not data).

    my_virtual_env_swarag\\Scripts\\python.exe benchmark.py [--data-dir DIR]

What it does, in order (each step stops the run on failure; nothing is edited):
  1. Loads docs/benchmark/manifest.csv and asserts it lists 70 clips.
  2. INTEGRITY: checks every seed audio file under --data-dir (default
     datasets/seed_carnatic) against the manifest SHA-256.  Third-party audio
     is NOT in this repository (ADR-022); you must hold the files yourself.
     See docs/benchmark/README.md for where each group comes from and which 25
     clips have no established source (they cannot be fetched by anyone).
  3. FEATURES: checks that a feature file exists for every manifest clip in
     pcd_results/features_v12/ (extraction from audio is NOT run here).
  4. BASELINE: runs scripts/sandbox_loo_v131_canonical.py and compares its
     totals with the canonical figure.

It reproduces the canonical figure only on a machine that holds all 70 seed
files AND their extracted features.  It does NOT make ADR-016's
"one command from a clean clone" true: a clean clone has neither.  It is an
integrity-plus-regression check for the researcher (ADR-016's tripwire role).

Exit codes: 0 baseline reproduced; 1 baseline differs; 2 integrity or
features incomplete (the canonical figure is not claimed); 3 usage/manifest error.
"""
import os
import re
import sys
import csv
import argparse
import hashlib
import subprocess

REPO = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(REPO, "docs", "benchmark", "manifest.csv")
FEAT_DIR = os.path.join(REPO, "pcd_results", "features_v12")
LOO = os.path.join(REPO, "scripts", "sandbox_loo_v131_canonical.py")

# Canonical figure, from PROJECT_STATUS.md (and Phase 1-F control arm F0):
# 70 clips, 25 correct / 14 wrong / 31 UNKNOWN (25/39 decided = 64.1%).
EXPECTED = dict(total=70, correct=25, wrong=14, unknown=31)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 22), b""):
            h.update(blk)
    return h.hexdigest()


def die(code, msg):
    print(msg)
    sys.exit(code)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--data-dir", default=os.path.join(REPO, "datasets", "seed_carnatic"))
    args = ap.parse_args()

    if not os.path.isfile(MANIFEST):
        die(3, "manifest not found: %s" % MANIFEST)
    with open(MANIFEST, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if len(rows) != EXPECTED["total"]:           # L-056
        die(3, "L-056: manifest has %d rows, expected %d" % (len(rows), EXPECTED["total"]))
    print("manifest: %d clips (%s)" % (len(rows), os.path.relpath(MANIFEST, REPO)))

    # ---- 2. integrity ---------------------------------------------------
    missing, bad, ok = [], [], 0
    for r in rows:
        p = os.path.join(args.data_dir, *r["seed_file"].split("/"))
        if not os.path.isfile(p):
            missing.append(r); continue
        if os.path.getsize(p) != int(r["seed_size"]) or sha256(p) != r["seed_sha256"]:
            bad.append(r); continue
        ok += 1
    print("integrity: %d verified, %d missing, %d mismatched (data dir: %s)"
          % (ok, len(missing), len(bad), args.data_dir))
    for r in missing[:10]:
        print("  missing   [%s] %s" % (r["source_group"], r["seed_file"]))
    for r in bad[:10]:
        print("  MISMATCH  [%s] %s" % (r["source_group"], r["seed_file"]))
    if missing or bad:
        by = {}
        for r in missing + bad:
            by[r["source_group"]] = by.get(r["source_group"], 0) + 1
        die(2, "INTEGRITY INCOMPLETE (%s): the canonical figure is not claimed. "
               "See docs/benchmark/README.md." % by)

    # ---- 3. features ----------------------------------------------------
    feats = [f for f in os.listdir(FEAT_DIR)] if os.path.isdir(FEAT_DIR) else []
    nofeat = [r["clip"] for r in rows
              if not any(f.startswith(r["clip"] + "_") and f.endswith(".npz") for f in feats)]
    print("features: %d of %d clips have a feature file in %s"
          % (len(rows) - len(nofeat), len(rows), os.path.relpath(FEAT_DIR, REPO)))
    if nofeat:
        for c in nofeat[:10]:
            print("  no feature file: %s" % c)
        die(2, "FEATURES INCOMPLETE: extraction from audio is not part of this "
               "benchmark; the canonical figure is not claimed.")

    # ---- 4. baseline ----------------------------------------------------
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    res = subprocess.run([sys.executable, LOO], capture_output=True, text=True,
                         encoding="utf-8", env=env)
    if res.returncode != 0:
        print(res.stdout[-800:]); print(res.stderr[-800:])
        die(3, "canonical LOO script failed (exit %d)" % res.returncode)
    m = re.search(r"Total\s*:\s*(\d+)\s+Correct:\s*(\d+)\s+Wrong:\s*(\d+)\s+Unknown:\s*(\d+)",
                  res.stdout)
    if not m:
        die(3, "could not read totals from the canonical LOO output")
    got = dict(zip(("total", "correct", "wrong", "unknown"), map(int, m.groups())))
    print("baseline: got %s, expected %s" % (got, EXPECTED))
    if got != EXPECTED:
        die(1, "BASELINE DIFFERS from the canonical figure.")
    dec = got["correct"] + got["wrong"]
    print("BASELINE REPRODUCED: %d/%d decided = %.1f%% (extraction not re-run)"
          % (got["correct"], dec, 100.0 * got["correct"] / dec))
    sys.exit(0)


if __name__ == "__main__":
    main()
