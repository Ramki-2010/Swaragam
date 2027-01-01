"""
Does TDMS lean on the same song, singer or source?  Rule: docs/research/TONIC/BETTER_SCORES.md section 11.
"""
import json
import os
import time

import numpy as np

import sandbox_better_scores as X
import sandbox_tonic_common as T
from build_dataset_v140 import OUT_MANIFEST, rows_of
from sandbox_tonic_test import _git_commit, _versions, stop
from sandbox_v150_robustness import GROUPS

DRAWS, SEED = 200, 0


def main():
    raga, _, S = X.dataset()
    n, names, rng = len(raga), sorted(set(raga.tolist())), np.random.default_rng(SEED)
    with open(os.path.join(T.RESULTS, "run_20270101_190239_tdms_relative", "result.json"), encoding="utf-8") as fh:
        R = json.load(fh)["cut"]["R"]
    lab = {r["clip"]: r for r in rows_of(GROUPS)}
    rows = rows_of(OUT_MANIFEST)
    col = {k: np.array([lab[r["clip"]][k] for r in rows]) for k in ("song_group", "singer_group")}
    col["source_group"] = np.array([r["source_group"] for r in rows])
    D = np.array([X.distances((s ** 2).reshape(X.BINS, X.BINS), S) for s in S])
    np.fill_diagonal(D, np.inf)
    same = {k: (v[:, None] == v) & (v != "?") & ~np.eye(n, dtype=bool) for k, v in col.items()}
    drop = {"nothing": np.zeros((n, n), bool), "same song": same["song_group"], "same singer": same["singer_group"],
            "either": same["song_group"] | same["singer_group"], "same source": same["source_group"]}

    def count(out):
        """right first, correct, wrong, UNKNOWN."""
        near = np.array([np.where(out, np.inf, D)[:, raga == g].min(1) for g in names])
        o = np.sort(near, 0)
        first, sure = np.array(names)[near.argmin(0)] == raga, o[0] / o[1] <= R
        return [int(first.sum()), int((first & sure).sum()), int((~first & sure).sum()), int((~sure).sum())]

    res = {}
    for what, out in drop.items():
        rand = []
        for _ in range(DRAWS if out.any() else 0):
            z = np.zeros((n, n), bool)
            for i in range(n):
                for g in names:
                    js = np.flatnonzero((raga == g) & (np.arange(n) != i))
                    z[i, rng.choice(js, int(out[i, raga == g].sum()), replace=False)] = True
            rand.append(count(z))
        ctl = np.percentile(rand, [5, 50, 95], axis=0).T.tolist() if rand else None
        res[what] = dict(counts=count(out), control_5_50_95=ctl, left_out_mean=float(out.sum(1).mean()), clips_affected=int(out.any(1).sum()))
        print("%-12s right first %d, correct/wrong/UNKNOWN %d/%d/%d; clips affected %d; control right first, correct (5,50,95%%): %s" % (
            what, *res[what]["counts"], res[what]["clips_affected"], ctl and ctl[:2]))
        if what == "nothing" and res[what]["counts"] != [64, 47, 1, 21]:
            stop("control failed")
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_tdms_leakage"))
    os.makedirs(d)
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(result=res, R=R, commit=_git_commit(), versions=_versions()), fh, indent=1, default=str)
    print("artifacts:", d)


if __name__ == "__main__":
    main()
