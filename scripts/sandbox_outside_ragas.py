"""
How often is a name given to a recording whose raga is none of our seven?  Rules, frozen before any pitch file was read:
docs/research/TONIC/OUTSIDE_RAGAS_DRAFT.md.

    python scripts/sandbox_outside_ragas.py check     controls on recordings already seen; opens nothing new
    python scripts/sandbox_outside_ragas.py dev       the 17 development ragas
    python scripts/sandbox_outside_ragas.py sealed    the 17 sealed ragas; refuses without a committed final rule and refuses a second run
"""
import concurrent.futures as cf
import contextlib
import json
import os
import subprocess
import sys
import time
import zipfile

import numpy as np

import beta_recognize as B
import sandbox_better_scores as X
import sandbox_external_common as E
import sandbox_tonic_common as T
import v150_models as V
from build_dataset_v140 import OUT_FEAT, OUT_MANIFEST, rows_of

SPLIT = os.path.join(T.ROOT, "docs", "benchmark", "outside_ragas_split.csv")
FINAL = os.path.join(T.ROOT, "docs", "benchmark", "outside_rule_final.json")
LENGTHS = (30, 60, 360)                                 # seconds from the start; 360 is the longest the system listens to ("full")
R = 0.7549                                              # run_20270101_190239_tdms_relative, set on the 69 clips only
MAX_CLIP_SECONDS = 360                                  # no library clip may be longer (researcher, 2027-01-02; LENGTH_DIAGNOSTIC.md section 4)
MAX_NAMED, MAX_LOSS = .05, .10                          # the researcher's limits, 2027-01-02
RECORDED = {"69": {30: [20, 2, 47], 60: [34, 2, 33], 360: [47, 1, 21]}, "62": {360: [48, 1, 13]}, "25": {360: [20, 0, 5]}}
RECORDED_V150 = {"69": [33, 4, 32], "62": [22, 3, 37], "25": [16, 0, 9]}


def stop(msg):
    raise SystemExit("STOP: " + msg)


def published(path):
    """(pitch on our frames for the first 360 s, percussion solos unvoiced; Sa) of one published recording."""
    t, hz, sa, tani = E.read(dict(path=path))
    f0 = E.like_ours(t, hz, 360)
    k = np.arange(len(f0)) * E.HOP
    for a, b in tani:
        f0[(k >= a) & (k <= b)] = np.nan
    return f0, sa


def take(job):
    """One recording -> {length: None if refused, else (features v1.5.0, features v1.4, surface, passes the three-note check)}.
    Refused: the two limits the recorded tests used.  The beta's three-note check is only counted: published pitch rarely holds one 10-cent step long enough."""
    key, src, lengths = job
    f0, voiced, sa = src if isinstance(src, tuple) else (None, None, None)
    if f0 is None:
        f0, sa = published(src)
        voiced = ~np.isnan(f0)
    out = {}
    for sec in lengths:
        k = None if sec == 360 else 1 + int(sec * 22050) // 512
        keep, c = T.gate_repaired(f0[:k], sa, voiced[:k])
        g = c[keep]
        ok = len(g) >= B.MIN_FRAMES and len(g) / max(int(voiced[:k].sum()), 1) >= B.MIN_GATING
        out[sec] = (V.features(g), B.R_features(g), X.surface(f0[:k], voiced[:k], sa), B.distinct_notes(g) >= B.MIN_NOTES) if ok else None
    return key, out


def outside(half):
    """[(raga, singer, path)] of one half of the split, from the data set's table of contents."""
    want = {r["raga"] for r in rows_of(SPLIT) if r["half"] == half}
    with zipfile.ZipFile(E.ZIP) as z:
        names = json.loads(z.read(E.INFO + "ragaId_to_ragaName_mapping.json"))
        table = json.loads(z.read(E.INFO + "path_mbid_ragaid.json"))
    out = sorted((names[e["ragaid"]], e["path"].split("/")[4], e["path"]) for e in table.values() if names[e["ragaid"]] in want)
    ours = E.our_mbids()
    if len(out) != 204 or len(want) != 17 or any(k in ours for k, e in table.items() if names[e["ragaid"]] in want):
        stop("expected 204 recordings of 17 ragas, none of them ours")
    return out


