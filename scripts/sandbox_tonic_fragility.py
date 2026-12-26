"""
Why tiny Sa changes flip outcomes (v1.4.0).  Rules: docs/research/TONIC/FRAGILITY_TEST.md.
Diagnosis only.  Writes one timestamped folder under "Tonic results/" (gitignored).
"""
import concurrent.futures as cf
import json
import os
import time

import numpy as np

import sandbox_tonic_common as T
from build_dataset_v140 import OUT_FEAT, OUT_MANIFEST, rows_of
from sandbox_tonic_test import (DYAD_WEIGHT, EPS, PCD_WEIGHT, _git_commit, _versions, compute_features, decide,
                                feature_fingerprint, git_porcelain, idf_var_weights, line, loo, sha256, stop)

DELTAS, DRAWS, WORKERS, NB = (1, 3, 9), 200, 8, 72
W = 1200 / NB
CONDS = {"C0": ("hist", 1, 1, 1), "C1": ("hist", 1, 0, 1), "C2": ("hist", 0, 1, 1),
         "C3": ("hist", 1, 1, 0), "C4": ("spread", 1, 1, 1), "C5": ("spread", 1, 0, 1)}
KEYS = ("pcd", "up", "down")


def spread_pcd(cents):
    """Histogram with every frame spread evenly over its own 10-cent step (circular)."""
    a = np.mod(cents - 5, 1200)
    b = np.minimum((a // W).astype(int), NB - 1)
    over = np.clip(a + 10 - (b + 1) * W, 0, 10) / 10
    h = np.bincount(b, 1 - over, NB) + np.bincount((b + 1) % NB, over, NB)
    return h / (h.sum() + EPS)


def shifted(job):
    """Features of one clip for a list of Sa shifts (cents)."""
    cents, shifts = job
    out = []
    for s in shifts:
        c = np.mod(cents - s, 1200)
        p, u, d = compute_features(c)
        out.append((p, spread_pcd(c), np.concatenate([u.ravel(), d.ravel()])))
    return [np.array(x) for x in zip(*out)]


def score(P, G, raga, names, weights=None):
    """Leave-one-out scores (clip x raga); G is the clip x clip dyad similarity."""
    S, used = np.zeros((len(P), len(names))), []
    for i in range(len(P)):
        m, dy = {}, np.zeros(len(names))
        for k, r in enumerate(names):
            j = raga == r
            j = j & (np.arange(len(P)) != i)
            m[r], dy[k] = {"pcd": P[j].mean(0)}, G[i, j].mean()
        w = idf_var_weights(m) if weights is None else weights[i]
        used.append(w)
        x = P[i] * w
        x = x / (x.sum() + EPS)
        for k, r in enumerate(names):
            y = m[r]["pcd"] * w
            S[i, k] = PCD_WEIGHT * (x @ (y / (y.sum() + EPS))) + DYAD_WEIGHT * dy[k]
    return S, used


def judge(S, raga, names):
    out = []
    for s, t in zip(S, raga):
        m, _, _, o = decide(dict(zip(names, s)), t)
        out.append((o, names[int(np.argmax(s))], m))
    return out


def draw(job):
    """All conditions for one draw: (outcomes, top ragas, margins) each."""
    H, Q, D, base, raga, names = job
    G1 = 0.5 * (D @ D.T).astype(float)
    res = {}
    for c, (kind, p, d, w) in CONDS.items():
        P = (H if kind == "hist" else Q) if p else base["H"]
        S, _ = score(P, G1 if d else base["G"], raga, names, None if w else base["w"])
        res[c] = judge(S, raga, names)
    return res


def main():
    t0 = time.time()
    if git_porcelain():
        stop("working tree not clean")
    fp, cl, cents = feature_fingerprint(), [], []
    for r in rows_of(OUT_MANIFEST):
        p = os.path.join(OUT_FEAT, r["feature_file"])
        if sha256(p) != r["feature_sha256"]:
            stop("feature file changed: " + r["clip"])
        d = np.load(p)
        cl.append(dict(clip=r["clip"], raga=r["raga_label"], src=r["source_group"], f0=d["f0"],
                       voiced=d["voiced_flag"], sa=float(d["sa_hz"])))
        cents.append(d["cents_gated"])
    raga, names, n = np.array([c["raga"] for c in cl]), sorted({c["raga"] for c in cl}), len(cl)

    rng = np.random.default_rng(0)
    unit = rng.uniform(-1, 1, (DRAWS, n))
    shifts = np.vstack([np.zeros((1, n))] + [unit * d for d in DELTAS])        # row 0 = unshifted
    with cf.ProcessPoolExecutor(WORKERS) as ex:
        def features(rows):
            f = list(ex.map(shifted, [(cents[i], shifts[rows, i]) for i in range(n)]))
            return [np.array([x[k] for x in f]) for k in range(3)]             # clip x row x ...
        row = 1 + 2 * DRAWS                                                    # first +/-9 cent draw
        H, Q, D = features([0, row])
        G0 = 0.5 * (D[:, 0] @ D[:, 0].T).astype(float)
        base = dict(H=H[:, 0], G=G0)
        S0, base["w"] = score(H[:, 0], G0, raga, names)
        ref = {"hist": judge(S0, raga, names), "spread": judge(score(Q[:, 0], G0, raga, names)[0], raga, names)}

        std = loo(cl, [dict(zip(KEYS, compute_features(c))) for c in cents])
        x = line(std)
        if x["cwu"] != (32, 8, 29) or x["first"] != 48:
            stop("unshifted C0 is not 32/8/29 with 48 first")
        if any(a["outcome"] != b[0] or a["argmax"] != b[1] or abs(a["margin"] - b[2]) > 1e-9
               for a, b in zip(std, ref["hist"])):
            stop("fast scorer differs from the standard one")
        for i, c in enumerate(cl):
            k, y = T.gate_repaired(c["f0"], c["sa"] * 2 ** (shifts[row, i] / 1200), c["voiced"])
            if not np.allclose(compute_features(y[k])[0], H[i, 1], atol=1e-3):
                stop("recomputed gate differs under a shift: " + c["clip"])
        print("controls passed: 32/8/29, 48 first; fast scorer and gate checks agree")

        res = []
        for k in range(1, len(shifts), 50):                                    # batches limit memory
            H, Q, D = features(list(range(k, min(k + 50, len(shifts)))))
            res += ex.map(draw, [(H[:, j], Q[:, j], D[:, j], base, raga, names) for j in range(H.shape[1])])

    pct = lambda v: "%5.1f (%2.0f-%2.0f)" % (np.mean(v), *np.percentile(v, [5, 95]))
    out = {}
    for c, (kind, *_) in CONDS.items():
        b = ref[kind]
        cnt = lambda z: [sum(a[0] == o for a in z) for o in ("correct", "wrong", "unknown")] + \
            [sum(a[1] == t for a, t in zip(z, raga))]
        m0 = np.array([a[2] for a in b])
        print("\n%s  unshifted c/w/U %d/%d/%d first %d, median margin %.5f" % (c, *cnt(b), np.median(m0)))
        for j, dl in enumerate(DELTAS):
            rr = [r[c] for r in res[j * DRAWS:(j + 1) * DRAWS]]
            flip = [sum(a[0] != q[0] for a, q in zip(z, b)) for z in rr]
            top = [sum(a[1] != q[1] for a, q in zip(z, b)) for z in rr]
            k = np.array([cnt(z) for z in rr])
            dm = float(np.median([[abs(a[2] - q) for a, q in zip(z, m0)] for z in rr]))
            print("  +/-%d cents: outcome changes %s | top raga changes %s | c %d-%d w %d-%d U %d-%d first %d-%d | "
                  "median margin change %.5f" % (dl, pct(flip), pct(top), *np.array(
                      [np.percentile(k[:, q], [5, 95]) for q in range(4)]).ravel(), dm))
            out["%s_%d" % (c, dl)] = dict(outcome=flip, top=top, counts=k.tolist(), median_margin_change=dm)
        out[c + "_base"] = dict(counts=cnt(b), margins=m0.tolist())
    flips = np.array([[a[0] != q[0] for a, q in zip(r["C0"], ref["hist"])] for r in res[:DRAWS]]).mean(0)
    print("\nC0 at +/-1 cent: clips that never change %d, change in over 10%% of draws %d, over 40%% %d" % (
        (flips == 0).sum(), (flips > .1).sum(), (flips > .4).sum()))
    if feature_fingerprint() != fp:
        stop("frozen cache changed")
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_fragility"))
    os.makedirs(d)
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(result=out, per_clip_change_rate_1c=dict(zip([c["clip"] for c in cl], flips.tolist())),
                       commit=_git_commit(), script_sha256=sha256(os.path.abspath(__file__)), versions=_versions(),
                       draws=DRAWS, seed=0), fh, indent=1, default=str)
    print("artifacts: %s  (%.0f s)" % (d, time.time() - t0))


if __name__ == "__main__":
    main()
