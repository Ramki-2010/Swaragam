"""
Rule B, tightened, and a rule for every length of take.  Uses the 17 development ragas and recordings of our seven, all seen; never the sealed half.
Rules: docs/research/TONIC/OUTSIDE_RAGAS_DRAFT.md section 7.

    python scripts/sandbox_outside_ruleb.py          prints; writes nothing
    python scripts/sandbox_outside_ruleb.py write    also writes docs/benchmark/outside_rule_final.json; refuses to overwrite
"""
import json
import os
import sys

import numpy as np

import sandbox_outside_ragas as O

KNOTS = (30, 60, 120, 180, 240, 360)            # cut-offs are fitted at these lengths, seconds
BETWEEN = (45, 90, 150, 210, 300)               # and the rule between them is checked at these


def cut_for(v, k):
    """Cut-off that names the k smallest of v: halfway to the next value, never 1 or more."""
    v = np.sort(v)
    low = v[k - 1] if k else 0.
    return float(min((low + v[k]) / 2, (low + 1) / 2)) if low < 1 else float(np.nextafter(1, 0))


def carried(v, g, k):
    """Takes named when each raga is judged with the cut-off set on the others at the same share k / n, rounded up so that it never flatters."""
    n = 0
    for x in sorted(set(g)):
        rest = v[g != x]
        n += int((v[g == x] <= cut_for(rest, int(np.ceil(k * len(rest) / len(v) - 1e-9)))).sum())
    return n


def fit(v, g):
    """(cut-off, k, carried over): the largest k at which both the named and the carried-over share are at most 5%."""
    for k in range(int(O.MAX_NAMED * len(v) + 1e-9), -1, -1):
        c = carried(v, g, k)
        if c <= O.MAX_NAMED * len(v):
            return cut_for(v, k), k, c


def between(sec, cut):
    """Linear interpolation between the two fitted lengths around it."""
    return float(np.interp(sec, KNOTS, [cut[k] for k in KNOTS]))


def values():
    """(development recordings, {length: [B value or None]}, known sets, {(set, length): [(first is right, B value, R value) or None]})."""
    lib, sets, dev = O.Library(), O.known(), O.outside("development")
    every = tuple(sorted(KNOTS + BETWEEN))
    got = O.features(dict(sets, dev=[(*o[:2], -1, o[2]) for o in dev]), every)
    G = got.pop("dev")
    N = np.array([np.sqrt(t[360][2]).ravel() for t in G])
    Nr, Ns = [np.array([o[k] for o in dev]) for k in (0, 1)]

    def val(t, row, raga, singer):
        none = O.X.distances(t[2], N)[(Nr != raga) & (Ns != (singer or ""))]
        return O.value(lib.d7(t, row), lib.raga, none)
    out = {sec: [val(t[sec], -1, *o[:2])[1] if t[sec] else None for o, t in zip(dev, G)] for sec in every}
    ours = {(s, sec): [(val(t[sec], q[2], q[0], q[1]), O.value(lib.d7(t[sec], q[2]), lib.raga), q[0]) if t[sec] else None for q, t in zip(Q, got[s])]
            for s, Q in sets.items() for sec in every}
    return dev, out, ours


def main():
    dev, out, ours = values()
    raga = np.array([o[0] for o in dev])
    V = {sec: (np.array([x for x in v if x is not None]), raga[[x is not None for x in v]]) for sec, v in out.items()}
    cut, fits = {}, {}
    print("fitted lengths: takes named, carried over, cut-off; right / wrong names on our ragas (69, 62, 25 together); right names of R; share lost")
    for sec in sorted(KNOTS + BETWEEN):
        if sec in KNOTS:
            cut[sec], k, c = fit(*V[sec])
            fits[sec] = (k, c)
    for sec in sorted(KNOTS + BETWEEN):
        c = cut.get(sec) or between(sec, cut)
        v, g = V[sec]
        a = [x for s in ("69", "62", "25") for x in ours[s, sec] if x]
        right, wrong = sum(x[0][1] <= c and x[0][0] == x[2] for x in a), sum(x[0][1] <= c and x[0][0] != x[2] for x in a)
        base = sum(x[1][1] <= O.R and x[1][0] == x[2] for x in a)
        if sec in KNOTS:
            over = "%d" % fits[sec][1]
        else:                                                       # the whole rule, knots and all, set on the other ragas
            n = 0
            for x in sorted(set(raga)):
                other = {}
                for q in KNOTS:
                    vq, gq = V[q]
                    rest = vq[gq != x]
                    other[q] = cut_for(rest, int(np.ceil(fits[q][0] * len(rest) / len(vq) - 1e-9)))
                n += int((v[g == x] <= between(sec, other)).sum())
            over = "%d" % n
        named = int((v <= c).sum())
        flag = "ok" if max(named, int(over)) <= O.MAX_NAMED * len(v) else "OVER 5%"
        print("%4d s %-7s named %2d of %d (%.1f%%)  carried over %s (%.1f%%)  cut-off %.4f  %s   ours %d / %d   R %d   lost %.1f%%" % (
            sec, "fitted" if sec in KNOTS else "between", named, len(v), 100 * named / len(v), over, 100 * int(over) / len(v), c, flag, right, wrong, base, 100 * (1 - right / base)))
    rng, ok, names = np.random.default_rng(0), 0, sorted(set(raga))       # what to expect of 17 other ragas like these
    for _ in range(5000):
        pick = rng.choice(len(names), 17)
        ok += all(sum((V[q][0][V[q][1] == names[i]] <= cut[q]).sum() for i in pick) <= O.MAX_NAMED * sum((V[q][1] == names[i]).sum() for i in pick) for q in (30, 60, 360))
    print("drawing 17 of these ragas with replacement, at most 5%% are named at 30, 60 and 360 s in %.0f%% of draws" % (ok / 50))
    if sys.argv[1:] == ["write"]:
        if os.path.exists(O.FINAL):
            raise SystemExit("STOP: a final rule exists already")
        with open(O.FINAL, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(dict(kind="B", library="the 69 clips of v1.4.0", none_set="the 204 full takes of the 17 development ragas", gate_lengths=[30, 60, 360],
                           cut={str(k): round(c, 6) for k, c in cut.items()}, between="60 to 360 s: linear interpolation between the fitted lengths; 30 to 60 s: score the first 30 s; under 30 s: no name; over 360 s: score the first 360 s"), fh, indent=1)
            fh.write("\n")


if __name__ == "__main__":
    main()
