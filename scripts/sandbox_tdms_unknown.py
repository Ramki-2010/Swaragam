"""
UNKNOWN rule for the melody-surface method: T from the 69 clips, applied to others.  Rule: docs/research/TONIC/BETTER_SCORES.md section 4.

    python scripts/sandbox_tdms_unknown.py           69 clips and the 62 external recordings
    python scripts/sandbox_tdms_unknown.py new       the new concert recordings, after sandbox_saraga_av_test.py score
"""
import json
import os
import sys
import time

import numpy as np

import sandbox_better_scores as X
import sandbox_tonic_common as T
from sandbox_tonic_test import _git_commit, _versions, stop


def both(s, true, raga, S, skip=-1):
    """((first, distance) with the clip's raga present, the same with it removed)."""
    d = X.distances(s, S)
    if skip >= 0:
        d[skip] = np.inf
    a, e = int(d.argmin()), np.where(raga == true, np.inf, d)
    return (raga[a], float(d[a])), (raga[int(e.argmin())], float(e.min()))


def threshold(pairs):
    """Equal-error distance: share withheld with the raga present = share named with it removed."""
    here, gone = np.array([p[0][1] for p in pairs]), np.array([p[1][1] for p in pairs])
    v = np.unique(np.r_[here, gone])
    mid = (v[1:] + v[:-1]) / 2
    return float(min(mid, key=lambda t: (abs((here > t).mean() - (gone <= t).mean()), t)))


def table(pairs, truth, t):
    out = [sum(p[0][1] <= t and p[0][0] == g for p, g in zip(pairs, truth)), sum(p[0][1] <= t and p[0][0] != g for p, g in zip(pairs, truth))]
    gone = {g: "%d/%d" % (sum(p[1][1] <= t for p, h in zip(pairs, truth) if h == g), truth.count(g)) for g in sorted(set(truth))}
    return dict(correct_wrong_UNKNOWN=out + [len(pairs) - sum(out)], named_with_raga_removed=sum(p[1][1] <= t for p in pairs), of=len(pairs), removed_per_raga=gone)


def main():
    raga, _, S = X.dataset()
    sq = lambda i: (S[i] ** 2).reshape(X.BINS, X.BINS)
    own = [both(sq(i), raga[i], raga, S, i) for i in range(len(raga))]
    t = threshold(own)
    res = {"T": t, "69 clips (T set here)": table(own, raga.tolist(), t)}
    if "new" in sys.argv[1:]:
        import sandbox_saraga_av_test as A
        if not any(os.path.exists(os.path.join(T.RESULTS, x, "result.json")) for x in os.listdir(T.RESULTS) if "saraga_av_test" in x):
            stop("score the new recordings first")
        P, truth = [], []
        for r in A.rows_of(A.TABLE):
            if r["settled"] == "True" and float(r["match"]) < A.SAME:
                if int(r["kept"]) < 200 or float(r["ratio"]) < .05:
                    print("refused, as in the test:", r["clip"])
                    continue
                with np.load(os.path.join(A.CACHE, r["clip"] + ".npz")) as z:
                    P.append(both(X.surface(z["f0"], z["voiced_flag"], float(r["sa"])), r["raga"], raga, S))
                truth.append(r["raga"])
        res["new concert recordings"] = table(P, truth, t)
    else:
        E = X.external()
        res["62 external"] = table([both(s, g, raga, S) for g, _, s in E], [g for g, _, _ in E], t)
    for k, v in res.items():
        print(k, v)
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_tdms_unknown"))
    os.makedirs(d)
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(result=res, commit=_git_commit(), versions=_versions()), fh, indent=1, default=str)
    print("artifacts:", d)


if __name__ == "__main__":
    main()
