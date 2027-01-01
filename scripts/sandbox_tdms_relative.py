"""
UNKNOWN rule from the ratio of the two best ragas' distances.  Rule: docs/research/TONIC/BETTER_SCORES.md section 9.
"""
import json
import os
import time

import numpy as np

import sandbox_better_scores as X
import sandbox_saraga_av_test as A
import sandbox_tonic_common as T
import v150_models as V
from build_dataset_v140 import OUT_FEAT, OUT_MANIFEST, rows_of
from sandbox_tdms_unknown import both, table, threshold
from sandbox_tonic_test import _git_commit, _versions, stop


def ratio(s, true, raga, S, skip=-1):
    """((first, nearest / nearest of the second raga) with the clip's raga present, the same with it removed)."""
    d = X.distances(s, S)
    if skip >= 0:
        d[skip] = np.inf
    near = sorted((float(d[raga == g].min()), str(g)) for g in set(raga.tolist()))
    gone = [x for x in near if x[1] != true]
    return tuple((v[0][1], v[0][0] / v[1][0]) for v in (near, gone))


def main():
    raga, F, S = X.dataset()
    n, own = len(raga), []
    for r in rows_of(OUT_MANIFEST):
        with np.load(os.path.join(OUT_FEAT, r["feature_file"])) as d:
            own.append((d["f0"], d["voiced_flag"].astype(bool), float(d["sa_hz"])))
    sets = {}
    for sec in (None, 120, 60, 30):
        k = None if sec is None else 1 + int(sec * 22050) // 512
        sets["69, %s" % ("full (cut-offs set here)" if sec is None else "%d s" % sec)] = [(raga[i], X.surface(f[:k], v[:k], sa), i) for i, (f, v, sa) in enumerate(own)]
    sets["62 external (seen)"] = [(g, s, -1) for g, _, s in X.external()]
    new, v150 = [], 0
    for r in A.rows_of(A.TABLE):
        with np.load(os.path.join(A.CACHE, r["clip"] + ".npz")) as z:
            f, v, sa = z["f0"], z["voiced_flag"].astype(bool), float(r["sa"])
        new.append((r["raga"], X.surface(f, v, sa), -1))
        keep, c = T.gate_repaired(f, sa, v)
        M = {g: V.average(list(zip(*(x[raga == g] for x in F)))) for g in set(raga.tolist()) - {r["raga"]}}
        v150 += V.score(c[keep], M)["tier"] != "UNKNOWN"
    sets["25 new (seen)"] = new
    res, cut = {"v1.5.0, 25 new, named with raga removed": int(v150)}, {}
    for what, Q in sets.items():
        for rule, fn in (("T", both), ("R", ratio)):
            P = [fn(s, g, raga, S, i) for g, s, i in Q]
            cut.setdefault(rule, threshold(P))
            res[what + ", " + rule] = t = table(P, [str(g) for g, _, _ in Q], cut[rule])
            print("%-32s %s %.4f  correct/wrong/UNKNOWN %-14s named with raga removed %d of %d  %s" % (
                what, rule, cut[rule], t["correct_wrong_UNKNOWN"], t["named_with_raga_removed"], t["of"], t["removed_per_raga"] if rule == "R" else ""))
        if what.startswith("69, full") and res[what + ", T"]["correct_wrong_UNKNOWN"] != [55, 2, 12]:
            stop("control failed")
    print("v1.5.0 on the 25 with the raga removed: named", v150)
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_tdms_relative"))
    os.makedirs(d)
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(result=res, cut=cut, commit=_git_commit(), versions=_versions()), fh, indent=1, default=str)
    print("artifacts:", d)


if __name__ == "__main__":
    main()
