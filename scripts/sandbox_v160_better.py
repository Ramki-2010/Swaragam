"""
BC and TDMS with the 69 clips alone and with the candidate v1.6.0.  Rules: docs/research/TONIC/DATASET_V160_DRAFT.md section 4.
"""
import json
import os
import time

import numpy as np

import sandbox_better_scores as X
import sandbox_tonic_common as T
import v150_models as V
from build_dataset_v140 import rows_of
from build_dataset_v160 import clips
from sandbox_saraga_av_test import CACHE, REPEATED, TABLE
from sandbox_tonic_test import _git_commit, _versions, stop
from sandbox_v150_robustness import GROUPS
from sandbox_v160_growth import OLD_SONG


def main():
    raga, F, S = X.dataset()
    n, names = len(raga), sorted(set(raga.tolist()))
    new = [(r, c) for r, c in clips() if r["source_group"] == "saraga_av"]
    table, group = {r["clip"]: r for r in rows_of(TABLE)}, [r["song_group"] for r in rows_of(GROUPS)]
    ours = [r["clip"] for r, _ in clips() if r["source_group"] != "saraga_av"]
    if [r["clip"] for r in rows_of(GROUPS)] != ours:
        group = [{r["clip"]: r["song_group"] for r in rows_of(GROUPS)}[c] for c in ours]
    surf, song = [], []
    for r, _ in new:
        t = table[r["clip"]]
        with np.load(os.path.join(CACHE, r["clip"] + ".npz")) as z:
            surf.append(np.sqrt(X.surface(z["f0"], z["voiced_flag" if "voiced_flag" in z else "voiced"].astype(bool), float(t["sa"]))).ravel())
        song.append(OLD_SONG[t["title"]] if (t["raga"], t["title"]) in REPEATED else t["title"])
    raga2 = np.array(raga.tolist() + [r["raga_label"] for r, _ in new])
    G = [np.array(v) for v in zip(*(V.features(c) for _, c in new))]
    F2, S2 = [np.concatenate(p) for p in zip(F, G)], np.concatenate([S, np.array(surf)])
    song, res = np.array(["-"] * n + song), {}
    for what, Q, want in (("69 clips", [(raga[i], [f[i] for f in F], S[i].reshape(X.BINS, X.BINS) ** 2, i) for i in range(n)], [48, 61, 64]),
                          ("62 external", [(*x, -1) for x in X.external()], [46, 59, 58])):
        a = [X.firsts(x, s, raga, F, S, np.arange(n) != i, names) for _, x, s, i in Q]
        b = [X.firsts(x, s, raga2, F2, S2, (np.arange(len(raga2)) != i) & ((i < 0) | (song != (group[i] if i >= 0 else ""))), names) for _, x, s, i in Q]
        for k, w in zip(a[0], want):
            ra, rb = ([h[k][0] == t for h, (t, *_) in zip(z, Q)] for z in (a, b))
            if sum(ra) != w:
                stop("control failed: %s %s %d" % (what, k, sum(ra)))
            res[what + " " + k] = [sum(ra), sum(rb), *X.sign_test(rb, ra)]
            per = {g: [sum(r for r, (t, *_) in zip(z, Q) if t == g) for z in (ra, rb)] for g in names}
            print("%-12s %-7s right first: 69 alone %d, with new %d; gained %d, lost %d, p %.3f  %s" % (what, k, *res[what + " " + k], per))
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_v160_better"))
    os.makedirs(d)
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(result=res, commit=_git_commit(), versions=_versions()), fh, indent=1, default=str)
    print("artifacts:", d)


if __name__ == "__main__":
    main()
