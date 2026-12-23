"""
DATASET-NEXT: what does removing Brochevarevarura do to the other 69 clips?
==========================================================================

Design: docs/research/DATASET-NEXT/PRE_REGISTRATION.md sections 3-6 and 12.
Authorised by the researcher in session on 2026-12-23 as a test to run BEFORE
any seed file, manifest or feature directory is created or changed.

IN MEMORY ONLY.  Nothing is written except a new timestamped run directory.

ARMS (exhaustive LOO; canonical score and thresholds imported, none changed)
    A0  70 clips, stored features            control: 25/14/31, Bhairavi 1/6/4
    A1  70 clips, five Thodi clips re-gated  control: 25/13/32 (BUG-019)
    A2  69 clips, Brochevarevarura removed
    A3  69 clips, both changes

REFERENCE SCALE (fixed before the run; descriptive, not a threshold)
    Remove each of the 70 clips in turn from A0 and count, among the remaining
    69, how many change outcome or predicted raga, and the net change in
    correct and wrong.  This shows whether the removal in A2 is unusual
    compared with removing any other single clip.

No pass mark.  The removal was decided on the label, not on accuracy, and the
result must not be used to reverse or justify it (CLAUDE.md 5, 19).
"""

import os
import csv
import json
import time
import hashlib
from collections import Counter

import numpy as np

from sandbox_q003_phase1d_normalized_dyads import (
    build_processed, git_porcelain, feature_fingerprint, tally, compute_features,
    raw_dyads, smooth, FEAT_DIR,
)
from sandbox_q003_bhairavi_pcd_diagnostic import RESULTS_ROOT, _versions, _git_commit
from sandbox_q003_phase1f_scalefree_pcd import fold_pass, stop
from sandbox_bug019_ungated_thodi import (
    FIVE, REEXTRACT_RUN, clip_of, find_one, sha256, score_arm,
)

REMOVED = "Brochevarevarura.vocal"
BUG019_META = os.path.join(RESULTS_ROOT, "run_20261220_234344_bug019", "run_metadata.json")
EXPECT_69 = dict(Abhogi=7, Bhairavi=11, Kalyani=14, Mohanam=9, Saveri=8,
                 Shankarabharanam=9, Thodi=11)
OUT_ROOT = os.path.join(os.path.dirname(FEAT_DIR), "dataset_next")


def cwu(t):
    return (t["c"], t["w"], t["u"])


def run_arm(clips):
    folds, _ = fold_pass(clips)
    rows = score_arm(folds)
    st, tot = tally(rows)
    return rows, st, tot


def compare(base, new):
    """Paired over clips present in both arms."""
    b, n = {r["fname"]: r for r in base}, {r["fname"]: r for r in new}
    common = [f for f in b if f in n]
    changed = [(f, b[f], n[f]) for f in common
               if b[f]["outcome"] != n[f]["outcome"] or b[f]["pred"] != n[f]["pred"]]
    cb, cn = Counter(b[f]["outcome"] for f in common), Counter(n[f]["outcome"] for f in common)
    return dict(n=len(common), changed=changed,
                base=tuple(cb[k] for k in ("correct", "wrong", "unknown")),
                new=tuple(cn[k] for k in ("correct", "wrong", "unknown")),
                argmax_base=sum(b[f]["argmax"] == b[f]["true"] for f in common),
                argmax_new=sum(n[f]["argmax"] == n[f]["true"] for f in common))


