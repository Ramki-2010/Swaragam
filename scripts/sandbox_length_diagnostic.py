"""
Two exploratory questions on the 17 development ragas and recordings of our seven, all seen before.  Nothing is adopted from this.
Report: docs/research/TONIC/LENGTH_DIAGNOSTIC.md.

    python scripts/sandbox_length_diagnostic.py library   complete recordings in the library: which clips draw outside takes, and is it length or content?
    python scripts/sandbox_length_diagnostic.py take      longer takes: what happens to the distances, and does another rule keep more right names at 5%?
"""
import os
import sys
from collections import Counter

import numpy as np

import sandbox_better_scores as X
import sandbox_outside_ragas as O
import sandbox_outside_ruleb as RB

LENGTHS = (30, 60, 120, 180, 240, 360)


def roots(s):
    return np.sqrt(s).ravel()


def library():
    import sandbox_v160_full as W
    from build_dataset_v160 import CONTRADICTED
    lib, dev = O.Library(), O.outside("development")
    G = [t[360][2] for t in O.features({"d": [(*o[:2], -1, o[2]) for o in dev]}, (360,))["d"]]
    new = {c: (t["raga"], float(t["sa"]), n) for c, (t, _, n) in W.full().items() if c not in CONTRADICTED}
    D69 = np.array([X.distances(s, lib.S) for s in G])

    def windows(c):
        for k in range(new[c][2]):
            with np.load(W.part(c, k)) as d:
                yield d["f0"], d["voiced_flag"].astype(bool)
    win = {c: list(windows(c)) for c in new}

    def first(c, m):
        f0, v = W.joined(c, min(m, new[c][2])) if m > 1 else win[c][0]
        return roots(X.surface(f0, v, new[c][1]))

    def named(extra):
        """extra: {clip: root surface}.  (names given, by raga, clip that was nearest)."""
        S = np.array(list(extra.values())) if extra else np.zeros((0, 14400))
        raga, clip = np.array(lib.raga.tolist() + [new[c][0] for c in extra]), ["of the 69"] * 69 + list(extra)
        out, near = [], []
        for s, d in zip(G, D69):
            d = np.concatenate([d, X.distances(s, S)]) if len(S) else d
            g, r = O.value(d, raga)
            if r <= O.R:
                out.append(g)
                near.append(clip[int(d.argmin())])
        return out, near

    six, whole = {c: first(c, 1) for c in new}, {c: first(c, 99) for c in new}
    print("names given to the 204 outside takes (rule R), by how much of each of the 24 recordings is in the library")
    for what, e in (("none", {}), ("first 6 min", six), ("first 12 min", {c: first(c, 2) for c in new}), ("first 18 min", {c: first(c, 3) for c in new}), ("complete", whole)):
        o, near = named(e)
        print("  %-13s %2d  %s\n                nearest clip: %s" % (what, len(o), dict(Counter(o).most_common()), dict(Counter(near).most_common(5))))
    base = named(six)[0]
    print("one recording at a time made complete, the others at 6 min: change in names given (only changes of 2 or more)")
    for c in new:
        o = named({**six, c: whole[c]})[0]
        if abs(len(o) - len(base)) >= 2:
            print("  %-42s %-17s %2d windows  %+d" % (c, new[c][0], new[c][2], len(o) - len(base)))
    long = [c for c in new if new[c][2] >= 3]
    print("length or content: the %d recordings of 3 windows or more, each given by one 6-minute window (the others by their first)" % len(long))
    rng = np.random.default_rng(0)
    counts = []
    for _ in range(20):
        pick = {c: rng.integers(new[c][2]) for c in long}
        counts.append(len(named({c: roots(X.surface(*win[c][pick[c]], new[c][1])) if c in pick else six[c] for c in new})[0]))
    print("  random windows, 20 draws: %d to %d, median %.0f; first window %d; complete %d" % (min(counts), max(counts), np.median(counts), len(base), len(named(whole)[0])))
    top = Counter(x for x in named(whole)[1] if x in new).most_common(3)
    for c, _ in top:
        print("  %s (%s), names given with only window k of it: %s" % (c, new[c][0], [len(named({**six, c: roots(X.surface(*w, new[c][1]))})[0]) for w in win[c]]))
        print("     share of frames sung per window %s" % [round(float(w[1].mean()), 2) for w in win[c]])
    drop = {c: v for c, v in whole.items() if c != top[0][0]}
    print("  complete library without %s: %d" % (top[0][0], len(named(drop)[0])))
    print("how wide a clip's surface is (effective number of the 14400 cells), median: first 6 min %.0f, complete %.0f; the 69 clips %.0f" % tuple(
        np.median([np.exp(-np.sum(p * np.log(np.maximum(p, 1e-300)))) for p in (np.array(list(A)) ** 2)]) for A in (six.values(), whole.values(), lib.S)))
    wide = lambda r: np.exp(-np.sum(r ** 2 * np.log(np.maximum(r ** 2, 1e-300))))
    print("  of %s: first 6 min %.0f, complete %.0f" % (top[0][0], wide(six[top[0][0]]), wide(whole[top[0][0]])))
    apart = {"%s|%d" % (c, k): (c, roots(X.surface(*w, new[c][1]))) for c in new for k, w in enumerate(win[c]) if w[1].mean() > .3}
    R_ = np.array(lib.raga.tolist() + [new[c][0] for c, _ in apart.values()])
    o = [g for g, x in (O.value(np.concatenate([d, X.distances(s, np.array([v for _, v in apart.values()]))]), R_) for s, d in zip(G, D69)) if x <= O.R]
    print("every 6-minute window (more than 30%% sung) as its own entry, %d of them: %d names  %s" % (len(apart), len(o), dict(Counter(o).most_common())))
    own = {"69": [], "62": []}
    sets = O.known()
    got = O.features({k: sets[k] for k in own}, (360,))
    from sandbox_v160_growth import OLD_SONG
    from sandbox_saraga_av_test import REPEATED, TABLE
    from build_dataset_v140 import OUT_MANIFEST
    from sandbox_v150_robustness import GROUPS
    song = {r["clip"]: OLD_SONG[r["title"]] if (r["raga"], r["title"]) in REPEATED else r["title"] for r in O.rows_of(TABLE)}
    group = {r["clip"]: r["song_group"] for r in O.rows_of(GROUPS)}
    mine = [group[r["clip"]] for r in O.rows_of(OUT_MANIFEST)]
    for what, e in (("first 6 min", six), ("complete", whole), ("complete without " + top[0][0], drop), ("windows as own entries", {k: v for k, (_, v) in apart.items()})):
        out = []
        for s in own:
            n = [0, 0, 0]
            for i, (q, t) in enumerate(zip(sets[s], got[s])):
                use = {c: v for c, v in e.items() if s != "69" or song[c.split("|")[0]] != mine[i]}
                d = np.concatenate([lib.d7(t[360], q[2]), X.distances(t[360][2], np.array(list(use.values())))])
                g, r = O.value(d, np.array(lib.raga.tolist() + [new[c.split("|")[0]][0] for c in use]))
                n[2 if r > O.R else int(g != q[0])] += 1
            out.append("%s: %d/%d/%d" % (s, *n))
        print("  our ragas, correct/wrong/no name, library with %-50s %s" % (what, "   ".join(out)))


