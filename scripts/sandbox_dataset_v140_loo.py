"""
Leave-one-out score of dataset version v1.4.0 (69 clips), run once.

Rules: docs/research/TONIC/CORRECTED_VERSION_DRAFT.md, "Build and scoring rules".  No pass mark.
Loads features only through docs/benchmark/manifest_v140.csv, whose SHA-256 is pinned below.
Control: features_next must give 25/12/32 in the same run.  v1.3.2 stays canonical.
"""
import csv
import hashlib
import json
import os
import time

import numpy as np

import sandbox_tonic_common as T
from build_dataset_v140 import OUT_FEAT, OUT_MANIFEST, rows_of
from feature_constants import FEATURE_VERSION_V140
from sandbox_tonic_test import (_git_commit, _versions, compute_features, feature_fingerprint,
                                git_porcelain, line, loo, loo_songs, sha256, stop)

MANIFEST_SHA256_LF = "14932a5558d5aab16931f9ca2cca06862f0b01e1bdad4c9e5b85bc58735213b7"
KEYS = ("pcd", "up", "down")


def main():
    if git_porcelain():
        stop("working tree not clean")
    fp = feature_fingerprint()
    with open(OUT_MANIFEST, "rb") as fh:
        if hashlib.sha256(fh.read().replace(b"\r\n", b"\n")).hexdigest() != MANIFEST_SHA256_LF:
            stop("manifest_v140.csv does not match the pinned SHA-256")
    man = rows_of(OUT_MANIFEST)
    if len(man) != 69 or set(os.listdir(OUT_FEAT)) != {r["feature_file"] for r in man}:
        stop("folder and manifest differ, or not 69 clips")
    clips, feats = [], []
    for r in man:
        p = os.path.join(OUT_FEAT, r["feature_file"])
        d = np.load(p)
        if sha256(p) != r["feature_sha256"] or str(d["feature_version"]) != FEATURE_VERSION_V140 \
                or str(d["raga"]) != r["raga_label"]:
            stop("integrity check failed: " + r["clip"])
        clips.append(dict(clip=r["clip"], raga=r["raga_label"], src=r["source_group"]))
        feats.append(dict(zip(KEYS, compute_features(d["cents_gated"]))))

    old = T.load_clips()
    old_rows = loo(old, [dict(zip(KEYS, compute_features(c["cents_gated"]))) for c in old])
    if line(old_rows)["cwu"] != (25, 12, 32):
        stop("control is not 25/12/32")
    base = {r["fname"]: r for r in old_rows}

    rows, held = loo(clips, feats), loo_songs(clips, feats)
    a, b = line(rows), line(held)
    if feature_fingerprint() != fp:
        stop("frozen cache changed")
    ok = lambda r: r["argmax"] == r["true"]
    gained = [r["fname"] for r in rows if ok(r) and not ok(base[r["fname"]])]
    lost = [r["fname"] for r in rows if not ok(r) and ok(base[r["fname"]])]
    c, w, u = a["cwu"]
    print("control passed: 25/12/32")
    print("v1.4.0  n=69  correct/wrong/UNKNOWN %d/%d/%d  decided %d/%d = %.1f%%  right raga first %d" % (
        c, w, u, c, c + w, 100 * c / (c + w), a["first"]))
    print("same song held out: %d/%d/%d, right raga first %d" % (*b["cwu"], b["first"]))
    print("right raga first against the 69-clip version: gained %d, lost %d" % (len(gained), len(lost)))
    for r, x in a["per"].items():
        print("  %-17s n=%2d  %d/%d/%d  first %d" % (r, x["n"], *x["cwu"], x["first"]))

    out = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_v140_loo"))
    os.makedirs(out)
    with open(os.path.join(out, "per_clip.csv"), "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["clip", "true", "pred", "outcome", "margin", "first", "first_song_out", "outcome_song_out"])
        for r, h in zip(rows, held):
            wr.writerow([r["fname"], r["true"], r["pred"], r["outcome"], "%.8g" % r["margin"], r["argmax"],
                         h["argmax"], h["outcome"]])
    with open(os.path.join(out, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(loo=a, songs=b, gained=gained, lost=lost, commit=_git_commit(),
                       script_sha256=sha256(os.path.abspath(__file__)), manifest_sha256_lf=MANIFEST_SHA256_LF,
                       versions=_versions()), fh, indent=1, default=str)
    print("artifacts: " + out)


if __name__ == "__main__":
    main()