def main():
    t0 = time.time()
    if git_porcelain():
        stop(1, "working tree not clean before run")
    fp0, n_feat = feature_fingerprint()
    script_sha = sha256(os.path.abspath(__file__))
    print("commit %s | script sha256 %s | cache %d files" %
          (_git_commit(), script_sha[:16], n_feat))

    a0, bad = build_processed()
    if bad or len(a0) != 70:
        stop(5, "population %d, replication failures %s" % (len(a0), bad[:3]))

    # ---- C2 swap, verified against stored arrays and BUG-019 hashes --------
    with open(BUG019_META, encoding="utf-8") as fh:
        want = json.load(fh)["reextracted_sha256"]
    a1 = [dict(c) for c in a0]
    for clip in FIVE:
        idx = [i for i, c in enumerate(a0) if clip_of(c["fname"]) == clip]
        if len(idx) != 1 or a0[idx[0]]["raga"] != "Thodi":
            stop(5, "bad match for %r" % clip)
        i = idx[0]
        path = find_one(REEXTRACT_RUN, clip, r"(\.vocal)?")
        if sha256(path) != want[clip]:
            stop(4, "sha256 mismatch for %s" % clip)
        old = np.load(os.path.join(FEAT_DIR, a0[i]["fname"]), allow_pickle=True)
        new = np.load(path, allow_pickle=True)
        for k in ("f0", "voiced_flag", "sa_hz"):
            if np.asarray(old[k]).tobytes() != np.asarray(new[k]).tobytes():
                stop(4, "%s differs for %s" % (k, clip))
        if float(new["gating_ratio"]) < 0.05 or len(new["cents_gated"]) < 200:
            stop(5, "%s fails the canonical load filters" % clip)
        pcd, up, down = compute_features(new["cents_gated"])
        ru, rd = raw_dyads(new["cents_gated"])
        if not (np.allclose(smooth(ru), up) and np.allclose(smooth(rd), down)):
            stop(5, "raw-count replication failed for %s" % clip)
        a1[i] = dict(fname=a0[i]["fname"], raga="Thodi", pcd=pcd, up=up, down=down)
    if sum(x["pcd"] is not y["pcd"] for x, y in zip(a0, a1)) != 5:
        stop(5, "not exactly five swapped")

    # ---- C1 removal ----------------------------------------------------------
    gone = [c for c in a0 if clip_of(c["fname"]) == REMOVED]
    if len(gone) != 1 or gone[0]["raga"] != "Mohanam":
        stop(5, "removed clip not unique or not Mohanam")
    a2 = [c for c in a0 if clip_of(c["fname"]) != REMOVED]
    a3 = [c for c in a1 if clip_of(c["fname"]) != REMOVED]
    for a in (a2, a3):
        if len(a) != 69 or dict(Counter(c["raga"] for c in a)) != EXPECT_69:
            stop(5, "69-clip population check failed")

    res = {k: run_arm(v) for k, v in (("A0", a0), ("A1", a1), ("A2", a2), ("A3", a3))}
    if cwu(res["A0"][2]) != (25, 14, 31) or cwu(res["A0"][1]["Bhairavi"]) != (1, 6, 4):
        stop(2, "A0 control failed: %s" % (cwu(res["A0"][2]),))
    if cwu(res["A1"][2]) != (25, 13, 32):
        stop(2, "A1 control failed: %s" % (cwu(res["A1"][2]),))
    print("controls passed: A0 25/14/31 (Bhairavi 1/6/4), A1 25/13/32")

    print("\nARMS (correct/wrong/UNKNOWN)")
    for k, (rows, st, tot) in res.items():
        dec = tot["c"] + tot["w"]
        print("  %s n=%d  %d/%d/%d  decided %d/%d = %.1f%%  argmax-correct %d" %
              (k, len(rows), *cwu(tot), tot["c"], dec, 100.0 * tot["c"] / dec,
               sum(r["argmax"] == r["true"] for r in rows)))
    print("\nPER RAGA")
    for r in sorted(EXPECT_69):
        print("  %-18s %s" % (r, "  ".join("%s %d/%d/%d" % (k, *cwu(res[k][1][r]))
                                           for k in res)))

    own = [r for r in res["A0"][0] if clip_of(r["fname"]) == REMOVED][0]
    print("\nremoved clip in A0: %s, argmax %s, margin %.5f" %
          (own["outcome"], own["argmax"], own["margin"]))

    pairs = {}
    print("\nPAIRED ON THE 69 COMMON CLIPS")
    rest = lambda rows: [r for r in rows if clip_of(r["fname"]) != REMOVED]  # noqa: E731
    for a, b in (("A0", "A1"), ("A0", "A2"), ("A0", "A3"), ("A1", "A3")):
        p = compare(rest(res[a][0]), res[b][0])
        pairs["%s_vs_%s" % (b, a)] = p
        print("  %s vs %s (n=%d): %d/%d/%d -> %d/%d/%d; argmax %d -> %d; changed %d" %
              (b, a, p["n"], *p["base"], *p["new"], p["argmax_base"], p["argmax_new"],
               len(p["changed"])))
        for f, o, n in p["changed"]:
            print("      %-46s true=%-16s %s/%s -> %s/%s (%.5f -> %.5f)" %
                  (clip_of(f)[:46], o["true"], o["outcome"], o["pred"], n["outcome"],
                   n["pred"], o["margin"], n["margin"]))

    # ---- reference: remove each clip in turn -------------------------------
    ref = []
    for i, c in enumerate(a0):
        rows, _, _ = run_arm(a0[:i] + a0[i + 1:])
        p = compare(res["A0"][0], rows)
        if p["n"] != 69:
            stop(5, "reference pairing n=%d" % p["n"])
        ref.append(dict(clip=clip_of(c["fname"]), raga=c["raga"], changed=len(p["changed"]),
                        d_correct=p["new"][0] - p["base"][0],
                        d_wrong=p["new"][1] - p["base"][1],
                        d_unknown=p["new"][2] - p["base"][2],
                        d_argmax=p["argmax_new"] - p["argmax_base"]))
    me = [r for r in ref if r["clip"] == REMOVED][0]
    print("\nREFERENCE: remove any one of the 70 clips (effect on the other 69)")
    for k in ("changed", "d_correct", "d_wrong", "d_unknown", "d_argmax"):
        v = [r[k] for r in ref]
        print("  %-10s this clip %+d | all 70: min %+d median %+.1f max %+d | histogram %s" %
              (k, me[k], min(v), float(np.median(v)), max(v), dict(sorted(Counter(v).items()))))
    print("  clips whose removal changes at least as many others: %d of 70 (incl. itself)" %
          sum(r["changed"] >= me["changed"] for r in ref))
    print("  Mohanam only: %s" % [(r["clip"][:24], r["changed"], r["d_correct"], r["d_wrong"])
                                  for r in ref if r["raga"] == "Mohanam"])

    if feature_fingerprint()[0] != fp0:
        stop(3, "feature cache changed during the run")
    print("\nfeature cache unchanged: True")

    run_dir = os.path.join(OUT_ROOT, "run_%s_removal_test" % time.strftime("%Y%m%d_%H%M%S"))
    os.makedirs(run_dir, exist_ok=False)
    with open(os.path.join(run_dir, "per_clip_by_arm.csv"), "w", newline="",
              encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["arm", "fname", "true", "pred", "outcome", "tier", "margin", "argmax"])
        for k, (rows, _, _) in res.items():
            for x in rows:
                w.writerow([k, x["fname"], x["true"], x["pred"], x["outcome"], x["tier"],
                            "%.8g" % x["margin"], x["argmax"]])
    with open(os.path.join(run_dir, "reference_remove_one.csv"), "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(ref[0]))
        w.writeheader()
        w.writerows(ref)
    with open(os.path.join(run_dir, "measurements.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(totals={k: v[2] for k, v in res.items()},
                       per_raga={k: v[1] for k, v in res.items()},
                       paired={k: dict(p, changed=[clip_of(c[0]) for c in p["changed"]])
                               for k, p in pairs.items()}), fh, indent=2, default=str)
    with open(os.path.join(run_dir, "run_metadata.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(commit=_git_commit(), script_sha256=script_sha,
                       feature_fingerprint=fp0, versions=_versions(),
                       manifest_sha256=hashlib.sha256(open(os.path.join(
                           os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           "docs", "benchmark", "manifest.csv"), "rb").read()).hexdigest(),
                       elapsed_s=time.time() - t0), fh, indent=2, default=str)
    print("artifacts: %s\nelapsed %.1fs" % (run_dir, time.time() - t0))


if __name__ == "__main__":
    main()