def auc(a, b):
    """Chance that a value of a is smaller than one of b."""
    a, b = np.asarray(a), np.asarray(b)
    return float(np.mean((a[:, None] < b[None]) + .5 * (a[:, None] == b[None])))


def take():
    lib, sets, dev = O.Library(), O.known(), O.outside("development")
    got = O.features(dict(sets, dev=[(*o[:2], -1, o[2]) for o in dev]), LENGTHS)
    G = got.pop("dev")
    raga = np.array([o[0] for o in dev])
    N = np.array([roots(t[360][2]) for t in G])
    Nr, Ns = [np.array([o[k] for o in dev]) for k in (0, 1)]

    def two(t, row):
        names, m = O.classes(lib.raga, lib.d7(t, row))
        o = np.argsort(m)
        return names[o[0]], m[o[0]], m[o[1]]

    def away(t, g, singer):
        return X.distances(t[2], N)[(Nr != g) & (Ns != (singer or ""))].min()
    dat = {}
    for sec in LENGTHS:
        out = [(o[0], *two(t[sec], -1), away(t[sec], *o[:2])) for o, t in zip(dev, G) if t[sec]]
        our = [(q[0], *two(t[sec], q[2]), away(t[sec], q[0], q[1])) for s in sets for q, t in zip(sets[s], got[s]) if t[sec]]
        dat[sec] = [np.array([[x[2], x[3], x[4]] for x in a]) for a in (out, our)] + [np.array([x[0] for x in out]), np.array([x[1] == x[0] for x in our])]
    print("medians: d1 = distance to the nearest clip, d2 = to the nearest clip of another raga.  AUC = chance that a take of ours looks more familiar than an outside one")
    for sec, (o, u, g, right) in dat.items():
        print("  %3d s  outside d1 %.3f d2 %.3f d1/d2 %.3f   ours d1 %.3f d2 %.3f d1/d2 %.3f   AUC ratio %.2f, d1 alone %.2f, with the outside set %.2f   outside takes under R %.1f%%" % (
            sec, *np.median(o[:, :2], 0), np.median(o[:, 0] / o[:, 1]), *np.median(u[:, :2], 0), np.median(u[:, 0] / u[:, 1]), auc(u[:, 0] / u[:, 1], o[:, 0] / o[:, 1]), auc(u[:, 0], o[:, 0]),
            auc(u[:, 0] / u[:, 1:].min(1), o[:, 0] / o[:, 1:].min(1)), 100 * np.mean(o[:, 0] / o[:, 1] <= O.R)))

    def best(v, w, named_ok, right, flo):
        """(share cut, floor) with the most right names among floors `flo`, at most 5% of v named.  v, w: (ratio, d1) of outside and of our takes."""
        top = (-1, None, None)
        for f in flo:
            r = np.sort(np.where(v[:, 1] <= f, v[:, 0], 9.))
            k = named_ok
            c = min((r[k - 1] + min(r[k], 1.)) / 2 if k else r[0] / 2, .999)
            if r[k - 1] >= 1 if k else False:
                c = .999
            n = int(((w[:, 0] <= c) & (w[:, 1] <= f) & right).sum())
            if n > top[0]:
                top = n, c, f
        return top

    print("right / wrong names on our takes at no more than 5% of outside takes named; carried = named when each raga is judged by the rule set on the others (limit 5%)")
    for sec, (o, u, g, right) in dat.items():
        line = []
        for what, second in (("ratio", 1), ("ratio + floor", 1), ("outside set", 2), ("outside set + floor", 2)):
            den = (lambda a: a[:, 1]) if second == 1 else (lambda a: a[:, 1:].min(1))
            v, w = [np.column_stack([a[:, 0] / den(a), a[:, 0]]) for a in (o, u)]
            flo = np.quantile(u[:, 0], np.linspace(.5, 1, 11)) if "floor" in what else [9.]
            for k in range(int(O.MAX_NAMED * len(v)), -1, -1):                   # tighten until the carried share is at most 5% too
                n, c, f = best(v, w, k, right, flo)
                carried = 0
                for x in set(g):
                    rest = v[g != x]
                    _, c2, f2 = best(rest, w, int(np.ceil(k * len(rest) / len(v) - 1e-9)), right, flo)
                    carried += int(((v[g == x, 0] <= c2) & (v[g == x, 1] <= f2)).sum())
                if carried <= O.MAX_NAMED * len(v):
                    break
            wrong = int(((w[:, 0] <= c) & (w[:, 1] <= f) & ~right).sum())
            line.append("%s %d/%d (carried %d)" % (what, n, wrong, carried))
        base = int(((u[:, 0] / u[:, 1] <= O.R) & right).sum())
        print("  %3d s  R alone %d, naming %d outside | %s" % (sec, base, int((o[:, 0] / o[:, 1] <= O.R).sum()), " | ".join(line)))
    # one rule for all lengths: take the part of the distance that comes from a short take away first
    print("one cut-off for all lengths: (d1 - b) / (d2 - b), b = a / seconds, a fitted so that the outside takes' median ratio is the same at 30 and 360 s")
    grid = np.linspace(0, 30 * min(np.min(dat[30][j][:, 0]) for j in (0, 1)) * .95, 200)
    q = lambda a, sec: (dat[sec][0][:, 0] - a / sec) / (dat[sec][0][:, 1] - a / sec)
    a = min(grid, key=lambda a: abs(np.median(q(a, 30)) - np.median(q(a, 360))))
    for what, a in (("plain ratio", 0.), ("length-normalised, a = %.2f" % a, a)):
        every = np.concatenate([q(a, sec) for sec in LENGTHS])
        c = O.cutoff(every)
        print("  %-30s cut-off %.3f: %s" % (what, c, "; ".join("%d s %.1f%% named, %d right" % (
            sec, 100 * np.mean(q(a, sec) <= c), int((((dat[sec][1][:, 0] - a / sec) / (dat[sec][1][:, 1] - a / sec) <= c) & dat[sec][3]).sum())) for sec in LENGTHS)))

    carried = {sec: 0 for sec in LENGTHS}                                            # a and the cut-off refitted without the judged raga
    for x in sorted(set(raga)):
        rest = {sec: dat[sec][2] != x for sec in LENGTHS}
        a2 = min(grid, key=lambda a: abs(np.median(q(a, 30)[rest[30]]) - np.median(q(a, 360)[rest[360]])))
        c2 = O.cutoff(np.concatenate([q(a2, sec)[rest[sec]] for sec in LENGTHS]))
        for sec in LENGTHS:
            carried[sec] += int((q(a2, sec)[~rest[sec]] <= c2).sum())
    print("  the same, carried over: " + "; ".join("%d s %d (%.1f%%)" % (sec, n, 100 * n / len(dat[sec][0])) for sec, n in carried.items()))


if __name__ == "__main__":
    {"library": library, "take": take}[sys.argv[1]]()
