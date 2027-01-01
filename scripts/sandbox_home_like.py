"""
Short takes and a wrong Sa, on the 69 clips: v1.5.0, BC and TDMS.  Rules: docs/research/TONIC/BETTER_SCORES.md section 6b.
"""
import json
import os
import time

import numpy as np

import sandbox_better_scores as X
import sandbox_tonic_common as T
import v150_models as V
from build_dataset_v140 import OUT_FEAT, OUT_MANIFEST, rows_of
from sandbox_tonic_test import _git_commit, _versions, stop

SECONDS, CENTS = (30, 60, 120, None), (0, 10, 20, 30)


def main():
    with open(os.path.join(T.RESULTS, "run_20270101_183758_tdms_unknown", "result.json"), encoding="utf-8") as fh:
        limit = json.load(fh)["result"]["T"]
    raga, F, S = X.dataset()
    n, names, raw, res = len(raga), sorted(set(raga.tolist())), [], {}
    for r in rows_of(OUT_MANIFEST):
        with np.load(os.path.join(OUT_FEAT, r["feature_file"])) as d:
            raw.append((d["f0"], d["voiced_flag"].astype(bool), float(d["sa_hz"])))

    def one(i, sec, cents):
        f0, v, sa = raw[i]
        k = None if sec is None else 1 + int(sec * 22050) // 512
        f0, v, sa = f0[:k], v[:k], sa * 2 ** (cents / 1200)
        keep, c = T.gate_repaired(f0, sa, v)
        ok = keep.sum() >= V.MIN_FRAMES
        out = X.firsts(V.features(c[keep]) if ok else [f[i] for f in F], X.surface(f0, v, sa), raga, F, S, np.arange(n) != i, names)
        return [ok and out["v1.5.0"][0] == raga[i], ok and out["BC"][0] == raga[i], out["TDMS"][0] == raga[i], out["TDMS"][1] > limit]

    print("right raga first of 69 (mean of sharp and flat): v1.5.0, BC, TDMS; TDMS beyond T")
    for sec in SECONDS:
        for c in CENTS:
            m = np.mean([np.sum([one(i, sec, s) for i in range(n)], 0) for s in ((c, -c) if c else (0,))], 0)
            if sec is None and c == 0 and m[:3].tolist() != [48, 61, 64]:
                stop("control failed: %s" % m)
            res["%s s, %d cents" % (sec or "full", c)] = m.tolist()
            print("  %-5s %2d cents   %5.1f %5.1f %5.1f   %5.1f" % (sec or "full", c, *m))
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_home_like"))
    os.makedirs(d)
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(result=res, commit=_git_commit(), versions=_versions()), fh, indent=1, default=str)
    print("artifacts:", d)


if __name__ == "__main__":
    main()