def known():
    """{set: [(raga, singer or None, row in the library or -1, source)]} of recordings of our seven ragas, all seen before."""
    import sandbox_saraga_av_test as A
    own, new = [], []
    for i, r in enumerate(rows_of(OUT_MANIFEST)):
        with np.load(os.path.join(OUT_FEAT, r["feature_file"])) as d:
            own.append((r["raga_label"], None, i, (d["f0"], d["voiced_flag"].astype(bool), float(d["sa_hz"]))))
    for r in A.rows_of(A.TABLE):
        with np.load(os.path.join(A.CACHE, r["clip"] + ".npz")) as z:
            new.append((r["raga"], None, -1, (z["f0"], z["voiced_flag"].astype(bool), float(r["sa"]))))
    ours = E.our_mbids()
    ext = [(e["raga"], e["path"].split("/")[4], -1, e["path"]) for e in E.entries() if e["mbid"] not in ours]
    return {"69": own, "62": ext, "25": new}


def classes(raga, d):
    """(names, nearest distance per raga) from distances to library clips."""
    names = sorted(set(raga.tolist()))
    return names, np.array([d[raga == g].min() for g in names])


def value(d7, raga, none=None):
    """(first raga, nearest / second nearest).  With `none`, distances to clips of outside ragas, those compete for second place too."""
    names, m = classes(raga, d7)
    o = np.argsort(m)
    second = m[o[1]] if none is None or not len(none) else min(m[o[1]], none.min())
    return names[o[0]], float(m[o[0]] / second)


def cutoff(v):
    """Largest cut-off at which at most MAX_NAMED of the values v are named; halfway to the next value; never 1 or more."""
    v, k = np.sort(v), int(MAX_NAMED * len(v) + 1e-9)
    low = v[k - 1] if k else 0.
    return float(min((low + v[k]) / 2, (low + 1) / 2)) if low < 1 else float(np.nextafter(1, 0))


def interval(named, ragas):
    """5 to 95% of the share named, drawing ragas with replacement: recordings of one raga are not independent."""
    rng, g = np.random.default_rng(0), sorted(set(ragas))
    n, k = [np.array([f(r) for r in g]) for f in (lambda r: sum(x == r for x in ragas), lambda r: sum(y for x, y in zip(ragas, named) if x == r))]
    i = rng.integers(0, len(g), (10000, len(g)))
    return [round(float(q), 3) for q in np.percentile(k[i].sum(1) / np.maximum(n[i].sum(1), 1), (5, 95))]


def features(sets, lengths=LENGTHS):
    """{set: [take() result]} in parallel."""
    jobs = [((s, i), q[3], lengths) for s, Q in sets.items() for i, q in enumerate(Q)]
    with cf.ProcessPoolExecutor(8) as ex:
        got = dict(ex.map(take, jobs, chunksize=4))
    return {s: [got[s, i] for i in range(len(Q))] for s, Q in sets.items()}


class Library:
    def __init__(self):
        self.raga, self.F, self.S = X.dataset()
        with contextlib.redirect_stdout(None):
            self.v14 = B.load_models()
        self.F14 = []
        for r in rows_of(OUT_MANIFEST):
            with np.load(os.path.join(OUT_FEAT, r["feature_file"])) as d:
                self.F14.append(B.R_features(d["cents_gated"]))
                if (len(d["f0"]) - 1) * 512 / 22050 > MAX_CLIP_SECONDS:
                    stop("library clip longer than %d s: %s" % (MAX_CLIP_SECONDS, r["clip"]))

    def models(self, F, skip, keys):
        use = np.arange(len(self.raga)) != skip
        return {g: dict(zip(keys, (np.mean([F[i][k] for i in np.flatnonzero(use & (self.raga == g))], axis=0) for k in range(3)))) for g in sorted(set(self.raga.tolist()))}

    def answers(self, t, row):
        """{method: raga or None} of one accepted take."""
        out, keys = {}, ("pcd", "mean_up", "mean_down")
        for what, x, F in (("v1.5.0", t[0], list(zip(*self.F))), ("v1.4 (home beta)", t[1], self.F14)):
            out[what] = B.score(*x, self.cached(what, F, row, keys))["raga"]
        g, r = value(self.d7(t, row), self.raga)
        out["TDMS, R"] = g if r <= R else None
        return out

    def cached(self, what, F, row, keys):
        self.__dict__.setdefault("_m", {})
        if (what, row) not in self._m:
            self._m[what, row] = self.models(F, row, keys)
        return self._m[what, row]

    def d7(self, t, row):
        d = X.distances(t[2], self.S)
        if row >= 0:
            d[row] = np.inf
        return d


