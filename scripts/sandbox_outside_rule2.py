"""
Rule B with Sriranjani in the "none of these" set, library clips of at most 6 minutes.  All recordings used were seen before; the second sealed set is not touched.
Rules, written before the run: docs/research/TONIC/OUTSIDE_RAGAS_DRAFT.md section 9.

    python scripts/sandbox_outside_rule2.py          prints; writes nothing
    python scripts/sandbox_outside_rule2.py write    also writes docs/benchmark/outside_rule_candidate2.json; refuses to overwrite
"""
import json
import os
import sys
from collections import Counter

import numpy as np

import sandbox_outside_ragas as O
import sandbox_outside_ruleb as RB
import sealed_set_2 as Z

ADDED = ("Śrīranjani",)                          # close relatives added so far
OUT = os.path.join(os.path.dirname(O.FINAL), "outside_rule_candidate2.json")
KNOTS = RB.KNOTS


def main():
    lib, sets, dev, old = O.Library(), O.known(), O.outside("development"), O.outside("sealed")
    out = dev + old
    if {Z.raga_of(o[0]) for o in out} & Z.sealed_ragas():
        O.stop("a raga of the second sealed set is in the data")
    got = O.features(dict(sets, out=[(*o[:2], -1, o[2]) for o in out]), KNOTS)
    G = got.pop("out")
    raga, singer = [np.array([o[k] for o in out]) for k in (0, 1)]
    N, new = np.array([np.sqrt(t[360][2]).ravel() for t in G]), np.isin(raga, ADDED)
    isdev = np.arange(len(out)) < len(dev)
    use = {"before": isdev, "with Sriranjani": isdev | new}
    if (isdev.sum(), new.sum()) != (204, 12):
        O.stop("expected 204 development takes and 12 of Sriranjani")
    with open(O.FINAL, encoding="utf-8") as fh:
        first = {int(k): v for k, v in json.load(fh)["cut"].items()}

    def val(t, row, mask, g, s, known=False):
        """known: clips of the take's own raga stay in the set (never those of its own singer, so never itself)."""
        return O.value(lib.d7(t, row), lib.raga, O.X.distances(t[2], N[mask & (singer != (s or "")) & (known | (raga != g))]))
    V = {(w, sec): [val(t[sec], -1, m, *o[:2]) if t[sec] else None for o, t in zip(out, G)] for w, m in use.items() for sec in KNOTS}
    Q = [(s, q, t) for s in sets for q, t in zip(sets[s], got[s])]
    mine = {(w, sec): [(q[0], *val(t[sec], q[2], m, q[0], q[1])) for _, q, t in Q if t[sec]] for w, m in use.items() for sec in KNOTS}
    base = {sec: sum(g == q[0] and r <= O.R for q, (g, r) in ((q, O.value(lib.d7(t[sec], q[2]), lib.raga)) for _, q, t in Q if t[sec])) for sec in KNOTS}

    cuts = {"before": first, "with Sriranjani": {}}
    print("fitted on the 18 ragas of the set, each take judged without its own raga and singer")
    for sec in KNOTS:
        i = [k for k in np.flatnonzero(use["with Sriranjani"]) if V["with Sriranjani", sec][k]]
        v, g = np.array([V["with Sriranjani", sec][k][1] for k in i]), raga[i]
        cut, k, c = RB.fit(v, g)
        cuts["with Sriranjani"][sec] = cut
        print("  %3d s  cut-off %.4f (before %.4f)  named %d of %d = %.1f%%, carried over %d = %.1f%%" % (sec, cut, first[sec], k, len(v), 100 * k / len(v), c, 100 * c / len(v)))

    def named(w, sec, mask):
        x = [(raga[k], V[w, sec][k][0]) for k in np.flatnonzero(mask) if V[w, sec][k] and V[w, sec][k][1] <= cuts[w][sec]]
        return x, sum(V[w, sec][k] is not None for k in np.flatnonzero(mask))
    print("the 16 other ragas of the first sealed half: seen, but in neither set and not fitted on")
    for w in use:
        for sec in KNOTS:
            x, n = named(w, sec, ~isdev & ~new)
            print("  %-16s %3d s  named %2d of %d = %.1f%%  %s" % (w, sec, len(x), n, 100 * len(x) / n, dict(Counter(str(a) for a, _ in x).most_common(4))))
    print("the 12 Sriranjani recordings: named as an unknown raga (own raga out of the set), and as a known relative (only the own singer out)")
    for sec in KNOTS:
        a = [len(named(w, sec, new)[0]) for w in use]
        b = [val(G[k][sec], -1, use["with Sriranjani"], raga[k], singer[k], True) for k in np.flatnonzero(new) if G[k][sec]]
        print("  %3d s  before %d, now %d; known relative %d of %d" % (sec, *a, sum(r <= cuts["with Sriranjani"][sec] for _, r in b), len(b)))
    print("our seven ragas (69, 62 and 25 together): right / wrong names; Abhogi right; right names of R")
    for sec in KNOTS:
        line = []
        for w in use:
            x = [(t, g) for t, g, r in mine[w, sec] if r <= cuts[w][sec]]
            line.append("%s %d / %d, Abhogi %d" % (w, sum(t == g for t, g in x), sum(t != g for t, g in x), sum(t == g == "Abhogi" for t, g in x)))
        print("  %3d s  %s;  R %d, Abhogi takes %d" % (sec, ";  ".join(line), base[sec], sum(t == "Abhogi" for t, _, _ in mine["before", sec])))
    print("added AFTER the result, to take it apart: Sriranjani's clips in the set, but cut-offs of two other kinds")
    for what in ("cut-offs as before", "cut-offs fitted on the 17 development ragas only"):
        for sec in KNOTS:
            i = [k for k in np.flatnonzero(isdev) if V["with Sriranjani", sec][k]]
            v, g = np.array([V["with Sriranjani", sec][k][1] for k in i]), raga[i]
            cut = first[sec] if what.endswith("before") else RB.fit(v, g)[0]
            near = [val(G[k][sec], -1, use["with Sriranjani"], raga[k], singer[k], True)[1] for k in np.flatnonzero(new) if G[k][sec]]
            hit = lambda mask: sum(V["with Sriranjani", sec][k][1] <= cut for k in np.flatnonzero(mask) if V["with Sriranjani", sec][k])
            x = [(t, r) for t, r, c in mine["with Sriranjani", sec] if c <= cut]
            print("  %-48s %3d s  cut-off %.4f  development %d (carried %d) of %d, the 16 others %d, Sriranjani as unknown %d, as known relative %d;  ours %d / %d, Abhogi %d" % (
                what, sec, cut, hit(isdev), RB.carried(v, g, int((v <= cut).sum())), len(v), hit(~isdev & ~new), hit(new), sum(r <= cut for r in near), sum(t == r for t, r in x), sum(t != r for t, r in x), sum(t == r == "Abhogi" for t, r in x)))
    if sys.argv[1:] == ["write"]:
        if os.path.exists(OUT):
            O.stop("the candidate exists already")
        with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(dict(status="CANDIDATE, not final: see SEALED_SET_2.md section 4", kind="B", library="the 69 clips of v1.4.0, at most %d s each" % O.MAX_CLIP_SECONDS,
                           none_set="the 204 full takes of the 17 development ragas and the 12 of Sriranjani", gate_lengths=[30, 60, 360], cut={str(k): round(c, 6) for k, c in cuts["with Sriranjani"].items()},
                           between="60 to 360 s: linear interpolation between the fitted lengths; 30 to 60 s: score the first 30 s; under 30 s: no name; over 360 s: score the first 360 s"), fh, indent=1)
            fh.write("\n")


if __name__ == "__main__":
    main()
