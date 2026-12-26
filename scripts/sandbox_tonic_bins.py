"""
Histograms that fit the pitch tracker's 10-cent steps: are results steadier?
Rules: docs/research/TONIC/BINS_TEST.md.  In memory; writes one folder under "Tonic results/".
"""
import concurrent.futures as cf
import json
import os
import time

import numpy as np

import sandbox_tonic_common as T
from build_dataset_v140 import OUT_FEAT, OUT_MANIFEST, rows_of
from sandbox_tonic_test import (DYAD_WEIGHT, EPS, PCD_WEIGHT, _git_commit, _versions, compute_features, decide,
                                feature_fingerprint, git_porcelain, sha256, stop)

DELTAS, DRAWS, WORKERS, RUN = (3, 9), 200, 8, 5
ARMS = {"B72": (72, 0, 0), "B60": (60, 0, 0), "B120": (120, 0, 0), "S72h": (72, 1, 0), "S72": (72, 1, 1)}
DATA = {}


def runs(states):
    """Index of the first frame of every run of at least RUN equal states."""
    cut = np.flatnonzero(np.diff(states)) + 1
    a = np.concatenate([[0], cut])
    return a[np.diff(np.concatenate([a, [len(states)]])) >= RUN]


def parts(c, n):
    """The two bins a 10-cent step centred on c touches, and the share in the second."""
    w = 1200 / n
    a = np.mod(c - 5, 1200)
    b = np.minimum((a // w).astype(int), n - 1)
    return b, (b + 1) % n, np.clip(a + 10 - (b + 1) * w, 0, 10) / 10


def feature(c, n, soft_hist, soft_dyads):
    hard = np.digitize(c, np.linspace(0, 1200, n + 1)) - 1
    if soft_hist:
        b, b2, o = parts(c, n)
        h = np.bincount(b, 1 - o, n) + np.bincount(b2, o, n)
    else:
        h = np.histogram(c, bins=n, range=(0, 1200))[0].astype(float)
    up, down = np.zeros((n, n)), np.zeros((n, n))
    if soft_dyads:
        s = c[runs(np.round(c, 3))]
        f, t = s[:-1], s[1:]
        (fb, fb2, fo), (tb, tb2, to) = parts(f, n), parts(t, n)
        for m, k in ((up, t > f + 1e-3), (down, t < f - 1e-3)):
            for i, wi in ((fb, 1 - fo), (fb2, fo)):
                for j, wj in ((tb, 1 - to), (tb2, to)):
                    np.add.at(m, (i[k], j[k]), (wi * wj)[k])
    else:
        x = hard[(hard >= 0) & (hard < n)]
        s = x[runs(x)]
        f, t = s[:-1], s[1:]
        np.add.at(up, (f[t > f], t[t > f]), 1)
        np.add.at(down, (f[t < f], t[t < f]), 1)
    alpha = 0.01 * (72 / n) ** 2
    up, down = up + alpha, down + alpha
    return h / (h.sum() + EPS), up / (up.sum() + EPS), down / (down.sum() + EPS)


def weights(M, n):
    """IDF x Variance weights, as idf_var_weights, for any number of bins."""
    idf = np.log(len(M) / ((M > 1 / n).sum(0) + 1)) + 1
    w = idf / (M.std(0) + EPS)
    return w / (w.sum() + EPS) * n


def evaluate(cents, raga, names, arm):
    n, sh, sd = ARMS[arm]
    P, U, D = zip(*(feature(c, n, sh, sd) for c in cents))
    P = np.array(P)
    X = np.array([np.concatenate([u.ravel(), d.ravel()]) for u, d in zip(U, D)])
    G = 0.5 * (X @ X.T)
    out = []
    for i in range(len(P)):
        js = [np.flatnonzero((raga == r) & (np.arange(len(P)) != i)) for r in names]
        M = np.array([P[j].mean(0) for j in js])
        w = weights(M, n)
        x, Y = P[i] * w, M * w
        x, Y = x / (x.sum() + EPS), Y / (Y.sum(1, keepdims=True) + EPS)
        s = PCD_WEIGHT * (Y @ x) * (n / 72) + DYAD_WEIGHT * np.array([G[i, j].mean() for j in js]) * (n / 72) ** 2
        m, _, _, o = decide(dict(zip(names, s)), raga[i])
        out.append((o, names[int(np.argmax(s))], m))
    return out


def init(data):
    DATA.update(data)


def one(job):
    which, shift = job
    c = [np.mod(x - s, 1200) for x, s in zip(DATA[which], shift)]
    return {a: evaluate(c, DATA["raga"], DATA["names"], a) for a in ARMS}


def main():
    t0 = time.time()
    if git_porcelain():
        stop("working tree not clean")
    fp, new, old, raga = feature_fingerprint(), [], [], []
    stored = {c["clip"]: c for c in T.load_clips()}
    for r in rows_of(OUT_MANIFEST):
        p = os.path.join(OUT_FEAT, r["feature_file"])
        if sha256(p) != r["feature_sha256"]:
            stop("feature file changed: " + r["clip"])
        new.append(np.load(p)["cents_gated"])
        c = stored[r["clip"]]
        k, x = T.gate_repaired(c["f0"], c["sa"], c["voiced"])
        old.append(x[k])
        raga.append(r["raga_label"])
        if max(np.abs(a.ravel() - np.ravel(b)).max() for a, b in zip(feature(new[-1], 72, 0, 0), compute_features(new[-1]))) > 1e-15:
            stop("generic features differ from production at 72 bins: " + r["clip"])
    raga, n = np.array(raga), len(raga)
    data = dict(correct=new, old=old, raga=raga, names=sorted(set(raga)))
    unit = np.random.default_rng(0).uniform(-1, 1, (DRAWS, n))
    jobs = [(w, s) for w in ("correct", "old") for s in [np.zeros(n)] + [u * d for d in DELTAS for u in unit]]
    count = lambda z: [sum(a[0] == o for a in z) for o in ("correct", "wrong", "unknown")] + \
        [int(sum(a[1] == t for a, t in zip(z, raga)))]
    with cf.ProcessPoolExecutor(WORKERS, initializer=init, initargs=(data,)) as ex:
        first = next(ex.map(one, jobs[:1]))
        if count(first["B72"]) != [32, 8, 29, 48] or count(first["S72h"]) != [31, 5, 33, 50]:
            stop("controls failed: %s %s" % (count(first["B72"]), count(first["S72h"])))
        print("controls passed: B72 32/8/29 first 48, S72h 31/5/33 first 50, features equal at 72 bins")
        res = list(ex.map(one, jobs, chunksize=4))
    out, size = {}, 1 + len(DELTAS) * DRAWS
    for q, which in enumerate(("correct", "old")):
        block = res[q * size:(q + 1) * size]
        print("\n%s Sa" % which.upper())
        for a in ARMS:
            b = block[0][a]
            print("  %-5s unshifted %d/%d/%d first %d" % (a, *count(b)))
            out[which + "_" + a] = dict(unshifted=count(b), per_raga_first={
                r: int(sum(x[1] == r for x, t in zip(b, raga) if t == r)) for r in data["names"]})
            for j, d in enumerate(DELTAS):
                z = [r[a] for r in block[1 + j * DRAWS:1 + (j + 1) * DRAWS]]
                top = [sum(x[1] != y[1] for x, y in zip(k, b)) for k in z]
                oc = [sum(x[0] != y[0] for x, y in zip(k, b)) for k in z]
                k = np.array([count(x) for x in z])
                f = lambda v: "%.1f (%.0f-%.0f)" % (np.mean(v), *np.percentile(v, [5, 95]))
                print("     +/-%d: top raga changes %s | outcome changes %s | first %s | c %s w %s U %s" % (
                    d, f(top), f(oc), f(k[:, 3]), f(k[:, 0]), f(k[:, 1]), f(k[:, 2])))
                out[which + "_" + a]["d%d" % d] = dict(top=top, outcome=oc, counts=k.tolist())
    print("\nright raga first per raga, unshifted, correct Sa")
    for r in data["names"]:
        print("  %-17s n=%2d  %s" % (r, (raga == r).sum(), "  ".join(
            "%s=%d" % (a, out["correct_" + a]["per_raga_first"][r]) for a in ARMS)))
    if feature_fingerprint() != fp:
        stop("frozen cache changed")
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_bins"))
    os.makedirs(d)
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(result=out, commit=_git_commit(), script_sha256=sha256(os.path.abspath(__file__)),
                       versions=_versions(), draws=DRAWS, seed=0), fh, indent=1, default=str)
    print("artifacts: %s  (%.0f s)" % (d, time.time() - t0))


if __name__ == "__main__":
    main()
