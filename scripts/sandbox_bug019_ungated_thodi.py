"""
BUG-019 DIAGNOSTIC -- how far do the five ungated Thodi clips move 25/14/31?
===========================================================================

Pre-registration: docs/research/BUG-019/PRE_REGISTRATION.md (commit c7cbcc4).
Approved by the researcher in session on 2026-12-20 ("Approve the design and
labels as-is, and have it write and run the script").

DIAGNOSTIC ONLY.  ADR-005 blocks any production change.  Nothing is modified:
the swap is in memory; pcd_results/features_v12 is only read (fingerprinted
before and after).

ARMS (exhaustive LOO, canonical fused score 0.8*dot(PCD) + 0.2*raw_dyad,
IDF x Variance rebuilt per fold, margin thresholds imported, none changed)
    D0  control: stored cache, all 70 clips
    D1  same 70, except the five clips below use the production-gated
        re-extractions produced by scripts/sandbox_q004_extraction_reproducibility.py
The outcome must NOT be used to choose a featurisation on accuracy.

STOP CONDITIONS
    1  D0 does not reproduce 25/14/31 and Bhairavi 1/6/4.
    2  Dirty tree at start, or the feature-cache fingerprint changes.
    3  Zero / non-finite norm.
    4  The re-extracted f0, voiced_flag or sa_hz is not byte-identical to the
       stored one for any of the five.
    5  L-056: not 70 clips / 7 ragas, not exactly five swapped, a swapped clip
       is not Thodi, or it fails the canonical load filters.
"""

import os
import re
import csv
import json
import time
import hashlib
import platform
from collections import Counter

import numpy as np

from recognize_raga_v12 import N_BINS, EPS, PCD_WEIGHT, DYAD_WEIGHT
from sandbox_q003_phase1d_normalized_dyads import (
    build_processed, git_porcelain, feature_fingerprint, decide, tally, CANON,
    compute_features, raw_dyads, smooth, MARGIN_STRICT, MIN_MARGIN_FINAL, FEAT_DIR,
)
from sandbox_q003_bhairavi_pcd_diagnostic import (
    RESULTS_ROOT, TARGET, _versions, _git_commit,
)
from sandbox_q003_phase1f_scalefree_pcd import fold_pass, Stop, stop

REEXTRACT_RUN = os.path.join(
    RESULTS_ROOT, "run_20261220_230018_q004_extraction_repro", "features_reextracted")
FIVE = [
    "05-Koluvamaregada-MalladiBros",
    "19b_FILLER_gajavadana_thodi_krithi-ssi-c09",
    "MS Subbulakshmi-Dasharathi Ni Runamu-Adi-Todi-Thyagaraja",
    "kamalambike",
    "nI-vantidaivamu-HydBros",
]
ARMS = ["D0", "D1"]


def clip_of(fname):
    return re.sub(r"_\d{8}_\d{6}\.npz$", "", fname)


def find_one(folder, clip, pattern_suffix):
    rx = re.compile(re.escape(clip) + pattern_suffix + r"_\d{8}_\d{6}\.npz$")
    hits = [f for f in os.listdir(folder) if rx.fullmatch(f)]
    if len(hits) != 1:
        stop(5, "expected one file for %r in %s, found %d" % (clip, folder, len(hits)))
    return os.path.join(folder, hits[0])


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 22), b""):
            h.update(blk)
    return h.hexdigest()


def score_arm(folds):
    rows = []
    for f in folds:
        scores = {r: PCD_WEIGHT * f["dot"][r] + DYAD_WEIGHT * f["raw"][r]
                  for r in f["ragas"]}
        margin, tier, pred, outcome = decide(scores, f["true"])
        rows.append(dict(fname=f["fname"], true=f["true"], margin=margin,
                         tier=tier, pred=pred, outcome=outcome,
                         argmax=max(scores, key=lambda k: scores[k])))
    return rows


def pcd_distances(a, b):
    l1 = float(np.sum(np.abs(a - b)))
    cos = float(1.0 - np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + EPS))
    return l1, cos


