"""
Q-003 PHASE 1-F  --  SCALE-FREE (COSINE) PCD CHANNEL, END TO END
================================================================

Pre-registration: docs/research/Q-003/RESEARCH_PLAN.md, section "Phase 1-F"
(committed 7604e00).  Authorised by the researcher in session on 2026-12-13
("Approved, write the Phase 1-F script and run it").

DIAGNOSTIC ONLY.  ADR-005 blocks any production change.  Nothing is modified.

ARMS (exhaustive LOO over the canonical 70 clips; per fold the models and
IDF x Variance weights are rebuilt from the other 69 clips; dyad = raw)
    F0  control:   0.8 * dot(pcd_w, mw)            + 0.2 * raw_dyad
    F1  literal:   0.8 * cos(pcd_w, mw)            + 0.2 * raw_dyad
    F2  primary:   0.8 * kappa * cos(pcd_w, mw)    + 0.2 * raw_dyad
    F3  descr.:    0.8 * cos(pcd, model_pcd) (unweighted) + 0.2 * raw_dyad
    kappa = mean over the 70 folds of  std_over_ragas(dot) / std_over_ragas(cos)
    (label-free; printed before any outcome is tallied; never adjusted).
    Margin thresholds are the imported canonical values, unchanged.

STOP CONDITIONS (plan section "Stop conditions")
    1  F0 does not reproduce 25/14/31 and Bhairavi 1/6/4.
    2  Dirty tree at start, or feature-cache fingerprint changes.
    3  Any zero/non-finite norm (cosine zero-norm count must be 0).
    4  kappa non-finite or non-positive.
    5  L-056: clip count != 70, ragas != 7, an empty/non-finite raga model,
       or an empty fold list.
"""

import os
import io
import csv
import json
import time
import math
import hashlib
import contextlib
from collections import defaultdict

import numpy as np

# --- canonical constants, imported (never re-declared) -- ADR-015 -----------
from recognize_raga_v12 import N_BINS, EPS, PCD_WEIGHT, DYAD_WEIGHT

with contextlib.redirect_stdout(io.StringIO()):
    from confusion_matrix_audit import idf_var_weights

from sandbox_q003_bhairavi_pcd_diagnostic import (
    RESULTS_ROOT, TARGET, _versions, _git_commit,
)
from sandbox_q003_phase1d_normalized_dyads import (
    build_processed, git_porcelain, feature_fingerprint, decide, tally, CANON,
    MARGIN_STRICT, MIN_MARGIN_FINAL,
)

SIX_WRONG_PREFIXES = [
    "Bhairavi_clean_3", "Bhairavi_clean_5", "Nee Sari evvaramma",
    "Rithvik Raja - Chintayama Kanda",
    "Sanjay Subrahmanyan - Sri Raghuvara Sugunaal",
    "Vignesh Ishwar - Amba Kamakshi",
]
ARMS = ["F0", "F1", "F2", "F3"]


class Stop(SystemExit):
    pass


def stop(n, msg):
    raise Stop("STOP CONDITION %d: %s" % (n, msg))


def top_of(d):
    return max(d, key=lambda k: d[k])


def finite_pos(x):
    return bool(np.isfinite(x) and x > 0)


