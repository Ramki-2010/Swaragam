"""
Build the next dataset version (option A, 69 clips).

Design: docs/research/DATASET-NEXT/PRE_REGISTRATION.md sections 2, 8 and 9.
Build approved by the researcher in session on 2026-12-23.  `next` is a
placeholder name.

Reads  : docs/benchmark/manifest.csv, pcd_results/features_v12,
         the BUG-019 production re-extractions, and the Saraga zip (--saraga-zip)
         for the size and SHA-256 of one stem.
Writes : pcd_results/features_next/ (gitignored; must not exist yet) and
         docs/benchmark/manifest_next.csv.
Never touches features_v12, manifest.csv or datasets/seed_carnatic.
"""
import os
import csv
import json
import shutil
import hashlib
import zipfile
import argparse
from collections import Counter

import numpy as np

from sandbox_q004_extraction_reproducibility import (
    FEAT, MANIFEST, fingerprint, git_porcelain, load_manifest, stored_feature, stop,
)
from sandbox_bug019_ungated_thodi import FIVE, REEXTRACT_RUN, find_one, sha256
from sandbox_dataset_next_removal_test import BUG019_META, EXPECT_69, REMOVED

OUT_FEAT = os.path.join(os.path.dirname(FEAT), "features_next")
OUT_MANIFEST = os.path.join(os.path.dirname(MANIFEST), "manifest_next.csv")
NANNU = "Nannu Brova Neeku.vocal"
PARAMS = ["window_size", "drift_threshold", "voiced_ratio_threshold"]
NEW_COLS = ["feature_file", "feature_sha256", "extractor"] + PARAMS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saraga-zip", required=True)
    args = ap.parse_args()
    if git_porcelain():
        stop("working tree not clean")
    if os.path.exists(OUT_FEAT) or os.path.exists(OUT_MANIFEST):
        stop("output already exists; never overwritten")
    fp0, man0 = fingerprint(FEAT), sha256(MANIFEST)
    with open(BUG019_META, encoding="utf-8") as fh:
        want = json.load(fh)["reextracted_sha256"]

    rows = load_manifest()
    cols = list(rows[0]) + NEW_COLS
    removed = [r for r in rows if r["clip"] == REMOVED]
    if len(removed) != 1 or removed[0]["raga_label"] != "Mohanam":
        stop("removed clip not unique or not Mohanam")
    rows = [r for r in rows if r["clip"] != REMOVED]
    if len(rows) != 69 or dict(Counter(r["raga_label"] for r in rows)) != EXPECT_69:
        stop("L-056: population is not the pre-registered 69")
    if sum(r["clip"] in FIVE for r in rows) != 5:
        stop("L-056: the five Thodi clips do not match the manifest names")

    plan, params = [], Counter()
    for r in rows:
        if r["clip"] in FIVE:
            src = find_one(REEXTRACT_RUN, r["clip"], r"(\.vocal)?")
            if sha256(src) != want[r["clip"]]:
                stop("sha256 mismatch for %s" % r["clip"])
            r["label_note"] = ("re-extracted with the production stability gate on 2026-12-20 "
                               "(replaces the ungated v1.3.2 feature, BUG-019)")
        else:
            src = stored_feature(r["clip"])
        if r["clip"] == NANNU:
            with zipfile.ZipFile(args.saraga_zip) as z:
                h, n = hashlib.sha256(), 0
                with z.open(r["source_entry"]) as fh:
                    for blk in iter(lambda: fh.read(1 << 22), b""):
                        h.update(blk)
                        n += len(blk)
            r.update(seed_file="", seed_size=n, seed_sha256=h.hexdigest(),
                     label_note="source is the archive entry in source_entry; size and SHA-256 "
                                "are of that entry; no copy is kept in seed_carnatic")
        d = np.load(src, allow_pickle=True)
        if str(d["raga"]) != r["raga_label"]:
            stop("raga in feature file differs from manifest for %s" % r["clip"])
        for k in PARAMS:
            r[k] = str(d[k])
        params[tuple(r[k] for k in PARAMS)] += 1
        r["feature_file"] = os.path.basename(src)
        r["feature_sha256"] = sha256(src)
        r["extractor"] = "extract_pitch_batch_v12.py"
        plan.append((src, r))
    if len(params) != 1:
        stop("gating parameters are not uniform: %s" % dict(params))
    if len({r["feature_file"] for r in rows}) != 69:
        stop("duplicate feature file names")

    os.makedirs(OUT_FEAT)
    for src, r in plan:
        dst = os.path.join(OUT_FEAT, r["feature_file"])
        shutil.copy2(src, dst)
        if sha256(dst) != r["feature_sha256"]:
            stop("copy differs for %s" % r["clip"])
    with open(OUT_MANIFEST, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    if fingerprint(FEAT) != fp0 or sha256(MANIFEST) != man0:
        stop("frozen cache or manifest changed during the build")
    print("built %d features in %s" % (len(os.listdir(OUT_FEAT)), OUT_FEAT))
    print("gating parameters (uniform) %s: %s" % (PARAMS, dict(params)))
    print("manifest_next sha256 (LF): %s" % sha256(OUT_MANIFEST))
    print("features_v12 and manifest.csv unchanged: True")


if __name__ == "__main__":
    main()