def controls(lib, sets, got):
    """Recorded counts must come back.  They were made without the input checks, so a refused take stops the full-length ones only if it was named."""
    for s, per in RECORDED.items():
        for sec, want in per.items():
            n = [0, 0, 0]
            for q, t in zip(sets[s], got[s]):
                if t[sec] is None:
                    f0, v, sa = q[3] if isinstance(q[3], tuple) else (*(lambda p: (p[0], ~np.isnan(p[0]), p[1]))(published(q[3])),)
                    k = None if sec == 360 else 1 + int(sec * 22050) // 512
                    g, r = value(lib.d7((0, 0, X.surface(f0[:k], v[:k], sa)), q[2]), lib.raga)
                else:
                    g, r = value(lib.d7(t[sec], q[2]), lib.raga)
                n[2 if r > R else int(g != q[0])] += 1
            if n != want:
                stop("control failed: TDMS on %s at %d s gives %s, recorded %s" % (s, sec, n, want))
    for s, want in RECORDED_V150.items():
        a = [lib.answers(t[360], q[2])["v1.5.0"] if t[360] else None for q, t in zip(sets[s], got[s])]
        n = [sum(x == q[0] for x, q in zip(a, sets[s])), sum(x not in (None, q[0]) for x, q in zip(a, sets[s])), sum(x is None for x in a)]
        if n != want:
            stop("control failed: v1.5.0 on %s gives %s, recorded %s" % (s, n, want))
    print("controls passed: every recorded count came back")


def known_table(sets, got, name):
    """{length: {set: [correct, wrong, no name (of these refused)]}} where name(set, i, length) gives a raga or None."""
    out = {}
    for sec in LENGTHS:
        out[sec] = {}
        for s, Q in sets.items():
            a = [name(s, i, sec) if got[s][i][sec] else None for i in range(len(Q))]
            out[sec][s] = [sum(x == q[0] for x, q in zip(a, Q)), sum(x not in (None, q[0]) for x, q in zip(a, Q)), sum(x is None for x in a), sum(t[sec] is None for t in got[s])]
    return out


def naming(O, got, name):
    """{length: share of accepted outside takes that get a name, with detail}."""
    rel, out = {r["raga"]: r["relative"] == "1" for r in rows_of(SPLIT)}, {}
    for sec in LENGTHS:
        ok = [i for i, t in enumerate(got) if t[sec]]
        a, g = {i: name(i, sec) for i in ok}, [O[i][0] for i in ok]
        hit = [a[i] is not None for i in ok]
        as_what = [x for x in a.values() if x]
        part = lambda k: "%d/%d" % (sum(h for h, r in zip(hit, g) if rel[r] == k), sum(rel[r] == k for r in g))
        out[sec] = dict(named=sum(hit), of=len(ok), refused=len(got) - len(ok), three_notes="%d/%d" % (sum(h for i, h in zip(ok, hit) if got[i][sec][3]), sum(bool(got[i][sec][3]) for i in ok)), share=round(float(np.mean(hit)), 4), interval=interval(hit, g), relatives=part(True), others=part(False),
                        as_what={x: as_what.count(x) for x in sorted(set(as_what))}, per_raga={r: "%d/%d" % (sum(h for h, x in zip(hit, g) if x == r), g.count(r)) for r in sorted(set(g))})
    return out


def show(title, named, kn=None):
    print("\n" + title)
    for sec, r in named.items():
        print("  %3d s  named %3d of %3d = %4.1f%% (5 to 95%%: %4.1f to %4.1f), refused %d; of takes with 3 steady notes %s; relatives %s, others %s; as %s" % (
            sec, r["named"], r["of"], 100 * r["share"], 100 * r["interval"][0], 100 * r["interval"][1], r["refused"], r["three_notes"], r["relatives"], r["others"], r["as_what"]))
    for sec, t in (kn or {}).items():
        print("  %3d s  our ragas, correct/wrong/no name (refused): %s" % (sec, "   ".join("%s: %d/%d/%d (%d)" % (s, *v) for s, v in t.items())))