def main():
    t0 = time.time()
    ts = time.strftime("%Y%m%d_%H%M%S")
    run_dir = os.path.join(RESULTS_ROOT, "run_%s_bug019" % ts)
    script_sha = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()

    print("=" * 74)
    print("BUG-019 DIAGNOSTIC  --  five ungated Thodi clips, D0 vs D1")
    print("=" * 74)
    dirty = git_porcelain()
    if dirty:
        stop(2, "working tree not clean before run: %s" % dirty[:5])
    fp0, n_feat = feature_fingerprint()
    print("commit: %s  clean tree: yes" % _git_commit())
    print("script sha256: %s" % script_sha)
    print("feature cache: %d files, fingerprint %s" % (n_feat, fp0[:16]))
    print("constants imported: PCD_WEIGHT=%s DYAD_WEIGHT=%s MARGIN_STRICT=%s "
          "MIN_MARGIN_FINAL=%s" % (PCD_WEIGHT, DYAD_WEIGHT, MARGIN_STRICT,
                                   MIN_MARGIN_FINAL))
    print("python %s numpy %s | %s" % (platform.python_version(), np.__version__,
                                       platform.platform()))

    # ---- D0 population (stored cache) ------------------------------------
    d0, bad = build_processed()
    if bad:
        stop(1, "raw-count replication failed on %s" % bad[:3])
    if len(d0) != 70:                                              # L-056
        stop(5, "clip count %d != 70" % len(d0))

    # ---- D1: swap the five, in memory ------------------------------------
    d1 = [dict(c) for c in d0]
    detail, hashes = [], {}
    for clip in FIVE:
        idx = [i for i, c in enumerate(d0) if clip_of(c["fname"]) == clip]
        if len(idx) != 1:
            stop(5, "stored clip %r matched %d population entries" % (clip, len(idx)))
        i = idx[0]
        if d0[i]["raga"] != "Thodi":
            stop(5, "%r is not Thodi" % clip)
        stored = np.load(os.path.join(FEAT_DIR, d0[i]["fname"]), allow_pickle=True)
        newp = find_one(REEXTRACT_RUN, clip, r"(\.vocal)?")
        new = np.load(newp, allow_pickle=True)
        for k in ("f0", "voiced_flag", "sa_hz"):                    # stop 4
            if np.asarray(stored[k]).tobytes() != np.asarray(new[k]).tobytes():
                stop(4, "%s differs for %s" % (k, clip))
        if float(new["gating_ratio"]) < 0.05 or len(new["cents_gated"]) < 200:
            stop(5, "re-extracted %s fails the canonical load filters" % clip)
        if str(new["feature_version"]) != str(stored["feature_version"]):
            stop(5, "feature_version differs for %s" % clip)
        pcd, up, down = compute_features(new["cents_gated"])
        ru, rd = raw_dyads(new["cents_gated"])
        if not (np.allclose(smooth(ru), up) and np.allclose(smooth(rd), down)):
            stop(1, "raw-count replication failed on re-extracted %s" % clip)
        d1[i] = {"fname": d0[i]["fname"], "raga": "Thodi",
                 "pcd": pcd, "up": up, "down": down}
        l1, cosd = pcd_distances(d0[i]["pcd"], pcd)
        detail.append(dict(
            clip=clip,
            gated_frames_stored=int(len(stored["cents_gated"])),
            gated_frames_production=int(len(new["cents_gated"])),
            gating_ratio_stored=float(stored["gating_ratio"]),
            gating_ratio_production=float(new["gating_ratio"]),
            pcd72_l1=l1, pcd72_cosine_distance=cosd))
        hashes[clip] = sha256(newp)
    swapped = sum(1 for a, b in zip(d0, d1) if a["pcd"] is not b["pcd"])
    if swapped != 5:
        stop(5, "swapped %d clips, expected 5" % swapped)
    print("\nL-056 assertions passed: 70 clips, exactly 5 swapped (all Thodi), "
          "f0/voiced_flag/sa_hz byte-identical to stored for all five")

    # ---- score both arms ---------------------------------------------------
    folds0, _ = fold_pass(d0)
    folds1, _ = fold_pass(d1)
    ragas = folds0[0]["ragas"]
    if len(ragas) != 7:
        stop(5, "raga count %d != 7" % len(ragas))
    rows = {"D0": score_arm(folds0), "D1": score_arm(folds1)}
    stats = {a: tally(rows[a]) for a in ARMS}

    # ---- stop 1 ------------------------------------------------------------
    st0, tot0 = stats["D0"]
    b0 = st0[TARGET]
    ok = (tot0["c"], tot0["w"], tot0["u"]) == (CANON["correct"], CANON["wrong"],
                                               CANON["unknown"])
    ok &= (b0["c"], b0["w"], b0["u"]) == (CANON["bhairavi"]["c"],
                                          CANON["bhairavi"]["w"],
                                          CANON["bhairavi"]["u"])
    print("\n--- STOP 1: D0 vs CANONICAL BASELINE ---")
    print("  D0 total %d/%d/%d (want 25/14/31)   Bhairavi %d/%d/%d (want 1/6/4)" %
          (tot0["c"], tot0["w"], tot0["u"], b0["c"], b0["w"], b0["u"]))
    if not ok:
        stop(1, "D0 does not reproduce the canonical baseline")

    # ---- report ------------------------------------------------------------
    argmax_ok = {a: sum(r["argmax"] == r["true"] for r in rows[a]) for a in ARMS}
    print("\n" + "=" * 74)
    print("RESULTS (correct / wrong / UNKNOWN; argmax top-1 correct)")
    print("=" * 74)
    for a in ARMS:
        t = stats[a][1]
        print("  %s  %2d / %2d / %2d   argmax-correct %2d/70" %
              (a, t["c"], t["w"], t["u"], argmax_ok[a]))
    print("\n  per raga (c/w/u of n):")
    for r in ragas:
        s0, s1 = stats["D0"][0][r], stats["D1"][0][r]
        print("  %-18s D0 %d/%d/%d   D1 %d/%d/%d   (n=%d)%s" %
              (r, s0["c"], s0["w"], s0["u"], s1["c"], s1["w"], s1["u"], s0["t"],
               "   <-- changed" if (s0["c"], s0["w"], s0["u"]) != (s1["c"], s1["w"], s1["u"]) else ""))

    byname = {a: {x["fname"]: x for x in rows[a]} for a in ARMS}
    pair = Counter()
    changed = []
    for f in folds0:
        o0, o1 = byname["D0"][f["fname"]], byname["D1"][f["fname"]]
        pair[(o0["outcome"], o1["outcome"])] += 1
        if o0["outcome"] != o1["outcome"] or o0["pred"] != o1["pred"]:
            changed.append((f["fname"], f["true"], o0, o1))
    gained = pair[("wrong", "correct")] + pair[("unknown", "correct")]
    lost = pair[("correct", "wrong")] + pair[("correct", "unknown")]
    print("\n--- PAIRED D1 vs D0 (clips) ---")
    print("  gained-correct %d, lost-correct %d (net %+d)" % (gained, lost, gained - lost))
    for (a, b), n in sorted(pair.items()):
        if a != b:
            print("  %-8s -> %-8s %d" % (a, b, n))
    print("  clips whose outcome or predicted raga changes: %d" % len(changed))
    for fn, tr, o0, o1 in changed:
        print("    %-52s true=%-16s D0 %-7s/%-12s -> D1 %-7s/%s (margin %.5f -> %.5f)" %
              (clip_of(fn)[:52], tr, o0["outcome"], o0["pred"][:12], o1["outcome"],
               o1["pred"][:12], o0["margin"], o1["margin"]))

    print("\n--- THE FIVE CLIPS: stored vs production-gated ---")
    for d in detail:
        fn = [x for x in rows["D0"] if clip_of(x["fname"]) == d["clip"]][0]["fname"]
        m0, m1 = byname["D0"][fn], byname["D1"][fn]
        d["outcome_D0"], d["outcome_D1"] = m0["outcome"], m1["outcome"]
        d["pred_D0"], d["pred_D1"] = m0["pred"], m1["pred"]
        d["margin_D0"], d["margin_D1"] = m0["margin"], m1["margin"]
        print("  %-44s gated %5d -> %5d  ratio %.3f -> %.3f  PCD72 L1 %.3f cos-dist %.4f  "
              "%s/%s -> %s/%s" %
              (d["clip"][:44], d["gated_frames_stored"], d["gated_frames_production"],
               d["gating_ratio_stored"], d["gating_ratio_production"], d["pcd72_l1"],
               d["pcd72_cosine_distance"], m0["outcome"], m0["pred"][:7],
               m1["outcome"], m1["pred"][:7]))
    th0, th1 = stats["D0"][0]["Thodi"], stats["D1"][0]["Thodi"]
    print("  Thodi (11 clips): D0 %d/%d/%d  D1 %d/%d/%d" %
          (th0["c"], th0["w"], th0["u"], th1["c"], th1["w"], th1["u"]))

    # ---- label (rule fixed in the pre-registration, section 7) -------------
    t0_, t1_ = stats["D0"][1], stats["D1"][1]
    d_c, d_w = t1_["c"] - t0_["c"], t1_["w"] - t0_["w"]
    same_totals = (t0_["c"], t0_["w"], t0_["u"]) == (t1_["c"], t1_["w"], t1_["u"])
    if same_totals and not changed:
        label = "Benign"
    elif abs(d_c) >= 3 or abs(d_w) >= 3:
        label = "Material"
    else:
        label = "Indeterminate"
    print("\n--- LABEL (rule fixed in the pre-registration, section 7) ---")
    print("  change in correct %+d, wrong %+d, unknown %+d; clips changed %d" %
          (d_c, d_w, t1_["u"] - t0_["u"], len(changed)))
    print("  LABEL: %s   (a sensitivity label, NOT an accuracy verdict; "
          "ADR-005 blocks any production change)" % label)

    fp1, _ = feature_fingerprint()
    if fp1 != fp0:
        stop(2, "feature cache changed during the run")
    print("\nfeature cache unchanged: %s" % (fp1 == fp0))

    # ---- artifacts -----------------------------------------------------------
    os.makedirs(run_dir, exist_ok=False)
    with open(os.path.join(run_dir, "per_clip_by_arm.csv"), "w", newline="",
              encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["fname", "true", "arm", "pred", "outcome", "tier", "margin", "argmax"])
        for a in ARMS:
            for x in rows[a]:
                w.writerow([x["fname"], x["true"], a, x["pred"], x["outcome"],
                            x["tier"], "%.8g" % x["margin"], x["argmax"]])
    meas = dict(label=label, totals={a: stats[a][1] for a in ARMS},
                argmax_correct=argmax_ok, per_raga={a: stats[a][0] for a in ARMS},
                paired={"%s->%s" % k: v for k, v in pair.items()},
                changed=[clip_of(c[0]) for c in changed], five=detail)
    with open(os.path.join(run_dir, "bug019_measurements.json"), "w", encoding="utf-8") as fh:
        json.dump(meas, fh, indent=2, sort_keys=True, default=str)
    meta = dict(commit=_git_commit(), script_sha256=script_sha,
                preregistration_commit="c7cbcc4", feature_cache_files=n_feat,
                feature_fingerprint=fp0, reextracted_sha256=hashes,
                reextract_run=os.path.relpath(REEXTRACT_RUN, RESULTS_ROOT),
                versions=_versions(),
                constants=dict(N_BINS=N_BINS, EPS=EPS, PCD_WEIGHT=PCD_WEIGHT,
                               DYAD_WEIGHT=DYAD_WEIGHT, MARGIN_STRICT=MARGIN_STRICT,
                               MIN_MARGIN_FINAL=MIN_MARGIN_FINAL),
                elapsed_s=time.time() - t0)
    with open(os.path.join(run_dir, "run_metadata.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2, sort_keys=True)
    print("artifacts: %s" % run_dir)
    print("Diagnostic only. Report and stop.")
    print("elapsed: %.2fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
