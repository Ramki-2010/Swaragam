"""
Two other ways of comparing a clip with the ragas, beside the v1.5.0 score.  Nothing here is tuned; rules: docs/research/TONIC/BETTER_SCORES.md.

BC    v1.5.0 features, weights and 0.8/0.2, but the histogram part is the Bhattacharyya coefficient, sum sqrt(p q), not the dot product.
TDMS  time-delayed melody surface (Gulati et al., ISMIR 2016) with the published settings: 120 bins, 0.3 s delay, power 0.75, Gaussian
      smoothing of 2 bins, Bhattacharyya distance, nearest single clip.  Uses the whole voiced pitch track, not the gated one.

    python scripts/sandbox_better_scores.py        both on the 69 clips and the 62 external recordings
"""
import json
import os
import time
from math import comb

import numpy as np

import recognize_raga_v12 as R
import sandbox_tonic_common as T
import v150_models as V
from build_dataset_v140 import OUT_FEAT, OUT_MANIFEST, rows_of

HOP, BINS = 512 / 22050, 120
LAG = round(.3 / HOP)
_k = np.exp(-.5 * (np.minimum(np.arange(BINS), BINS - np.arange(BINS)) / 2) ** 2)
KERNEL = np.fft.rfft2(np.outer(_k, _k) / _k.sum() ** 2)


def bc_score(x, M):
    """x = (pcd, up, down); M = the same stacked per raga.  One score per raga."""
    w = R.compute_pcd_weights({i: dict(pcd=p) for i, p in enumerate(M[0])})
    a, Y = x[0] * w, M[0] * w
    a, Y = a / (a.sum() + R.EPS), Y / (Y.sum(1, keepdims=True) + R.EPS)
    return R.PCD_WEIGHT * np.sqrt(Y * a).sum(1) + R.DYAD_WEIGHT * .5 * (M[1] @ x[1] + M[2] @ x[2])


def surface(f0, voiced, sa):
    """120 x 120, sums to 1."""
    ok = voiced & ~np.isnan(f0)
    b = np.zeros(len(f0), int)
    b[ok] = np.floor(np.mod(1200 * np.log2(f0[ok] / sa), 1200) / 10 + 1e-6).astype(int) % BINS      # pitch on a bin edge goes up
    both = ok[LAG:] & ok[:-LAG]
    S = np.zeros((BINS, BINS))
    np.add.at(S, (b[LAG:][both], b[:-LAG][both]), 1)
    S = np.maximum(np.fft.irfft2(np.fft.rfft2(S ** .75) * KERNEL, (BINS, BINS)), 0)
    return S / S.sum()


def distances(x, roots):
    """Bhattacharyya distance of one surface to each clip whose sqrt(surface) is a row of roots."""
    return -np.log(np.maximum(roots @ np.sqrt(x).ravel(), 1e-300))


def ratio(s, true, raga, S, skip=-1):
    """((first, nearest / nearest of the second raga) with the clip's raga present, the same with it removed)."""
    d = distances(s, S)
    if skip >= 0:
        d[skip] = np.inf
    near = sorted((float(d[raga == g].min()), str(g)) for g in set(raga.tolist()))
    gone = [x for x in near if x[1] != true]
    return tuple((v[0][1], v[0][0] / v[1][0]) for v in (near, gone))


def dataset():
    """(raga array, v1.5.0 features, sqrt surfaces) of the 69 clips."""
    data, S = V.clips(), []
    for r in rows_of(OUT_MANIFEST):
        with np.load(os.path.join(OUT_FEAT, r["feature_file"])) as d:
            S.append(np.sqrt(surface(d["f0"], d["voiced_flag"].astype(bool), float(d["sa_hz"]))).ravel())
    return np.array([r for r, _ in data]), [np.array(v) for v in zip(*(V.features(c) for _, c in data))], np.array(S)


def firsts(x, s, raga, F, S, use, names):
    """{method: (first raga, distance or margin)} of one clip, from its features and surface."""
    from sandbox_v150_robustness import score
    M = [np.array([f[use & (raga == g)].mean(0) for g in names]) for f in F]
    out = {}
    for k, v in (("v1.5.0", score(x, M)), ("BC", bc_score(x, M))):
        o = np.argsort(-v)
        out[k] = names[o[0]], float(v[o[0]] - v[o[1]])
    ok = np.flatnonzero(use & np.isin(raga, names))
    d = distances(s, S[ok])
    out["TDMS"] = str(raga[ok[d.argmin()]]), float(d.min())
    return out


def sign_test(new, old):
    """(gained, lost, two-sided p) of two right/wrong lists."""
    g, l = sum(a and not b for a, b in zip(new, old)), sum(b and not a for a, b in zip(new, old))
    return g, l, min(1, 2 * sum(comb(g + l, j) for j in range(min(g, l) + 1)) / 2 ** (g + l))


def auc(here, gone):
    """Chance that a clip whose raga is absent has the larger value."""
    return float(np.mean([(b > a) + .5 * (b == a) for a in here for b in gone]))


def external():
    """[(raga, features, surface)] of the 62 external recordings, prepared as in UNSEEN_TEST.md."""
    from sandbox_external_common import HOP as H, entries, gated, like_ours, our_mbids, read
    ours, out = our_mbids(), []
    for e in entries():
        if e["mbid"] in ours:
            continue
        t, hz, sa, tani = read(e)
        f0 = like_ours(t, hz, 360)
        k = np.arange(len(f0)) * H
        for a, b in tani:
            f0[(k >= a) & (k <= b)] = np.nan
        out.append((e["raga"], V.features(gated(e)["cents"]), surface(f0, ~np.isnan(f0), sa)))
    return out


def main():
    from sandbox_tonic_test import _git_commit, _versions, stop
    raga, F, S = dataset()
    names, n, res = sorted(set(raga.tolist())), len(raga), {}
    sets = {"69 clips": [(raga[i], [f[i] for f in F], S[i].reshape(BINS, BINS) ** 2, i) for i in range(n)],
            "62 external": [(*x, -1) for x in external()]}
    for what, X in sets.items():
        here = [firsts(x, s, raga, F, S, np.arange(n) != i, names) for _, x, s, i in X]
        gone = [firsts(x, s, raga, F, S, np.arange(n) != i, [g for g in names if g != t]) for t, x, s, i in X]
        right = {k: [h[k][0] == t for h, (t, *_) in zip(here, X)] for k in here[0]}
        if sum(right["v1.5.0"]) != {"69 clips": 48, "62 external": 46}[what]:
            stop("control failed on " + what)
        for k in right:
            per = {g: "%d/%d" % (sum(r for r, (t, *_) in zip(right[k], X) if t == g), sum(t == g for t, *_ in X)) for g in names}
            r = dict(first=sum(right[k]), of=len(X), per_raga=per)
            if k != "v1.5.0":
                r["gained, lost, p against v1.5.0"] = sign_test(right[k], right["v1.5.0"])
            sgn = 1 if k == "TDMS" else -1                      # distance rises, margin falls, when the raga is unfamiliar
            r["AUC absent against present"] = round(auc([sgn * h[k][1] for h in here], [sgn * h[k][1] for h in gone]), 2)
            res[what + ", " + k] = r
            print("%-11s %-7s %s" % (what, k, r))
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_better_scores"))
    os.makedirs(d)
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(result=res, commit=_git_commit(), versions=_versions()), fh, indent=1, default=str)
    print("artifacts:", d)


if __name__ == "__main__":
    main()
