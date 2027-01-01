"""
Do BC and TDMS keep their first raga when Sa is a few cents off?  Rules: docs/research/TONIC/BETTER_SCORES.md section 6.
Every Sa, of the 69 clips and of the recording scored, is moved at random; same draws for all three methods.
"""
import concurrent.futures as cf
import json
import os
import time

import numpy as np

import sandbox_better_scores as X
import sandbox_tonic_common as T
import v150_models as V
from build_dataset_v140 import OUT_FEAT, OUT_MANIFEST, rows_of
from sandbox_tonic_test import _git_commit, _versions, stop

DRAWS, SEED, SIZES = 100, 0, (3, 9)
W = {}


def raw():
    """(raga, [(gated cents, f0, voiced, sa)]) of the 69 clips, then of the 62 external recordings."""
    from sandbox_external_common import HOP, entries, gated, like_ours, our_mbids, read
    own = []
    for (g, c), r in zip(V.clips(), rows_of(OUT_MANIFEST)):
        with np.load(os.path.join(OUT_FEAT, r["feature_file"])) as d:
            own.append((g, c, d["f0"], d["voiced_flag"].astype(bool), float(d["sa_hz"])))
    ours, ext = our_mbids(), []
    for e in entries():
        if e["mbid"] not in ours:
            t, hz, sa, tani = read(e)
            f0 = like_ours(t, hz, 360)
            k = np.arange(len(f0)) * HOP
            for a, b in tani:
                f0[(k >= a) & (k <= b)] = np.nan
            ext.append((e["raga"], gated(e)["cents"], f0, ~np.isnan(f0), sa))
    return own, ext


def start():
    W["own"], W["ext"] = raw()


def draw(shift):
    """First ragas of the 62 by each method, all Sa moved by `shift` cents (69 values, then 62)."""
    own, ext = W["own"], W["ext"]
    made = [(V.features(np.mod(c - s, 1200)), X.surface(f0, v, sa * 2 ** (s / 1200))) for (_, c, f0, v, sa), s in zip(own + ext, shift)]
    n = len(own)
    raga = np.array([o[0] for o in own])
    F, S = [np.array(f) for f in zip(*(m[0] for m in made[:n]))], np.array([np.sqrt(m[1]).ravel() for m in made[:n]])
    names = sorted(set(raga.tolist()))
    out = [X.firsts(f, s, raga, F, S, np.ones(n, bool), names) for f, s in made[n:]]
    return {k: [o[k][0] for o in out] for k in out[0]}


def main():
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    jobs = [np.zeros(131)] + [rng.uniform(-z, z, 131) for z in SIZES for _ in range(DRAWS)]
    with cf.ProcessPoolExecutor(8, initializer=start) as ex:
        got = list(ex.map(draw, jobs, chunksize=4))
    true = [x[0] for x in raw()[1]]
    right = lambda k, g: sum(a == b for a, b in zip(g[k], true))
    if len(true) != 62 or (right("v1.5.0", got[0]), right("BC", got[0]), right("TDMS", got[0])) != (46, 59, 58):
        stop("unshifted figures differ from the recorded 46, 59, 58")
    res = {}
    for i, z in enumerate(SIZES):
        for k in got[0]:
            part = got[1 + i * DRAWS:1 + (i + 1) * DRAWS]
            ch = [sum(a != b for a, b in zip(g[k], got[0][k])) for g in part]
            ok = [right(k, g) for g in part]
            res["+/-%d %s" % (z, k)] = dict(changes=float(np.mean(ch)), changes_5_95=np.percentile(ch, [5, 95]).tolist(),
                                            right_first=float(np.mean(ok)), right_5_95=np.percentile(ok, [5, 95]).tolist())
            print("+/-%d cents %-7s first raga changes %.1f (%.0f-%.0f) of 62; right raga first %.1f (%.0f-%.0f)" % (
                z, k, np.mean(ch), *np.percentile(ch, [5, 95]), np.mean(ok), *np.percentile(ok, [5, 95])))
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_better_steadiness"))
    os.makedirs(d)
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(result=res, commit=_git_commit(), versions=_versions()), fh, indent=1, default=str)
    print("artifacts: %s  (%.0f s)" % (d, time.time() - t0))


if __name__ == "__main__":
    main()
