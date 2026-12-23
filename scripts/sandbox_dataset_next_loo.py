"""
Leave-one-out baseline of the BUILT next dataset version (69 clips).

Design: docs/research/DATASET-NEXT/PRE_REGISTRATION.md sections 5-8.
Loads features only through docs/benchmark/manifest_next.csv, whose SHA-256 is
pinned below, and checks every feature file's SHA-256.

Controls: A0 (stored 70 clips) must give 25/14/31 and Bhairavi 1/6/4 in this
same run; the built version must give the same outcome and prediction for every
clip as arm A3 of the in-memory test (run_20261223_134923_removal_test).
v1.3.2 stays canonical; this script changes nothing.
"""
import os
import csv
import json
import time
import hashlib
from collections import Counter

import numpy as np

from sandbox_q003_phase1d_normalized_dyads import (
    git_porcelain, feature_fingerprint, compute_features, build_processed,
)
from sandbox_q003_bhairavi_pcd_diagnostic import _versions, _git_commit
from sandbox_q003_phase1f_scalefree_pcd import stop
from sandbox_bug019_ungated_thodi import clip_of, sha256
from sandbox_dataset_next_removal_test import OUT_ROOT, EXPECT_69, run_arm, cwu
from build_dataset_next import OUT_FEAT, OUT_MANIFEST

MANIFEST_SHA256_LF = "8bf0730424bb40ade109bc2c0683e3d23b1d13006fdb705e7fe486fff09f41e5"
A3_CSV = os.path.join(OUT_ROOT, "run_20261223_134923_removal_test", "per_clip_by_arm.csv")


def main():
    if git_porcelain():
        stop(1, "working tree not clean before run")
    fp0, _ = feature_fingerprint()
    # Hash with LF endings: git may check the CSV out with CRLF on Windows.
    raw = open(OUT_MANIFEST, "rb").read().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != MANIFEST_SHA256_LF:
        stop(6, "manifest_next.csv does not match the pinned SHA-256")
    with open(OUT_MANIFEST, newline="", encoding="utf-8") as fh:
        man = list(csv.DictReader(fh))
    if len(man) != 69 or dict(Counter(r["raga_label"] for r in man)) != EXPECT_69:
        stop(5, "manifest population is not the pre-registered 69")
    if set(os.listdir(OUT_FEAT)) != {r["feature_file"] for r in man}:
        stop(5, "feature directory and manifest list different files")

    clips, name = [], {}
    for r in sorted(man, key=lambda x: x["feature_file"]):
        p = os.path.join(OUT_FEAT, r["feature_file"])
        if sha256(p) != r["feature_sha256"]:
            stop(5, "feature sha256 mismatch: %s" % r["clip"])
        d = np.load(p, allow_pickle=True)
        if (str(d["feature_version"]) != "v1.2" or float(d["gating_ratio"]) < 0.05
                or len(d["cents_gated"]) < 200 or str(d["raga"]) != r["raga_label"]):
            stop(5, "load filters or label failed: %s" % r["clip"])
        pcd, up, down = compute_features(d["cents_gated"])
        clips.append(dict(fname=r["feature_file"], raga=r["raga_label"],
                          pcd=pcd, up=up, down=down))
        name[r["feature_file"]] = r["clip"]

    a0, bad = build_processed()
    if bad or len(a0) != 70:
        stop(5, "control population invalid")
    _, st0, tot0 = run_arm(a0)
    if cwu(tot0) != (25, 14, 31) or cwu(st0["Bhairavi"]) != (1, 6, 4):
        stop(2, "A0 control failed: %s" % (cwu(tot0),))

    rows, st, tot = run_arm(clips)
    with open(A3_CSV, newline="", encoding="utf-8") as fh:
        a3 = {clip_of(x["fname"]): x for x in csv.DictReader(fh) if x["arm"] == "A3"}
    if set(a3) != set(name.values()):
        stop(5, "clip names differ from arm A3")
    diff = [name[r["fname"]] for r in rows
            if (r["outcome"], r["pred"]) != (a3[name[r["fname"]]]["outcome"],
                                             a3[name[r["fname"]]]["pred"])]
    if diff:
        stop(2, "built version differs from in-memory A3 on %s" % diff[:5])
    dm = max(abs(r["margin"] - float(a3[name[r["fname"]]]["margin"])) for r in rows)
    if feature_fingerprint()[0] != fp0:
        stop(3, "features_v12 changed during the run")

    dec = tot["c"] + tot["w"]
    am = sum(r["argmax"] == r["true"] for r in rows)
    print("controls passed: A0 25/14/31; built version matches A3 on all 69 clips "
          "(max margin difference %.2g)" % dm)
    print("BUILT VERSION n=%d  %d/%d/%d  decided %d/%d = %.1f%%  argmax-correct %d" %
          (len(rows), *cwu(tot), tot["c"], dec, 100.0 * tot["c"] / dec, am))
    for r in sorted(EXPECT_69):
        print("  %-18s n=%2d  %d/%d/%d" % (r, EXPECT_69[r], *cwu(st[r])))
    if sum(sum(cwu(st[r])) for r in EXPECT_69) != 69:
        stop(5, "per-raga rows do not sum to 69")

    run_dir = os.path.join(OUT_ROOT, "run_%s_loo" % time.strftime("%Y%m%d_%H%M%S"))
    os.makedirs(run_dir, exist_ok=False)
    with open(os.path.join(run_dir, "per_clip.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["clip", "true", "pred", "outcome", "tier", "margin", "argmax"])
        for r in rows:
            w.writerow([name[r["fname"]], r["true"], r["pred"], r["outcome"], r["tier"],
                        "%.8g" % r["margin"], r["argmax"]])
    with open(os.path.join(run_dir, "run_metadata.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(commit=_git_commit(), script_sha256=sha256(os.path.abspath(__file__)),
                       manifest_sha256_lf=MANIFEST_SHA256_LF, features_v12_fingerprint=fp0,
                       versions=_versions(), totals=tot, per_raga=st, argmax_correct=am),
                  fh, indent=2, default=str)
    print("artifacts: %s" % run_dir)


if __name__ == "__main__":
    main()
