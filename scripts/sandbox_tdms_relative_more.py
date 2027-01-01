"""
The ratio UNKNOWN rule with a wrong Sa and with the 93-clip library.  Rule: docs/research/TONIC/BETTER_SCORES.md section 10.
"""
import json
import os
import time

import numpy as np

import sandbox_better_scores as X
import sandbox_saraga_av_test as A
import sandbox_tonic_common as T
from build_dataset_v140 import OUT_MANIFEST, rows_of
from build_dataset_v160 import clips
from sandbox_better_steadiness import raw
from sandbox_tdms_relative import ratio
from sandbox_tonic_test import _git_commit, _versions, stop
from sandbox_v150_robustness import GROUPS
from sandbox_v160_growth import OLD_SONG


def main():
    raga, _, S = X.dataset()
    with open(os.path.join(T.RESULTS, "run_20270101_190239_tdms_relative", "result.json"), encoding="utf-8") as fh:
        R = json.load(fh)["cut"]["R"]
    own, ext = raw()
    res = {}

    def count(Q, lib_raga, lib, skip):
        """correct, wrong, UNKNOWN, named with raga removed; skip(i) = rows of the library left out."""
        out = np.zeros(4)
        for i, (g, s) in enumerate(Q):
            use = np.setdiff1d(np.arange(len(lib)), skip(i))
            (first, v), (_, gone) = ratio(s, g, lib_raga[use], lib[use])
            out += [v <= R and first == g, v <= R and first != g, v > R, gone <= R]
        return out

    for what, Q, secs, skip in (("69", own, (30, 60, None), lambda i: [i]), ("62", ext, (None,), lambda i: [])):
        for sec in secs:
            k = None if sec is None else 1 + int(sec * 22050) // 512
            for c in (0, 10, 20, 30):
                m = np.mean([count([(g, X.surface(f[:k], v[:k], sa * 2 ** (s / 1200))) for g, _, f, v, sa in Q], raga, S, skip) for s in ((c, -c) if c else (0,))], 0)
                res["%s, %s s, %d cents" % (what, sec or "full", c)] = m.tolist()
                print("%s  %-4s %2d cents   correct %4.1f  wrong %4.1f  UNKNOWN %4.1f   named with raga removed %4.1f" % (what, sec or "full", c, *m), flush=True)
    if res["69, full s, 0 cents"] != [47, 1, 21, 21] or res["62, full s, 0 cents"] != [48, 1, 13, 16]:
        stop("control failed")
    table, group = {r["clip"]: r for r in rows_of(A.TABLE)}, {r["clip"]: r["song_group"] for r in rows_of(GROUPS)}
    more, more_raga, song = [], [], []
    for r, _ in clips():
        if r["source_group"] == "saraga_av":
            t = table[r["clip"]]
            with np.load(os.path.join(A.CACHE, r["clip"] + ".npz")) as z:
                more.append(np.sqrt(X.surface(z["f0"], z["voiced_flag"].astype(bool), float(t["sa"]))).ravel())
            more_raga.append(r["raga_label"])
            song.append(OLD_SONG[t["title"]] if (t["raga"], t["title"]) in A.REPEATED else t["title"])
    names = [r["clip"] for r in rows_of(OUT_MANIFEST)]
    lib, lib_raga = np.concatenate([S, np.array(more)]), np.array(raga.tolist() + more_raga)
    same = lambda i: [i] + [len(S) + j for j, s in enumerate(song) if s == group[names[i]]]
    for what, Q, skip in (("69", own, same), ("62", ext, lambda i: [])):
        m = count([(g, X.surface(f, v, sa)) for g, _, f, v, sa in Q], lib_raga, lib, skip)
        res[what + ", library of %d" % len(lib)] = m.tolist()
        print("%s  library of %d: correct %d  wrong %d  UNKNOWN %d   named with raga removed %d" % (what, len(lib), *m))
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_tdms_relative_more"))
    os.makedirs(d)
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(result=res, R=R, commit=_git_commit(), versions=_versions()), fh, indent=1, default=str)
    print("artifacts:", d)


if __name__ == "__main__":
    main()
