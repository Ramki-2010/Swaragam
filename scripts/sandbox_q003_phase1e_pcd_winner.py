"""
Q-003 PHASE 1-E  --  WHY DOES THE PCD CHANNEL PICK SAVERI/THODI OVER BHAIRAVI?
=============================================================================

Pre-registration: docs/research/Q-003/RESEARCH_PLAN.md, section "Phase 1-E"
(committed 4582e76).  Authorised by the researcher in session on 2026-12-13
("Yes, all three": commit the design, write the script, run it).

DIAGNOSTIC ONLY.  ADR-005 blocks any production change.  Nothing is modified.

MEASUREMENTS (all exhaustive LOO over the canonical 70 clips; per fold the
models and IDF x Variance weights are rebuilt from the other 69 clips)
    E1  tonic-shift scan: roll the held-out PCD by s = -36..+35 bins, score
        against all 7 models at the same shift.  R_null is computed from the 25
        C1-correct clips and logged BEFORE any wrong clip's flag is computed.
    E2  weighted-cosine rank (scale-free), PCD channel only.
    E3  clip covariates (descriptive; no flag, no p-value).
    E4  nearest training clip by weighted cosine (dot reported as description).
    E5  unweighted PCD rank (no IDF x Variance), dot and cosine.
    E1b descriptive Sa calibration against tonics.yaml for 18 varnam files
        (performer taken from the filename: an inference).

Every flag is the per-clip boolean fixed in the plan.  No threshold other than
R_null (formula fixed in the plan) is introduced.  No significance test.

STOP CONDITIONS (plan section "Stop conditions")
    1  C1 does not reproduce 25/14/31, or the wrong set is not the six clips.
    2  0.8 x weighted-PCD similarity != Phase 1-D C0 score (>1e-9), or shift 0
       != the unshifted similarity exactly.
    3  Dirty tree at start, or feature-cache fingerprint / tree changes.
    4  R_null not logged before the wrong clips' E1 flags (enforced by order).
    5  Non-finite similarity or zero-norm vector in E2/E4/E5.
    6  Nothing modified.
    7  Report and stop.
"""

import os
import io
import re
import csv
import json
import time
import hashlib
import contextlib
from collections import defaultdict, Counter

import numpy as np

# --- canonical constants, imported (never re-declared) -- ADR-015 -----------
from recognize_raga_v12 import N_BINS, EPS, PCD_WEIGHT, DYAD_WEIGHT

with contextlib.redirect_stdout(io.StringIO()):
    from confusion_matrix_audit import idf_var_weights

from sandbox_q003_bhairavi_pcd_diagnostic import (
    BASE_DIR, RESULTS_ROOT, TARGET, _versions, _git_commit,
)
from sandbox_q003_phase1d_normalized_dyads import (
    build_processed, git_porcelain, feature_fingerprint, decide, tally, CANON,
    FEAT_DIR,
)

PHASE1D_RUN = os.path.join(RESULTS_ROOT, "run_20261119_182322_phase1d",
                           "per_clip_by_condition.csv")
TONICS_YAML = os.path.join(BASE_DIR, "datasets", "carnatic_varnam_1.0",
                           "Notations_Annotations", "annotations", "tonics.yaml")

