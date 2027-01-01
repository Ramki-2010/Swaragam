"""
Withhold a name when the clip is further from the winning raga than all its own clips.  Rule: docs/research/TONIC/UNKNOWN_RAGA.md.
"""
import json
import os
import subprocess
import time

import numpy as np

import recognize_raga_v12 as R
import sandbox_tonic_common as T
import v150_models as V
from sandbox_tonic_test import _git_commit, _versions, stop
from sandbox_v150_robustness import answer, score


def dist(x, M, j, w):
    """(A, B) distance of clip x = (pcd, up, down) from model j of M."""
    n = lambda p: p * w / ((p * w).sum() + R.EPS)
    k = lambda a, b: R.PCD_WEIGHT * n(a[0]) @ n(b[0]) + R.DYAD_WEIGHT * .5 * (a[1] @ b[1] + a[2] @ b[2])
    m = [f[j] for f in M]
    return k(x, x) - 2 * k(x, m) + k(m, m), -np.log(np.sqrt(x[0] * m[0]).sum())


def main():
    from sandbox_external_common import entries, gated, our_mbids
    mine = ["docs/research/TONIC/UNKNOWN_RAGA.md", "scripts/sandbox_v150_typicality.py"]
    g = lambda *a: subprocess.run(["git", "-C", T.ROOT, *a], capture_output=True, text=True).stdout.splitlines()
    if [x for x in g("status", "--porcelain", "--", *mine) if x] or len(g("ls-files", "--", *mine)) != 2:
        stop("rule or script not committed")
    data = V.clips()
    raga = np.array([r for r, _ in data])
    names = sorted(set(raga))
    F = [np.array(v) for v in zip(*(V.features(c) for _, c in data))]

    def judge(x, true, labels, out=-1):
        """(outcome, withheld by A, withheld by B); clip `out` is in no model and no comparison."""
        use = np.arange(len(raga)) != out
        M = [np.array([f[use & (raga == q)].mean(0) for q in labels]) for f in F]
        what, first = answer(score(x, M), labels, true)
        if what == "unknown":
            return what, False, False
        j, w = labels.index(first), R.compute_pcd_weights({i: dict(pcd=p) for i, p in enumerate(M[0])})
        d, own = dist(x, M, j, w), []
        for i in np.flatnonzero(use & (raga == first)):
            O = [m.copy() for m in M]
            for f, m in zip(F, O):
                m[j] = f[use & (raga == first) & (np.arange(len(raga)) != i)].mean(0)
            own.append(dist([f[i] for f in F], O, j, w))
        return (what, *(bool(a > b) for a, b in zip(d, np.max(own, 0))))

    ours = our_mbids()
    E = [e for e in entries() if e["mbid"] not in ours]
    sets = {"69 clips": [([f[i] for f in F], raga[i], i) for i in range(len(raga))],
            "62 external": [(V.features(gated(e)["cents"]), e["raga"], -1) for e in E]}
    res = {}
    for name, X in sets.items():
        here = [judge(x, t, names, i) for x, t, i in X]
        gone = [judge(x, t, [q for q in names if q != t], i) for x, t, i in X]
        c = [sum(a[0] == k for a in here) for k in ("correct", "wrong", "unknown")]
        if c != dict(zip(sets, ([33, 4, 32], [22, 3, 37])))[name]:
            stop("control failed on %s: %s" % (name, c))
        for k, arm in ((1, "A score space"), (2, "B Bhattacharyya")):
            r = dict(correct_lost="%d of %d" % (sum(a[0] == "correct" and a[k] for a in here), c[0]),
                     wrong_removed="%d of %d" % (sum(a[0] == "wrong" and a[k] for a in here), c[1]),
                     absent_removed="%d of %d" % (sum(a[0] == "wrong" and a[k] for a in gone), sum(a[0] == "wrong" for a in gone)))
            r["absent_left_per_raga"] = {q: sum(a[0] == "wrong" and not a[k] for a, (_, t, _) in zip(gone, X) if t == q) for q in names}
            res[name + ", " + arm] = r
            print("%-12s %-16s correct names lost %s; wrong names removed %s; raga removed: wrong names removed %s, left %s" % (
                name, arm, r["correct_lost"], r["wrong_removed"], r["absent_removed"], r["absent_left_per_raga"]))
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_typicality"))
    os.makedirs(d)
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(result=res, commit=_git_commit(), versions=_versions()), fh, indent=1, default=str)
    print("artifacts:", d)


if __name__ == "__main__":
    main()
