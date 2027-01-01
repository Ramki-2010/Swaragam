"""
Independent recount of the development-half result of OUTSIDE_RAGAS_DRAFT.md: own reading, surface, distance and counting code.
Also, chosen after the result was seen and so only descriptive: for rules A and B, the share named if exactly 10% of R's right names may be lost.
Opens only the 17 development ragas, already opened by sandbox_outside_ragas.py dev.  Prints; writes nothing.
"""
import concurrent.futures as cf
import io
import json
import math
import os
import zipfile

import numpy as np
from scipy.ndimage import gaussian_filter

import sandbox_outside_ragas as O

FR, LAG = 512 / 22050, 13


def tdms(cents):
    """Square root of the smoothed 120 x 120 surface, from cents above Sa with NaN for no voice."""
    now, before = cents[LAG:], cents[:-LAG]
    ok = np.isfinite(now) & np.isfinite(before)
    # the pitch grid is 10 cents, so a tiny nudge decides values that sit on an edge, as the original does
    b = [np.floor((x[ok] % 1200) / 10 + 1e-6).astype(int) % 120 for x in (now, before)]
    h = np.bincount(b[0] * 120 + b[1], minlength=14400).reshape(120, 120) ** .75
    h = gaussian_filter(h, 2, mode="wrap", truncate=29)
    return np.sqrt(h / h.sum()).ravel()


def published_cents(path):
    base = path.replace("/audio/", "/features/")
    with zipfile.ZipFile(O.E.ZIP) as z:
        p = np.loadtxt(io.BytesIO(z.read(base + ".pitch")))
        sa = float(z.read(base + ".tonicFine").split()[0])
        solo = np.array(z.read(base + ".taniSegKNN").split(), float).reshape(-1, 2)
    at = np.arange(int(min(p[-1, 0], 360) / FR)) * FR
    hz = p[np.minimum(np.searchsorted(p[:, 0], at), len(p) - 1), 1]
    for a, b in solo:
        hz[(at >= a) & (at <= b)] = 0
    c1 = 440 * 2 ** ((24 - 69) / 12)
    with np.errstate(divide="ignore", invalid="ignore"):
        grid = np.where(hz > 0, np.round(120 * np.log2(hz / c1)) * 10, np.nan)
    return grid - 1200 * math.log2(sa / c1)


def job(x):
    c = published_cents(x) if isinstance(x, str) else 1200 * np.log2(np.where(x[1], x[0], np.nan) / x[2])
    return [tdms(c[:n]) for n in (1 + 30 * 22050 // 512, 1 + 60 * 22050 // 512, len(c))]


def main():
    sets, dev = O.known(), O.outside("development")
    todo = [(s, q) for s in sets for q in sets[s]] + [("dev", (*o[:2], -1, o[2])) for o in dev]
    with cf.ProcessPoolExecutor(8) as ex:
        surf = list(ex.map(job, [q[3] for _, q in todo], chunksize=4))
    taken = [t for t in O.features({"dev": [(*o[:2], -1, o[2]) for o in dev]})["dev"]]      # which takes the test refused; only this is taken from its code
    first = len(todo) - len(dev)
    lib = np.array([s[2] for s, (w, _) in zip(surf, todo) if w == "69"])
    ragas = [q[0] for w, q in todo if w == "69"]
    none = np.array([s[2] for s, (w, _) in zip(surf, todo) if w == "dev"])
    run = sorted(x for x in os.listdir(O.T.RESULTS) if x.endswith("outside_dev"))[0]
    with open(os.path.join(O.T.RESULTS, run, "result.json"), encoding="utf-8") as fh:
        rec = json.load(fh)["result"]
    for j, sec in enumerate((30, 60, 360)):
        refused = rec["TDMS, R"]["outside"][str(sec)]["refused"]
        val = {"A": [], "B": []}
        for n, ((w, q), s) in enumerate(zip(todo, surf)):
            if w == "dev" and taken[n - first][sec] is None:
                continue
            near = {}
            for i, (g, y) in enumerate(zip(ragas, lib)):
                if i != q[2]:
                    near[g] = min(near.get(g, 9), -math.log(float(y @ s[j])))
            (g1, a), (_, b) = sorted(near.items(), key=lambda x: x[1])[:2]
            away = [-math.log(float(y @ s[j])) for y, o in zip(none, dev) if o[0] != q[0] and o[1] != q[1]]
            val["A"].append((w, g1 == q[0], a / b))
            val["B"].append((w, g1 == q[0], a / min([b] + away)))
        base = sum(w != "dev" and ok and v <= O.R for w, ok, v in val["A"])
        line = "%3d s  R names %d outside takes (recorded %d, %d refused), %d right names (recorded %d)" % (
            sec, sum(w == "dev" and v <= O.R for w, _, v in val["A"]), rec["TDMS, R"]["outside"][str(sec)]["named"], refused,
            base, sum(x[0] for x in rec["TDMS, R"]["ours"][str(sec)].values()))
        for k in "AB":
            cut = rec["calibrated"][k]["cut"][str(sec)]
            right = sorted(v for w, ok, v in val[k] if w != "dev" and ok and v < 1)
            need = math.ceil(.9 * base)
            at = right[need - 1] if len(right) >= need else float("nan")
            line += "\n       %s: %d named, %d right (recorded %d, %d); with 10%% of right names lost %d of %d named" % (
                k, sum(w == "dev" and v <= cut for w, _, v in val[k]), sum(w != "dev" and ok and v <= cut for w, ok, v in val[k]),
                rec["calibrated"][k]["outside"][str(sec)]["named"], sum(x[0] for x in rec["calibrated"][k]["ours"][str(sec)].values()),
                sum(w == "dev" and v <= at for w, _, v in val[k]), len(dev) - refused)
        print(line)


if __name__ == "__main__":
    main()