SHIFTS = list(range(-N_BINS // 2, N_BINS // 2))          # -36..+35
assert len(SHIFTS) == N_BINS and SHIFTS[0] == -36 and SHIFTS[-1] == 35

SIX_WRONG_PREFIXES = [
    "Bhairavi_clean_3", "Bhairavi_clean_5", "Nee Sari evvaramma",
    "Rithvik Raja - Chintayama Kanda",
    "Sanjay Subrahmanyan - Sri Raghuvara Sugunaal",
    "Vignesh Ishwar - Amba Kamakshi",
]
LEAKAGE_POSSIBLE = ["Bhairavi_clean_3", "Bhairavi_clean_5"]   # plan, E4


class Stop(SystemExit):
    pass


def stop(n, msg):
    raise Stop("STOP CONDITION %d: %s" % (n, msg))


def starts(fname, prefixes):
    return any(fname.startswith(p) for p in prefixes)


def rank_of(d, r):
    return sorted(d, key=lambda k: d[k], reverse=True).index(r) + 1


def top_of(d):
    return max(d, key=lambda k: d[k])


# =========================================================================
# Pass 1: everything that depends on a fold.
# =========================================================================
def fold_pass(processed):
    folds = []
    for i, held in enumerate(processed):
        train = processed[:i] + processed[i + 1:]
        by_raga = defaultdict(list)
        for c in train:
            by_raga[c["raga"]].append(c)
        models = {r: {"pcd": np.mean([c["pcd"] for c in rc], axis=0),
                      "up": np.mean([c["up"] for c in rc], axis=0),
                      "down": np.mean([c["down"] for c in rc], axis=0)}
                  for r, rc in by_raga.items()}
        weights = idf_var_weights(models)
        ragas = sorted(models)

        def wn(v):
            w = v * weights
            return w / (np.sum(w) + EPS)

        pcd_w = wn(held["pcd"])
        mw = {r: wn(models[r]["pcd"]) for r in ragas}
        n_pw = float(np.linalg.norm(pcd_w))
        if not (np.isfinite(n_pw) and n_pw > 0):
            stop(5, "zero/non-finite weighted clip vector in %s" % held["fname"])

        sim0, cos0, d_raw, uw_dot, uw_cos = {}, {}, {}, {}, {}
        n_held = float(np.linalg.norm(held["pcd"]))
        for r in ragas:
            m = models[r]
            n_m = float(np.linalg.norm(mw[r]))
            n_u = float(np.linalg.norm(m["pcd"]))
            if not (np.isfinite(n_m) and n_m > 0 and np.isfinite(n_u)
                    and n_u > 0 and np.isfinite(n_held) and n_held > 0):
                stop(5, "zero/non-finite model vector (%s, %s)" %
                     (r, held["fname"]))
            sim0[r] = float(np.dot(pcd_w, mw[r]))
            cos0[r] = sim0[r] / (n_pw * n_m)
            d_raw[r] = float(0.5 * (np.dot(held["up"], m["up"]) +
                                    np.dot(held["down"], m["down"])))
            uw_dot[r] = float(np.dot(held["pcd"], m["pcd"]))
            uw_cos[r] = uw_dot[r] / (n_held * n_u)

        # E1: shift scan, scan[j, k] = sim of rolled clip to raga ragas[k]
        scan = np.empty((len(SHIFTS), len(ragas)))
        for j, s in enumerate(SHIFTS):
            pw = wn(np.roll(held["pcd"], s))
            for k, r in enumerate(ragas):
                scan[j, k] = float(np.dot(pw, mw[r]))
        j0 = SHIFTS.index(0)
        for k, r in enumerate(ragas):
            if scan[j0, k] != sim0[r]:
                stop(2, "shift 0 != unshifted similarity (%s, %s)" %
                     (held["fname"], r))
        if not np.all(np.isfinite(scan)):
            stop(5, "non-finite scan in %s" % held["fname"])

        # E4: nearest training clip, weighted cosine (dot described alongside)
        nn_cos, nn_dot = [], []
        for c in train:
            tw = wn(c["pcd"])
            nt = float(np.linalg.norm(tw))
            if not (np.isfinite(nt) and nt > 0):
                stop(5, "zero/non-finite training vector (%s)" % c["fname"])
            d = float(np.dot(pcd_w, tw))
            nn_dot.append((d, c["raga"], c["fname"]))
            nn_cos.append((d / (n_pw * nt), c["raga"], c["fname"]))
        best_cos = max(nn_cos)
        best_dot = max(nn_dot)

        folds.append(dict(fname=held["fname"], true=held["raga"], ragas=ragas,
                          sim0=sim0, cos0=cos0, d_raw=d_raw, uw_dot=uw_dot,
                          uw_cos=uw_cos, scan=scan,
                          nn_cos=(best_cos[1], best_cos[2], best_cos[0]),
                          nn_dot=(best_dot[1], best_dot[2], best_dot[0])))
    return folds


# =========================================================================
def load_phase1d_c0():
    if not os.path.isfile(PHASE1D_RUN):
        stop(2, "Phase 1-D artifact missing: %s" % PHASE1D_RUN)
    out = {}
    with open(PHASE1D_RUN, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["condition"] == "C0":
                out[row["clip"]] = {k[6:]: float(v) for k, v in row.items()
                                    if k.startswith("score_")}
    return out


def parse_tonics():
    out = {}
    with open(TONICS_YAML, encoding="utf-8") as fh:
        for line in fh:
            m = re.match(r"^\s*([A-Za-z]+)\s*:\s*([0-9.]+)\s*$", line)
            if m:
                out[m.group(1).lower()] = float(m.group(2))
    return out


def rank_biserial(a, b):
    """Positive: values in a tend to exceed values in b."""
    u = 0.0
    for x in a:
        for y in b:
            u += 1.0 if x > y else 0.5 if x == y else 0.0
    return float(2.0 * u / (len(a) * len(b)) - 1.0)


def circ_dist(s):
    return abs(s)          # SHIFTS span -36..35, so |s| is the circular distance


# =========================================================================
def main():
    t0 = time.time()
    ts = time.strftime("%Y%m%d_%H%M%S")
    run_dir = os.path.join(RESULTS_ROOT, "run_%s_phase1e" % ts)
    script_path = os.path.abspath(__file__)
    script_sha = hashlib.sha256(open(script_path, "rb").read()).hexdigest()

    print("=" * 74)
    print("Q-003 PHASE 1-E  --  PCD WINNER DIAGNOSTIC (six Bhairavi wrongs)")
    print("=" * 74)

    commit = _git_commit()
    dirty = git_porcelain()
    if dirty:
        stop(3, "working tree not clean before run (script must be committed "
                "first): %s" % dirty[:5])
    fp0, n_feat = feature_fingerprint()
    print("commit: %s  clean tree: yes" % commit)
    print("script sha256: %s" % script_sha)
    print("feature cache: %d files, fingerprint %s" % (n_feat, fp0[:16]))
    print("constants imported: N_BINS=%s EPS=%s PCD_WEIGHT=%s DYAD_WEIGHT=%s" %
          (N_BINS, EPS, PCD_WEIGHT, DYAD_WEIGHT))

    processed, bad = build_processed()
    if bad:
        stop(1, "raw-count replication failed on %s" % bad[:3])
    folds = fold_pass(processed)
    ragas = folds[0]["ragas"]
    ridx = {r: k for k, r in enumerate(ragas)}

    # ---- C1 baseline (stop 1) --------------------------------------------
    c1 = []
    for f in folds:
        scores = {r: PCD_WEIGHT * f["sim0"][r] + DYAD_WEIGHT * f["d_raw"][r]
                  for r in ragas}
        margin, tier, pred, outcome = decide(scores, f["true"])
        c1.append(dict(fname=f["fname"], true=f["true"], pred=pred,
                       outcome=outcome, margin=margin))
    st1, tot1 = tally(c1)
    b = st1[TARGET]
    print("\n--- STOP 1: C1 vs CANONICAL BASELINE ---")
    ok = (tot1["c"], tot1["w"], tot1["u"]) == (
        CANON["correct"], CANON["wrong"], CANON["unknown"])
    ok &= (b["t"], b["c"], b["w"], b["u"]) == (
        CANON["bhairavi"]["clips"], CANON["bhairavi"]["c"],
        CANON["bhairavi"]["w"], CANON["bhairavi"]["u"])
    print("  total %d/%d/%d (want 25/14/31)   Bhairavi %d/%d/%d (want 1/6/4)" %
          (tot1["c"], tot1["w"], tot1["u"], b["c"], b["w"], b["u"]))
    wrongs = [x for x in c1 if x["true"] == TARGET and x["outcome"] == "wrong"]
    matched = [x for x in wrongs if starts(x["fname"], SIX_WRONG_PREFIXES)]
    covered = {p for p in SIX_WRONG_PREFIXES
               if any(x["fname"].startswith(p) for x in wrongs)}
    ok &= (len(wrongs) == 6 and len(matched) == 6
           and covered == set(SIX_WRONG_PREFIXES))
    print("  wrong set equals the six named clips: %s" %
          (len(matched) == 6 and covered == set(SIX_WRONG_PREFIXES)))
    if not ok:
        stop(1, "C1 does not reproduce the canonical baseline / wrong set")

    # ---- stop 2: PCD-only score reproduces Phase 1-D C0 ------------------
    c0 = load_phase1d_c0()
    worst = 0.0
    for f in folds:
        ref = c0.get(f["fname"])
        if ref is None:
            stop(2, "clip missing from Phase 1-D C0 artifact: %s" % f["fname"])
        for r in ragas:
            worst = max(worst, abs(PCD_WEIGHT * f["sim0"][r] - ref[r]))
    print("\n--- STOP 2: 0.8 x weighted-PCD sim vs Phase 1-D C0 ---")
    print("  max |difference| over 70 clips x 7 ragas = %.3e (limit 1e-9); "
          "shift 0 == unshifted exactly (checked per fold)" % worst)
    if worst > 1e-9:
        stop(2, "PCD-only score does not reproduce Phase 1-D C0")

    wrong_names = {x["fname"] for x in wrongs}
    outcome_of = {x["fname"]: x["outcome"] for x in c1}

    # =====================================================================
    # E1: calibration FIRST (stop 4).  Only the 25 C1-correct clips are used.
    # =====================================================================
    print("\n" + "=" * 74)
    print("E1  TONIC-SHIFT SCAN")
    print("=" * 74)
    calib = []
    for f in folds:
        if outcome_of[f["fname"]] != "correct":
            continue
        col = f["scan"][:, ridx[f["true"]]]
        j = sorted(range(len(SHIFTS)),
                   key=lambda q: (-col[q], circ_dist(SHIFTS[q])))[0]
        calib.append((f["fname"], f["true"], SHIFTS[j]))
    r_null = max(circ_dist(s) for _, _, s in calib)
    print("  calibration: %d C1-correct clips; s* (true raga best shift) values:" %
          len(calib))
    print("    %s" % sorted(s for _, _, s in calib))
    print("  R_null = max circular |s*| = %d bins (%.0f cents)   [LOGGED BEFORE "
          "any wrong-clip flag]" % (r_null, r_null * 1200.0 / N_BINS))
    e1_testable = r_null < 36
    if not e1_testable:
        print("  DEGENERATE: R_null = 36, the E1 flag is unsatisfiable -> E1 "
              "reported 'not testable'.")

    def e1_for(f):
        t = ridx[f["true"]]
        others = [k for k in range(len(ragas)) if k != t]
        beyond, within, unshift_rank = [], [], None
        for j, s in enumerate(SHIFTS):
            row = f["scan"][j]
            first = all(row[t] > row[k] for k in others)
            if abs(s) > r_null and first:
                beyond.append(s)
            if 0 < abs(s) <= r_null and first:
                within.append(s)
        d0 = {r: f["scan"][SHIFTS.index(0), ridx[r]] for r in ragas}
        return dict(implicated=bool(beyond) and e1_testable, beyond=beyond,
                    within=within, unshifted_rank=rank_of(d0, f["true"]))

    # ---- everything below is computed after R_null was fixed -------------
    e1 = {f["fname"]: e1_for(f) for f in folds}

    # per-clip flags
    rows = []
    for f in folds:
        n = f["fname"]
        t = f["true"]
        e2_rank = rank_of(f["cos0"], t)
        e5c_rank = rank_of(f["uw_cos"], t)
        e5d_rank = rank_of(f["uw_dot"], t)
        rows.append(dict(
            clip=n, true=t, c1=outcome_of[n], pcd_dot_top=top_of(f["sim0"]),
            pcd_dot_rank=rank_of(f["sim0"], t),
            e1_implicated=e1[n]["implicated"], e1_beyond=e1[n]["beyond"],
            e1_within=e1[n]["within"], e1_unshifted_rank=e1[n]["unshifted_rank"],
            e2_cos_top=top_of(f["cos0"]), e2_cos_rank=e2_rank,
            e2_implicated=(t == TARGET and e2_rank == 1),
            e4_nn_cos=f["nn_cos"][0], e4_nn_cos_clip=f["nn_cos"][1],
            e4_nn_dot=f["nn_dot"][0],
            e4_implicated=(t == TARGET and f["nn_cos"][0] == TARGET),
            e5_uw_cos_top=top_of(f["uw_cos"]), e5_uw_cos_rank=e5c_rank,
            e5_uw_dot_rank=e5d_rank,
            e5_implicated=(t == TARGET and e5c_rank == 1)))
    by = {r["clip"]: r for r in rows}

    six = [r for r in rows if r["clip"] in wrong_names]

    print("\n  per wrong clip (shifts with Bhairavi ranking first, |s|>R_null):")
    for r in six:
        print("    %-46s unshifted rank %d  beyond %s  within-range %s -> %s" %
              (r["clip"][:46], r["e1_unshifted_rank"], r["e1_beyond"],
               r["e1_within"], "IMPLICATED" if r["e1_implicated"] else "no"))
    k1 = sum(1 for r in six if r["e1_implicated"])

    # permissivity control: non-correct, non-Bhairavi clips (true raga)
    ctrl = [r for r in rows if r["true"] != TARGET and r["c1"] != "correct"]
    ctrl_imp = sum(1 for r in ctrl if r["e1_implicated"])
    ctrl_frac = ctrl_imp / len(ctrl)
    bh_frac = k1 / 6.0
    specific = e1_testable and (bh_frac > ctrl_frac)
    print("\n  Bhairavi wrongs implicated: %d/6 (%.3f)" % (k1, bh_frac))
    print("  permissivity control (non-Bhairavi, non-correct, n=%d): "
          "%d implicated (%.3f)" % (len(ctrl), ctrl_imp, ctrl_frac))
    print("  E1 reading: %s" % (
        "NOT TESTABLE" if not e1_testable else
        "specific" if specific else "non-specific (Bhairavi fraction not "
        "strictly above control)"))
    ctrl_within = sum(1 for r in ctrl if r["e1_within"])
    print("  (recorded, never flagged: control clips whose true raga ranks "
          "first at some 0<|s|<=R_null: %d/%d; Bhairavi wrongs: %d/6)" %
          (ctrl_within, len(ctrl), sum(1 for r in six if r["e1_within"])))

    # E1b
    print("\n  E1b  descriptive Sa calibration vs tonics.yaml (performer from "
          "filename: inference)")
    tonics = parse_tonics()
    e1b = []
    for r in rows:
        m = re.search(r"carnatic-varnam-by-([a-z]+)-in-", r["clip"].lower())
        if not m or m.group(1) not in tonics:
            continue
        z = np.load(os.path.join(FEAT_DIR, r["clip"]), allow_pickle=True)
        sa = float(z["sa_hz"])
        cents = 1200.0 * np.log2(sa / tonics[m.group(1)])
        folded = float((cents + 600.0) % 1200.0 - 600.0)
        e1b.append(dict(clip=r["clip"], performer=m.group(1), sa_hz=sa,
                        yaml_hz=tonics[m.group(1)], diff_cents=folded))
    for x in e1b:
        print("    %-12s sa_hz %8.3f  yaml %8.3f  octave-folded diff %+8.1f cents" %
              (x["performer"], x["sa_hz"], x["yaml_hz"], x["diff_cents"]))
    print("    n files = %d (tonics.yaml has one value per performer; a "
          "disagreement is not evidence of extractor error)" % len(e1b))

    # =====================================================================
    # E2
    # =====================================================================
    print("\n" + "=" * 74)
    print("E2  WEIGHTED-COSINE RANK (scale-free PCD)")
    print("=" * 74)
    for r in six:
        print("    %-46s dot top %-9s cos top %-9s Bhairavi cos rank %d -> %s" %
              (r["clip"][:46], r["pcd_dot_top"], r["e2_cos_top"],
               r["e2_cos_rank"], "IMPLICATED" if r["e2_implicated"] else "no"))
    k2 = sum(1 for r in six if r["e2_implicated"])
    diff = [r for r in rows if r["e2_cos_top"] != r["pcd_dot_top"]]
    diff_true = sum(1 for r in diff if r["e2_cos_top"] == r["true"])
    print("  Bhairavi wrongs implicated: %d/6" % k2)
    print("  base rate (70 clips): cosine top differs from dot top in %d; of "
          "those, lands on true raga in %d" % (len(diff), diff_true))
    # per-raga mean weighted model L2 norm over folds
    norms = defaultdict(list)
    # recompute cheaply from the same definition used in fold_pass
    for i, held in enumerate(processed):
        train = processed[:i] + processed[i + 1:]
        by_r = defaultdict(list)
        for c in train:
            by_r[c["raga"]].append(c)
        mods = {r: {"pcd": np.mean([c["pcd"] for c in rc], axis=0),
                    "up": np.mean([c["up"] for c in rc], axis=0),
                    "down": np.mean([c["down"] for c in rc], axis=0)}
                for r, rc in by_r.items()}
        w = idf_var_weights(mods)
        for r in ragas:
            v = mods[r]["pcd"] * w
            norms[r].append(float(np.linalg.norm(v / (np.sum(v) + EPS))))
    mean_norm = {r: float(np.mean(norms[r])) for r in ragas}
    print("  mean weighted model L2 norm per raga: " +
          "  ".join("%s %.5f" % (r[:5], mean_norm[r]) for r in ragas))

    # =====================================================================
    # E3
    # =====================================================================
    print("\n" + "=" * 74)
    print("E3  CLIP COVARIATES (descriptive; no flag)")
    print("=" * 74)
    cov = {}
    for r in rows:
        if r["true"] != TARGET:
            continue
        z = np.load(os.path.join(FEAT_DIR, r["clip"]), allow_pickle=True)
        cov[r["clip"]] = dict(gated_frames=int(len(z["cents_gated"])),
                              gating_ratio=float(z["gating_ratio"]),
                              sa_hz=float(z["sa_hz"]))
    e3 = {}
    for key in ("gated_frames", "gating_ratio", "sa_hz"):
        a = [cov[n][key] for n in cov if n in wrong_names]
        o = [cov[n][key] for n in cov if n not in wrong_names]
        e3[key] = dict(wrong_median=float(np.median(a)),
                       other_median=float(np.median(o)),
                       rank_biserial=rank_biserial(a, o), n_wrong=len(a),
                       n_other=len(o))
        print("    %-13s wrong median %12.4f  other median %12.4f  "
              "rank-biserial r = %+.3f  (+ = wrong higher; n=%d vs %d)" %
              (key, e3[key]["wrong_median"], e3[key]["other_median"],
               e3[key]["rank_biserial"], len(a), len(o)))

    # =====================================================================
    # E4
    # =====================================================================
    print("\n" + "=" * 74)
    print("E4  NEAREST TRAINING CLIP (weighted cosine)")
    print("=" * 74)
    for r in six:
        leak = starts(r["clip"], LEAKAGE_POSSIBLE)
        print("    %-46s 1-NN(cos) %-9s [%s]  1-NN(dot) %-9s -> %s%s" %
              (r["clip"][:46], r["e4_nn_cos"], r["e4_nn_cos_clip"][:30],
               r["e4_nn_dot"], "IMPLICATED" if r["e4_implicated"] else "no",
               "  (leakage-possible)" if leak else ""))
    k4_all = sum(1 for r in six if r["e4_implicated"])
    six_ex = [r for r in six if not starts(r["clip"], LEAKAGE_POSSIBLE)]
    k4_ex = sum(1 for r in six_ex if r["e4_implicated"])
    nn_c = sum(1 for r in rows if r["e4_nn_cos"] == r["true"])
    nn_d = sum(1 for r in rows if r["e4_nn_dot"] == r["true"])
    cen = sum(1 for r in rows if r["pcd_dot_top"] == r["true"])
    print("  Bhairavi wrongs implicated: k_all %d/6; excluding leakage-possible "
          "%d/%d" % (k4_all, k4_ex, len(six_ex)))
    print("  base rate over 70 clips, true-raga top: 1-NN cosine %d, 1-NN dot "
          "%d, weighted-dot centroid %d (PCD channel alone, not the fused "
          "classifier)" % (nn_c, nn_d, cen))
    print("  confound: a nearest neighbour is a max over each class's clips and "
          "favours larger classes")

    # =====================================================================
    # E5
    # =====================================================================
    print("\n" + "=" * 74)
    print("E5  UNWEIGHTED PCD RANK (no IDF x Variance)")
    print("=" * 74)
    for r in six:
        print("    %-46s unweighted cos top %-9s Bhairavi cos rank %d  dot rank "
              "%d -> %s" % (r["clip"][:46], r["e5_uw_cos_top"],
                            r["e5_uw_cos_rank"], r["e5_uw_dot_rank"],
                            "IMPLICATED" if r["e5_implicated"] else "no"))
    k5 = sum(1 for r in six if r["e5_implicated"])
    chg = [r for r in rows if r["e5_uw_cos_top"] != r["pcd_dot_top"]]
    chg_true = sum(1 for r in chg if r["e5_uw_cos_top"] == r["true"])
    print("  Bhairavi wrongs implicated: %d/6" % k5)
    print("  base rate (70 clips): unweighted-cosine top differs from weighted-"
          "dot top in %d; of those, lands on true raga in %d" %
          (len(chg), chg_true))

    # =====================================================================
    # Summary (descriptive; no hypothesis accepted or rejected on k)
    # =====================================================================
    def term(k, n):
        return ("not implicated" if k == 0 else
                "consistent with being the sole mechanism" if k == n
                else "partial")
    print("\n" + "=" * 74)
    print("SUMMARY (counts, not verdicts)")
    print("=" * 74)
    print("  E1 tonic shift   : %s  [%d/6; %s]" % (
        term(k1, 6) if e1_testable else "not testable", k1,
        "specific" if specific else "non-specific / not testable"))
    print("  E2 cosine rank   : %s  [%d/6]" % (term(k2, 6), k2))
    print("  E4 nearest clip  : %s  [k_all %d/6; excl. leakage %d/%d]" % (
        term(k4_all, 6), k4_all, k4_ex, len(six_ex)))
    print("  E5 unweighted    : %s  [%d/6]" % (term(k5, 6), k5))
    print("  H_NULL (k=0 on E1, E2, E4, E5): %s" %
          (k1 == 0 and k2 == 0 and k4_all == 0 and k5 == 0))
    print("  A flag shows a hypothesis COULD account for a clip, not that it "
          "does.  Correct/wrong/unknown never pooled.  No successor phase "
          "authorised.")

    # ---- stop 3/6: nothing modified ----------------------------------------
    fp1, _ = feature_fingerprint()
    dirty_after = git_porcelain()
    if fp1 != fp0:
        stop(3, "feature cache fingerprint changed during the run")
    if dirty_after:
        stop(3, "tree changed during the run: %s" % dirty_after[:5])

    # ---- artifacts ---------------------------------------------------------
    os.makedirs(run_dir, exist_ok=True)
    flag_cols = ["clip", "true", "c1", "pcd_dot_top", "pcd_dot_rank",
                 "e1_implicated", "e1_beyond", "e1_within", "e1_unshifted_rank",
                 "e2_cos_top", "e2_cos_rank", "e2_implicated", "e4_nn_cos",
                 "e4_nn_cos_clip", "e4_nn_dot", "e4_implicated",
                 "e5_uw_cos_top", "e5_uw_cos_rank", "e5_uw_dot_rank",
                 "e5_implicated"]
    with open(os.path.join(run_dir, "per_clip_pcd_diagnostic.csv"), "w",
              newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(flag_cols + ["is_one_of_six_wrongs"])
        for r in rows:
            w.writerow([str(r[c]) if isinstance(r[c], list) else r[c]
                        for c in flag_cols] + [r["clip"] in wrong_names])
    with open(os.path.join(run_dir, "e1_shift_scan.csv"), "w", newline="",
              encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["clip", "true", "shift_bins"] + ["sim_" + r for r in ragas])
        for f in folds:
            for j, s in enumerate(SHIFTS):
                w.writerow([f["fname"], f["true"], s] +
                           ["%.12f" % v for v in f["scan"][j]])

    meas = dict(
        r_null=r_null, e1_testable=e1_testable,
        calibration=[dict(clip=a, raga=b_, s_star=c) for a, b_, c in calib],
        e1=dict(k=k1, control_n=len(ctrl), control_implicated=ctrl_imp,
                specific=bool(specific)),
        e1b=e1b,
        e2=dict(k=k2, differs_from_dot=len(diff), differs_lands_true=diff_true,
                mean_weighted_model_norm=mean_norm),
        e3=e3, e3_covariates=cov,
        e4=dict(k_all=k4_all, k_excl_leakage=k4_ex, n_excl=len(six_ex),
                base_nn_cos_correct=nn_c, base_nn_dot_correct=nn_d,
                base_centroid_dot_correct=cen),
        e5=dict(k=k5, differs_from_weighted_dot=len(chg),
                differs_lands_true=chg_true),
        h_null=bool(k1 == 0 and k2 == 0 and k4_all == 0 and k5 == 0),
        six_wrongs=[r["clip"] for r in six])
    with open(os.path.join(run_dir, "phase1e_measurements.json"), "w",
              encoding="utf-8") as fh:
        json.dump(meas, fh, indent=2, sort_keys=True, default=str)

    meta = dict(
        gate="Q-003", phase="1-E", timestamp=ts, run_dir=run_dir,
        authorisation="researcher, in session, 2026-12-13",
        pre_registration="docs/research/Q-003/RESEARCH_PLAN.md (4582e76)",
        git_commit=commit, script=script_path, script_sha256=script_sha,
        working_tree_clean_before=True, working_tree_clean_after=True,
        c1_baseline_reproduced=True, c0_reproduced_max_abs_diff=worst,
        r_null_logged_before_wrong_clip_flags=True,
        feature_cache=dict(files=n_feat, fingerprint=fp0, unchanged=(fp0 == fp1)),
        constants=dict(n_bins=N_BINS, eps=EPS, pcd_weight=PCD_WEIGHT,
                       dyad_weight=DYAD_WEIGHT,
                       source="recognize_raga_v12.py, imported"),
        shifts=[SHIFTS[0], SHIFTS[-1]], software=_versions(), seed=None,
        sampling=False, significance_tests=False,
        read_only=True, modified_production_code=False,
        modified_datasets=False, modified_feature_cache=False,
        promotion_candidate=False, adr005_blocks_promotion=True,
        elapsed_sec=round(time.time() - t0, 2))
    with open(os.path.join(run_dir, "run_metadata.json"), "w",
              encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2, sort_keys=True)

    print("\nartifacts: %s" % run_dir)
    print("Diagnostic only. ADR-005 blocks any production change. Report and stop.")
    print("elapsed: %.2fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
