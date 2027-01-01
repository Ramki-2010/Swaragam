"""
Two checks asked for by the researcher on 2027-01-02, on recordings seen before.  Nothing is adopted or changed by them.

    python scripts/sandbox_q003_saveri_bug025.py saveri    is Saveri sung with the lower ga and ni (G2, N2), i.e. with Thodi's notes?
    python scripts/sandbox_q003_saveri_bug025.py bug025    does deciding up and down from the real pitch instead of the folded one change any answer?

Fixed before running:  a note counts for a swara if it lies within 50 cents of it (G2 300, G3 400, N2 1000, N3 1100).
Saveri hypothesis: supported if, in the middle clip, more than half of the ga and more than half of the ni are the lower ones; Shankarabharanam (G3, N3)
and Thodi (G2, N2) must come out on their own sides, or the measurement is not trusted.
"""
import os
import sys

import numpy as np

import sandbox_better_scores as X
import sandbox_outside_ragas as O
import sandbox_tonic_common as T
import s72_features as S72
import v150_models as V
from build_dataset_v140 import OUT_FEAT, OUT_MANIFEST


def sources():
    """{set: [(raga, folded gated cents, unfolded gated cents, surface, row in the library or -1)]}"""
    out = {}
    for s, Q in O.known().items():
        out[s] = []
        for raga, _, row, src in Q:
            if isinstance(src, tuple):
                f0, v, sa = src
            else:
                f0, sa = O.published(src)
                v = ~np.isnan(f0)
            keep, c = T.gate_repaired(f0, sa, v)
            out[s].append((raga, c[keep], 1200 * np.log2(f0[keep] / sa), X.surface(f0, v, sa), row))
    for r, x in zip(O.rows_of(OUT_MANIFEST), out["69"]):
        with np.load(os.path.join(OUT_FEAT, r["feature_file"])) as d:
            if not np.array_equal(d["cents_gated"], x[1]):
                O.stop("gated cents do not match the stored ones: " + r["clip"])
    return out


def notes(c, u):
    """Steady notes as the features take them (folded), with the real pitch of each."""
    st = np.round(c, 3)
    start = np.concatenate([[0], np.flatnonzero(np.diff(st)) + 1])
    ok = np.diff(np.concatenate([start, [len(c)]])) >= S72.MIN_RUN
    return c[start[ok]], u[start[ok]]


def features(c, u, how):
    """v1.5.0 features with the pairs sorted by: folded pitch (as now), real pitch, or not at all (both directions together)."""
    if how == "as now":
        return V.features(c)
    pcd, _, _ = S72.features(c)
    (n, r), N = notes(c, u), S72.N_BINS
    f, t = n[:-1], n[1:]
    go = np.sign(np.round(np.diff(r), 3))
    (fb, fb2, fo), (tb, tb2, to) = S72._spread(f), S72._spread(t)
    out = []
    for k in ((go > 0, go < 0) if how == "real pitch" else (go != 0, go != 0)):
        m = np.zeros((N, N))
        for i, wi in ((fb, 1 - fo), (fb2, fo)):
            for j, wj in ((tb, 1 - to), (tb2, to)):
                np.add.at(m, (i[k], j[k]), (wi * wj)[k])
        m += S72.ALPHA
        out.append((m / (m.sum() + S72.EPS)).ravel())
    return (pcd, *out)


def saveri():
    data = sources()
    near = lambda c, k: np.abs(c - k) <= 50
    print("share of the lower note, middle clip (lowest to highest); clips with fewer than 20 such frames or 3 such notes left out")
    for what in ("steady frames", "notes reached going down", "notes reached going up"):
        for raga in ("Saveri", "Thodi", "Shankarabharanam", "Bhairavi"):
            line = []
            for lo, hi, name in ((300, 400, "ga"), (1000, 1100, "ni")):
                for sets in (("69", "25"), ("62",)):
                    a = []
                    for s in sets:
                        for r, c, u, *_ in data[s]:
                            if r != raga:
                                continue
                            x = c
                            if what != "steady frames":
                                n, p = notes(c, u)
                                x = n[1:][np.diff(p) < 0 if "down" in what else np.diff(p) > 0]
                            l, h = near(x, lo).sum(), near(x, hi).sum()
                            if l + h >= (20 if what == "steady frames" else 3):
                                a.append(l / (l + h))
                    line.append("%s, %s: %s" % (name, "our clips + 25" if len(sets) > 1 else "62 outside", "%.2f (%.2f to %.2f), %d clips, %d above half" % (np.median(a), min(a), max(a), len(a), sum(np.array(a) > .5)) if a else "none"))
            print("  %-25s %-17s %s" % (what, raga, " | ".join(line)))


def bug025():
    from sandbox_v150_robustness import answer, score
    data = sources()
    pairs = [(n, r) for _, c, u, *_ in data["69"] for n, r in [notes(c, u)]]
    d, g = [np.concatenate([np.round(np.diff(x[k]), 3) for x in pairs]) for k in (0, 1)]
    print("pairs of the 69 clips between different notes: %d, sorted the wrong way: %d; pairs on the same note: %d, of these an octave apart: %d" % (
        (d != 0).sum(), ((d != 0) & (np.sign(d) != np.sign(g))).sum(), (d == 0).sum(), ((d == 0) & (g != 0)).sum()))
    raga = np.array([x[0] for x in data["69"]])
    names, n = sorted(set(raga)), len(raga)
    first = {}
    for how in ("as now", "real pitch", "directions together"):
        F = [np.array(v) for v in zip(*(features(x[1], x[2], how) for x in data["69"]))]
        for s in data:
            for what, fn in (("v1.5.0", score), ("BC", X.bc_score)):
                a = []
                for g, c, u, _, row in data[s]:
                    use = np.arange(n) != row
                    M = [np.array([f[use & (raga == k)].mean(0) for k in names]) for f in F]
                    a.append(answer(fn([f[row] for f in F] if row >= 0 else features(c, u, how), M), names, g))
                first[how, s, what] = a
                old = first["as now", s, what]
                cwu = "  correct/wrong/no name %d/%d/%d" % tuple(sum(x[0] == o for x in a) for o in ("correct", "wrong", "unknown")) if what == "v1.5.0" else ""
                print("%-20s %-3s %-7s right raga first %d of %d%s; first raga changed on %d" % (how, s, what, sum(x[1] == q[0] for x, q in zip(a, data[s])), len(a), cwu, sum(x[1] != y[1] for x, y in zip(a, old))))


if __name__ == "__main__":
    {"saveri": saveri, "bug025": bug025}[sys.argv[1]]()