def final_rule():
    """The committed final rule, or stop."""
    rel = os.path.relpath(FINAL, T.ROOT).replace("\\", "/")
    git = lambda *a: subprocess.run(["git", "-C", T.ROOT, *a], capture_output=True, text=True).stdout.strip()
    if not os.path.exists(FINAL) or not git("ls-files", rel) or git("status", "--porcelain", "--", rel, "scripts/sandbox_outside_ragas.py"):
        stop("the sealed half stays shut: no final rule committed, or it or this script has uncommitted changes")
    if any("outside_sealed" in x for x in os.listdir(T.RESULTS)):
        stop("the sealed half was already scored; it is scored once")
    with open(FINAL, encoding="utf-8") as fh:
        return json.load(fh)


def rule_cut(rule, sec):
    """Cut-off of the final rule at a length it gives, or interpolated between two of them (60 to 360 s)."""
    k = sorted(int(x) for x in rule["cut"])
    if sec not in k and not 60 < sec < 360:
        raise ValueError("no cut-off for %s s" % sec)
    return float(np.interp(sec, k, [rule["cut"][str(x)] for x in k]))


def main(mode):
    global LENGTHS
    from sandbox_tonic_test import _git_commit, _versions       # here: its imports read the local feature cache, which a fresh checkout lacks
    t0 = time.time()
    rule = final_rule() if mode == "sealed" else None
    if mode == "sealed":                                     # the gate is at 30, 60 and 360 s; the others are reported
        LENGTHS = (30, 60, 90, 120, 150, 180, 210, 240, 300, 360)
    lib, sets = Library(), known()
    got = features(sets, LENGTHS)
    controls(lib, sets, got)
    if mode == "check":
        return print("%.0f s" % (time.time() - t0))
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_outside_" + mode))
    os.makedirs(d)                                          # before opening, so that an opening leaves a trace even if the run breaks
    dev = outside("development")
    Gd = features({"dev": [(*o[:2], -1, o[2]) for o in dev]}, LENGTHS)["dev"]
    O, G = dev, Gd
    if mode == "sealed":
        O = outside("sealed")
        G = features({"sealed": [(*o[:2], -1, o[2]) for o in O]}, LENGTHS)["sealed"]
    res = {}
    once = {(i, sec): lib.answers(t[sec], -1) for i, t in enumerate(G) for sec in LENGTHS if t[sec]}
    mine = {(s, i, sec): lib.answers(got[s][i][sec], q[2]) for s, Q in sets.items() for i, q in enumerate(Q) for sec in LENGTHS if got[s][i][sec]}
    for m in ("TDMS, R", "v1.5.0", "v1.4 (home beta)"):
        res[m] = dict(outside=naming(O, G, lambda i, sec: once[i, sec][m]), ours=known_table(sets, got, lambda s, i, sec: mine[s, i, sec][m]))
        show(m, res[m]["outside"], res[m]["ours"])
    for what, file in (("first 6 minutes", "manifest_v160_candidate.csv"), ("complete", "manifest_v160_full_candidate.csv")):
        rows, more = [r for r in rows_of(os.path.join(T.ROOT, "docs", "benchmark", file)) if r["source_group"] == "saraga_av"], []
        for r in rows:
            p = os.path.join(T.ROOT, "pcd_results", r["feature_dir"], r["feature_file"])
            if V.sha256(p) != r["feature_sha256"]:
                stop("integrity check failed: " + p)
            with np.load(p) as z:
                more.append(np.sqrt(X.surface(z["f0"], z["voiced_flag"].astype(bool), float(z["sa_hz"]))).ravel())
        S93, r93 = np.concatenate([lib.S, more]), np.array(lib.raga.tolist() + [r["raga_label"] for r in rows])
        v = {(i, sec): value(X.distances(t[sec][2], S93), r93) for i, t in enumerate(G) for sec in LENGTHS if t[sec]}
        res["TDMS, R, 93 clips, " + what] = r = dict(outside=naming(O, G, lambda i, sec: v[i, sec][0] if v[i, sec][1] <= R else None))
        show("TDMS, R, library of 93 (%s)" % what, r["outside"])

    # the two calibrated rules of section 4, on the development half only
    N = np.array([np.sqrt(t[360][2]).ravel() for t in Gd if t[360]])
    Nr, Ns = [np.array([o[k] for o, t in zip(dev, Gd) if t[360]]) for k in (0, 1)]
    def val(kind, t, row, raga, singer):
        none = X.distances(t[2], N)[(Nr != raga) & (Ns != (singer or ""))] if kind == "B" else None
        return value(lib.d7(t, row), lib.raga, none)
    base = {sec: sum(v[0] for v in t.values()) for sec, t in res["TDMS, R"]["ours"].items()}
    fits = {}
    for kind in ("A", "B"):
        v = {(i, sec): val(kind, t[sec], -1, O[i][0], O[i][1]) for i, t in enumerate(G) for sec in LENGTHS if t[sec]}
        k = {(s, i, sec): val(kind, got[s][i][sec], q[2], q[0], q[1]) for s, Q in sets.items() for i, q in enumerate(Q) for sec in LENGTHS if got[s][i][sec]}
        if mode == "sealed":
            if rule["kind"] != kind:
                continue
            cut = {sec: rule_cut(rule, sec) for sec in LENGTHS}
        else:
            cut = {sec: cutoff([x[1] for (i, q), x in v.items() if q == sec]) for sec in LENGTHS}
        r = dict(cut=cut, outside=naming(O, G, lambda i, sec: v[i, sec][0] if v[i, sec][1] <= cut[sec] else None),
                 ours=known_table(sets, got, lambda s, i, sec: k[s, i, sec][0] if k[s, i, sec][1] <= cut[sec] else None))
        r["loss"] = {sec: round(1 - sum(x[0] for x in t.values()) / base[sec], 4) for sec, t in r["ours"].items()}
        if mode == "dev":
            r["other_ragas_cut"] = {}
            for sec in LENGTHS:
                n = 0
                for g in sorted({o[0] for o in O}):
                    c = cutoff([x[1] for (i, q), x in v.items() if q == sec and O[i][0] != g])
                    n += sum(x[1] <= c for (i, q), x in v.items() if q == sec and O[i][0] == g)
                r["other_ragas_cut"][sec] = [n, sum(q == sec for _, q in v)]
        r["meets_every_condition"] = {sec: bool(r["outside"][sec]["named"] <= MAX_NAMED * r["outside"][sec]["of"] and r["loss"][sec] <= MAX_LOSS
                                                and (mode == "sealed" or r["other_ragas_cut"][sec][0] <= MAX_NAMED * r["other_ragas_cut"][sec][1])) for sec in LENGTHS}
        fits[kind] = r
        show("Rule %s, cut-offs %s" % (kind, {s: round(c, 4) for s, c in cut.items()}), r["outside"], r["ours"])
        print("  right names lost against R: %s (of %s); named with the cut-off set on the other ragas: %s; meets every condition: %s" % (r["loss"], base, r.get("other_ragas_cut"), r["meets_every_condition"]))
    res["calibrated"] = fits
    if mode == "sealed":
        r = fits[rule["kind"]]["outside"]
        res["gate"] = {s: bool(r[s]["named"] <= MAX_NAMED * r[s]["of"]) for s in rule["gate_lengths"]}
        print("\nGATE, at most 5%% named at each of %s s: %s -> %s" % (rule["gate_lengths"], res["gate"], "PASSED" if all(res["gate"].values()) else "FAILED"))
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(result=res, R=R, limits=[MAX_NAMED, MAX_LOSS], commit=_git_commit(), versions=_versions()), fh, indent=1, default=str, ensure_ascii=False)
    print("\nartifacts: %s  (%.0f s)" % (d, time.time() - t0))


if __name__ == "__main__":
    if sys.argv[1:] not in (["check"], ["dev"], ["sealed"]):
        raise SystemExit(__doc__)
    main(sys.argv[1])