def fold_pass(processed):
    folds = []
    zero_norm = 0
    for i, held in enumerate(processed):
        train = processed[:i] + processed[i + 1:]
        by_raga = defaultdict(list)
        for c in train:
            by_raga[c["raga"]].append(c)
        models = {r: {"pcd": np.mean([c["pcd"] for c in rc], axis=0),
                      "up": np.mean([c["up"] for c in rc], axis=0),
                      "down": np.mean([c["down"] for c in rc], axis=0)}
                  for r, rc in by_raga.items()}
        for r, m in models.items():                       # L-056
            for k in ("pcd", "up", "down"):
                if m[k].size == 0 or not np.all(np.isfinite(m[k])):
                    stop(5, "empty/non-finite model %s/%s" % (r, k))
        weights = idf_var_weights(models)
        ragas = sorted(models)

        def wn(v):
            w = v * weights
            return w / (np.sum(w) + EPS)

        pcd_w = wn(held["pcd"])
        n_pw = float(np.linalg.norm(pcd_w))
        n_held = float(np.linalg.norm(held["pcd"]))
        if not (finite_pos(n_pw) and finite_pos(n_held)):
            zero_norm += 1
            stop(3, "zero/non-finite clip vector in %s" % held["fname"])
        dot, cos, ucos, raw = {}, {}, {}, {}
        for r in ragas:
            m = models[r]
            mw = wn(m["pcd"])
            n_m = float(np.linalg.norm(mw))
            n_u = float(np.linalg.norm(m["pcd"]))
            if not (finite_pos(n_m) and finite_pos(n_u)):
                zero_norm += 1
                stop(3, "zero/non-finite model vector (%s, %s)" %
                     (r, held["fname"]))
            dot[r] = float(np.dot(pcd_w, mw))
            cos[r] = dot[r] / (n_pw * n_m)
            ucos[r] = float(np.dot(held["pcd"], m["pcd"]) / (n_held * n_u))
            raw[r] = float(0.5 * (np.dot(held["up"], m["up"]) +
                                  np.dot(held["down"], m["down"])))
        for d in (dot, cos, ucos, raw):
            if not all(np.isfinite(v) for v in d.values()):
                stop(3, "non-finite similarity in %s" % held["fname"])
        folds.append(dict(fname=held["fname"], true=held["raga"], ragas=ragas,
                          dot=dot, cos=cos, ucos=ucos, raw=raw))
    return folds, zero_norm


def exact_sign_p(k_gain, k_lose):
    n = k_gain + k_lose
    if n == 0:
        return 1.0
    k = min(k_gain, k_lose)
    p = sum(math.comb(n, j) for j in range(0, k + 1)) / (2 ** n) * 2
    return min(1.0, p)


def main():
    t0 = time.time()
    ts = time.strftime("%Y%m%d_%H%M%S")
    run_dir = os.path.join(RESULTS_ROOT, "run_%s_phase1f" % ts)
    script_path = os.path.abspath(__file__)
    script_sha = hashlib.sha256(open(script_path, "rb").read()).hexdigest()

    print("=" * 74)
    print("Q-003 PHASE 1-F  --  SCALE-FREE PCD, END TO END")
    print("=" * 74)
    commit = _git_commit()
    dirty = git_porcelain()
    if dirty:
        stop(2, "working tree not clean before run: %s" % dirty[:5])
    fp0, n_feat = feature_fingerprint()
    print("commit: %s  clean tree: yes" % commit)
    print("script sha256: %s" % script_sha)
    print("feature cache: %d files, fingerprint %s" % (n_feat, fp0[:16]))
    print("constants imported: N_BINS=%s EPS=%s PCD_WEIGHT=%s DYAD_WEIGHT=%s "
          "MARGIN_STRICT=%s MIN_MARGIN_FINAL=%s" %
          (N_BINS, EPS, PCD_WEIGHT, DYAD_WEIGHT, MARGIN_STRICT,
           MIN_MARGIN_FINAL))

    processed, bad = build_processed()
    if bad:
        stop(1, "raw-count replication failed on %s" % bad[:3])
    # ---- L-056 non-empty assertions ---------------------------------------
    if len(processed) != 70:
        stop(5, "clip count %d != 70" % len(processed))
    folds, zero_norm = fold_pass(processed)
    if not folds:
        stop(5, "empty fold list")
    ragas = folds[0]["ragas"]
    if len(ragas) != 7:
        stop(5, "raga count %d != 7" % len(ragas))
    print("L-056 assertions passed: 70 clips, %d folds, 7 ragas, models "
          "non-empty and finite; cosine zero-norm count = %d" %
          (len(folds), zero_norm))

    # ---- kappa: label-free, logged before any outcome ---------------------
    ratios = []
    for f in folds:
        sd = float(np.std([f["dot"][r] for r in ragas]))
        sc = float(np.std([f["cos"][r] for r in ragas]))
        if not (finite_pos(sd) and finite_pos(sc)):
            stop(4, "non-finite/zero spread in %s" % f["fname"])
        ratios.append(sd / sc)
    kappa = float(np.mean(ratios))
    if not finite_pos(kappa):
        stop(4, "kappa = %r" % kappa)
    print("\nkappa (mean over 70 folds of std(dot)/std(cos)) = %.6g   "
          "[LOGGED BEFORE ANY OUTCOME]" % kappa)
    print("  per-fold ratio range: %.4g .. %.4g" % (min(ratios), max(ratios)))

    # ---- scoring -----------------------------------------------------------
    def pcd_term(arm, f):
        if arm == "F0":
            return f["dot"]
        if arm == "F1":
            return f["cos"]
        if arm == "F2":
            return {r: kappa * f["cos"][r] for r in ragas}
        return f["ucos"]

    rows = {a: [] for a in ARMS}
    argmax_ok = {a: 0 for a in ARMS}
    saveri_top = {a: 0 for a in ARMS}
    for f in folds:
        for a in ARMS:
            pt = pcd_term(a, f)
            scores = {r: PCD_WEIGHT * pt[r] + DYAD_WEIGHT * f["raw"][r]
                      for r in ragas}
            margin, tier, pred, outcome = decide(scores, f["true"])
            tp = top_of(scores)
            argmax_ok[a] += int(tp == f["true"])
            saveri_top[a] += int(tp == "Saveri")
            rows[a].append(dict(fname=f["fname"], true=f["true"], arm=a,
                                margin=margin, tier=tier, pred=pred,
                                outcome=outcome, argmax=tp))
    stats = {a: tally(rows[a]) for a in ARMS}

    # ---- stop 1: F0 reproduces the canonical baseline ---------------------
    st0, tot0 = stats["F0"]
    b0 = st0[TARGET]
    ok = (tot0["c"], tot0["w"], tot0["u"]) == (
        CANON["correct"], CANON["wrong"], CANON["unknown"])
    ok &= (b0["c"], b0["w"], b0["u"]) == (
        CANON["bhairavi"]["c"], CANON["bhairavi"]["w"], CANON["bhairavi"]["u"])
    print("\n--- STOP 1: F0 vs CANONICAL BASELINE ---")
    print("  F0 total %d/%d/%d (want 25/14/31)   Bhairavi %d/%d/%d (want 1/6/4)"
          % (tot0["c"], tot0["w"], tot0["u"], b0["c"], b0["w"], b0["u"]))
    if not ok:
        stop(1, "F0 does not reproduce the canonical baseline")

    # ---- report ------------------------------------------------------------
    print("\n" + "=" * 74)
    print("RESULTS (correct / wrong / UNKNOWN; argmax top-1 correct; Saveri top)")
    print("=" * 74)
    for a in ARMS:
        _, tot = stats[a]
        print("  %s  %2d / %2d / %2d   argmax-correct %2d/70   Saveri-top %2d" %
              (a, tot["c"], tot["w"], tot["u"], argmax_ok[a], saveri_top[a]))
    print("\n  per raga (correct/wrong/UNKNOWN of n):")
    print("  %-18s %s" % ("raga", "   ".join("%-9s" % a for a in ARMS)))
    for r in ragas:
        cells = []
        for a in ARMS:
            s = stats[a][0][r]
            cells.append("%d/%d/%d" % (s["c"], s["w"], s["u"]))
        print("  %-18s %s   (n=%d)" % (
            r, "   ".join("%-9s" % c for c in cells), stats["F0"][0][r]["t"]))

    # ---- paired table vs F0 ------------------------------------------------
    byname = {a: {x["fname"]: x for x in rows[a]} for a in ARMS}
    paired = {}
    for a in ARMS[1:]:
        p = dict(gain=0, lose=0, w2u=0, c2u=0, u2w=0, u2c=0, c2w=0, w2c=0,
                 lose_by_raga=defaultdict(int))
        for f in folds:
            o0 = byname["F0"][f["fname"]]["outcome"]
            o1 = byname[a][f["fname"]]["outcome"]
            if o0 != "correct" and o1 == "correct":
                p["gain"] += 1
            if o0 == "correct" and o1 != "correct":
                p["lose"] += 1
                p["lose_by_raga"][f["true"]] += 1
            key = {("wrong", "unknown"): "w2u", ("correct", "unknown"): "c2u",
                   ("unknown", "wrong"): "u2w", ("unknown", "correct"): "u2c",
                   ("correct", "wrong"): "c2w", ("wrong", "correct"): "w2c"
                   }.get((o0, o1))
            if key:
                p[key] += 1
        p["p_sign"] = exact_sign_p(p["gain"], p["lose"])
        paired[a] = p
    print("\n--- PAIRED vs F0 (clips) ---")
    for a in ARMS[1:]:
        p = paired[a]
        print("  %s: gained-correct %d, lost-correct %d (net %+d); "
              "wrong->UNK %d, correct->UNK %d, UNK->wrong %d, UNK->correct %d, "
              "correct->wrong %d, wrong->correct %d; exact sign p=%.3f "
              "(reported, not the verdict)" %
              (a, p["gain"], p["lose"], p["gain"] - p["lose"], p["w2u"],
               p["c2u"], p["u2w"], p["u2c"], p["c2w"], p["w2c"], p["p_sign"]))
        if p["lose_by_raga"]:
            print("      lost-correct by raga: %s" % dict(p["lose_by_raga"]))

    # ---- six Bhairavi wrongs (mechanism check, not a verdict input) -------
    print("\n--- SIX BHAIRAVI WRONGS (post-hoc-selected set; not a verdict input) ---")
    for pref in SIX_WRONG_PREFIXES:
        fn = [f["fname"] for f in folds if f["fname"].startswith(pref)][0]
        print("  %-48s %s" % (pref, "  ".join(
            "%s:%s" % (a, byname[a][fn]["outcome"][:1].upper() + "/" +
                       byname[a][fn]["pred"][:6]) for a in ARMS)))

    # ---- verdict on F2 vs F0 (rule fixed in the plan) ---------------------
    p2 = paired["F2"]
    net = p2["gain"] - p2["lose"]
    wrong2 = stats["F2"][1]["w"]
    max_lose = max(p2["lose_by_raga"].values()) if p2["lose_by_raga"] else 0
    cond_wrong = wrong2 <= stats["F0"][1]["w"]
    cond_raga = max_lose <= 1
    if net <= 0:
        verdict = "Refuted"
    elif net >= 3 and cond_wrong and cond_raga:
        verdict = "Supported"
    else:
        verdict = "Inconclusive"
    print("\n--- VERDICT (F2 vs F0, rule fixed in plan 7604e00) ---")
    print("  net correct %+d; F2 wrong %d (F0 %d) -> wrong<=F0: %s; max "
          "lost-correct in one raga %d -> <=1: %s" %
          (net, wrong2, stats["F0"][1]["w"], cond_wrong, max_lose, cond_raga))
    print("  VERDICT: %s   (diagnostic only; ADR-005 blocks promotion)" % verdict)

    # ---- guards after the run ---------------------------------------------
    fp1, _ = feature_fingerprint()
    if fp1 != fp0:
        stop(2, "feature cache changed during the run")
    print("\nfeature cache unchanged: %s" % (fp1 == fp0))

    # ---- artifacts ---------------------------------------------------------
    os.makedirs(run_dir, exist_ok=False)
    with open(os.path.join(run_dir, "per_clip_by_arm.csv"), "w",
              newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["fname", "true", "arm", "pred", "outcome", "tier",
                    "margin", "argmax"])
        for a in ARMS:
            for x in rows[a]:
                w.writerow([x["fname"], x["true"], a, x["pred"], x["outcome"],
                            x["tier"], "%.8g" % x["margin"], x["argmax"]])
    meas = dict(
        kappa=kappa, kappa_ratio_min=min(ratios), kappa_ratio_max=max(ratios),
        totals={a: stats[a][1] for a in ARMS}, argmax_correct=argmax_ok,
        saveri_top=saveri_top, zero_norm=zero_norm, verdict=verdict,
        paired={a: {k: (dict(v) if isinstance(v, defaultdict) else v)
                    for k, v in paired[a].items()} for a in ARMS[1:]},
        per_raga={a: stats[a][0] for a in ARMS})
    with open(os.path.join(run_dir, "phase1f_measurements.json"), "w",
              encoding="utf-8") as fh:
        json.dump(meas, fh, indent=2, sort_keys=True)
    meta = dict(commit=commit, script_sha256=script_sha,
                feature_cache_files=n_feat, feature_fingerprint=fp0,
                versions=_versions(), plan_commit="7604e00",
                constants=dict(N_BINS=N_BINS, EPS=EPS, PCD_WEIGHT=PCD_WEIGHT,
                               DYAD_WEIGHT=DYAD_WEIGHT,
                               MARGIN_STRICT=MARGIN_STRICT,
                               MIN_MARGIN_FINAL=MIN_MARGIN_FINAL),
                elapsed_s=time.time() - t0)
    with open(os.path.join(run_dir, "run_metadata.json"), "w",
              encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2, sort_keys=True)
    print("artifacts: %s" % run_dir)
    print("Diagnostic only. ADR-005 blocks any production change. Report and stop.")
    print("elapsed: %.2fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
