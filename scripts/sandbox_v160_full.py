"""
Complete Saraga Audiovisual recordings instead of their first 6 minutes.  Rules: docs/research/TONIC/DATASET_V160_DRAFT.md section 6.

    python scripts/sandbox_v160_full.py extract    pitch, one file per 360 s window; resumes where it stopped
    python scripts/sandbox_v160_full.py build      joined features and the candidate manifest
    python scripts/sandbox_v160_full.py score      the three libraries
"""
import os
import sys

if __name__ == "__main__":
    for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(_k, "1" if sys.argv[1:] == ["extract"] else "8")      # inherited by the worker processes

import concurrent.futures as cf
import csv
import json
import time

import librosa
import numpy as np
import soundfile as sf

import beta_recognize as B
import fast_pyin
import sandbox_better_scores as X
import sandbox_tonic_common as T
import v150_models as V
from build_dataset_v140 import OUT_FEAT, OUT_MANIFEST, gate_by_hand, rows_of
from build_dataset_v160 import CONTRADICTED, MANIFEST, clips
from fetch_saraga_audiovisual import OUT as AUDIO
from feature_constants import FEATURE_VERSION_V140
from sandbox_saraga_av_test import CACHE, REPEATED, TABLE
from sandbox_tdms_relative import ratio
from sandbox_tonic_test import _git_commit, _versions, stop
from sandbox_v150_robustness import GROUPS, answer, score as v150_score
from sandbox_v160_growth import OLD_SONG

WINDOW = B.MAX_DURATION_SEC
WORKERS = 12
PARTS = os.path.join(T.ROOT, "pcd_results", "saraga_av_full")
OUT = os.path.join(T.ROOT, "pcd_results", "features_v16_full")
NEW_MANIFEST = os.path.join(T.ROOT, "docs", "benchmark", "manifest_v160_full_candidate.csv")
R_RUN = os.path.join(T.RESULTS, "run_20270101_190239_tdms_relative", "result.json")


def full():
    """{clip: (table row, row of the complete voice file, number of windows)} of the 25."""
    src = {(r["raga"], r["singer"], r["title"]): r for r in rows_of(os.path.join(AUDIO, "fetched.csv")) if "vocal" in r["entry"].split("/")[-1].lower()}
    out = {}
    for t in rows_of(TABLE):
        s = src[(t["raga"], t["singer"], t["title"])]
        out[t["clip"]] = t, s, int(np.ceil(sf.info(os.path.join(AUDIO, s["file"])).duration / WINDOW))
    if len(out) != 25 or not all(t["settled"] == "True" for t, _, _ in out.values()):
        stop("expected 25 recordings with a settled Sa")
    return out


def part(clip, k):
    return os.path.join(PARTS, "%s__w%02d.npz" % (clip, k))


def check_hash(job):
    path, want = job
    return path if V.sha256(path) != want else None


def one(job):
    clip, path, k = job
    t0 = time.time()
    y, sr = librosa.load(path, sr=B.SR, offset=k * WINDOW, duration=WINDOW)
    f0, voiced, _ = fast_pyin.pyin(y, fmin=B.FMIN, fmax=B.FMAX, sr=sr)
    tmp = part(clip, k)[:-4] + ".tmp.npz"
    np.savez_compressed(tmp, f0=f0, voiced_flag=voiced)
    os.replace(tmp, part(clip, k))
    return clip, k, time.time() - t0


def extract():
    F = full()
    os.makedirs(PARTS, exist_ok=True)
    with cf.ThreadPoolExecutor(4) as ex:
        bad = [b for b in ex.map(check_hash, [(os.path.join(AUDIO, s["file"]), s["sha256"]) for _, s, _ in F.values()]) if b]
    if bad:
        stop("file changed: %s" % bad)
    jobs = [(c, os.path.join(AUDIO, s["file"]), k) for c, (_, s, n) in F.items() for k in range(n)]
    todo = [j for j in jobs if not os.path.exists(part(j[0], j[2]))]
    print("25 files match their SHA-256; %d windows, %d to do" % (len(jobs), len(todo)), flush=True)
    with cf.ProcessPoolExecutor(WORKERS) as ex:
        for i, f in enumerate(cf.as_completed([ex.submit(one, j) for j in todo]), 1):
            print("%3d/%d  %s window %d  %.0f s" % (i, len(todo), *f.result()), flush=True)


def joined(clip, n):
    """(f0, voiced) of the whole recording, a silent gap between windows; window 1 must equal the cached first 6 minutes."""
    f0, voiced = [], []
    for k in range(n):
        with np.load(part(clip, k)) as d:
            if k == 0:
                with np.load(os.path.join(CACHE, clip + ".npz")) as z:
                    if not (np.array_equal(d["f0"], z["f0"], equal_nan=True) and np.array_equal(d["voiced_flag"], z["voiced_flag"])):
                        stop("window 1 differs from the first 6 minutes: " + clip)
            else:
                f0.append(np.full(X.LAG, np.nan))
                voiced.append(np.zeros(X.LAG, bool))
            f0.append(d["f0"])
            voiced.append(d["voiced_flag"].astype(bool))
    return np.concatenate(f0), np.concatenate(voiced)


def build():
    if os.path.exists(OUT) or os.path.exists(NEW_MANIFEST):
        stop("output already exists; never overwritten")
    F, rows = full(), rows_of(MANIFEST)
    os.makedirs(OUT)
    new = {}
    for c, (t, s, n) in F.items():
        sa, (f0, voiced) = float(t["sa"]), joined(c, n)
        keep, cents = T.gate_repaired(f0, sa, voiced)
        if not np.array_equal(keep, gate_by_hand(f0, sa, voiced)):
            stop("the two gate versions differ on " + c)
        share = keep.sum() / max(int(voiced.sum()), 1)
        if keep.sum() < V.MIN_FRAMES or share < B.MIN_GATING:
            stop("too little steady singing: " + c)
        name, per = c + "__v14.npz", []
        for k in range(n):
            a = k * (15504 + X.LAG)
            v, q = voiced[a:a + 15504], keep[a:a + 15504]
            per.append("%.0f/%.0f" % (100 * v.mean(), 100 * q.sum() / max(v.sum(), 1)))
        np.savez_compressed(os.path.join(OUT, name), feature_version=FEATURE_VERSION_V140, raga=t["raga"], sa_hz=sa, sa_source="drone", gate="repaired", f0=f0,
                            voiced_flag=voiced, cents_gated=cents[keep], gating_ratio=share, window_size=T.WINDOW, drift_threshold=T.DRIFT,
                            voiced_ratio_threshold=T.VOICED, windows=n)
        new[c] = dict(seed_file="G: saraga_audiovisual/" + s["file"], seed_size=s["bytes"], seed_sha256=s["sha256"], source_entry=s["entry"],
                      label_note="raw stage microphone track; complete, %d windows of %d s" % (n, WINDOW), feature_dir=os.path.basename(OUT), feature_file=name,
                      feature_sha256=V.sha256(os.path.join(OUT, name)), extractor="sandbox_v160_full.py")
        print("%-45s %-17s %5.1f min, kept %6d frames; voiced/kept %% per window: %s" % (c, t["raga"], len(f0) * X.HOP / 60, keep.sum(), " ".join(per)))
    got = [dict(r, **new[r["clip"]]) if r["source_group"] == "saraga_av" else r for r in rows]
    if [r["clip"] for r in got if r["feature_dir"] == os.path.basename(OUT)] != [r["clip"] for r in rows if r["clip"] in F and r["clip"] not in CONTRADICTED]:
        stop("the 24 recordings of the candidate were not all replaced")
    with open(NEW_MANIFEST, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(got)
    print("window 1 equal to the cached first 6 minutes in all 25; manifest: %d clips" % len(got))


def both_lengths():
    """{"first 6 min": ..., "complete": ...}, each {clip: (raga, song, features, surface)} of the 25."""
    out, want = {"first 6 min": {}, "complete": {}}, {r["clip"]: r["feature_sha256"] for r in rows_of(NEW_MANIFEST)}
    for t in rows_of(TABLE):
        song = OLD_SONG[t["title"]] if (t["raga"], t["title"]) in REPEATED else t["title"]
        p, sa = os.path.join(OUT, t["clip"] + "__v14.npz"), float(t["sa"])
        if t["clip"] in want and V.sha256(p) != want[t["clip"]]:
            stop("integrity check failed: " + p)
        for what, path in (("first 6 min", os.path.join(CACHE, t["clip"] + ".npz")), ("complete", p)):
            with np.load(path) as d:
                f0, voiced = d["f0"], d["voiced_flag"].astype(bool)
            keep, c = T.gate_repaired(f0, sa, voiced)
            out[what][t["clip"]] = t["raga"], song, V.features(c[keep]), X.surface(f0, voiced, sa)
    return out


def external():
    """sandbox_better_scores.external(), same numbers; each recording is read once and the zip file's contents list once, not hundreds of times."""
    import contextlib
    import functools
    import types
    import zipfile

    import sandbox_external_common as E
    read, module = E.read, E.zipfile
    with zipfile.ZipFile(E.ZIP) as z:
        E.zipfile, E.read = types.SimpleNamespace(ZipFile=lambda path: contextlib.nullcontext(z)), functools.lru_cache(2)(lambda p: read(dict(path=p)))
        cached = E.read
        E.read = lambda e: cached(e["path"])
        try:
            return X.external()
        finally:
            E.zipfile, E.read = module, read


def judge(x, s, true, raga, F, S, use, names, cut):
    """One clip against one library: {method: (outcome, first, lead of the true raga, named with it removed)}."""
    out = {}
    M = [np.array([f[use & (raga == g)].mean(0) for g in names]) for f in F]
    rest = [g for g in names if g != true]
    M_ = [np.array([f[use & (raga == g)].mean(0) for g in rest]) for f in F]
    for k, fn in (("v1.5.0", v150_score), ("BC", X.bc_score)):
        v, t = fn(x, M), names.index(true)
        a = answer(v, names, true)
        out[k] = (a[0] if k == "v1.5.0" else None, a[1], float(v[t] - np.delete(v, t).max()), answer(fn(x, M_), rest, true)[0] != "unknown" if k == "v1.5.0" else None)
    lib, lib_raga = S[use], raga[use]
    (first, r), (_, gone) = ratio(s, true, lib_raga, lib)
    d = X.distances(s, lib)
    out["TDMS"] = ("unknown" if r > cut else "correct" if first == true else "wrong", first, float(np.log(d[lib_raga != true].min() / d[lib_raga == true].min())), gone <= cut)
    return out


def score():
    with open(R_RUN, encoding="utf-8") as fh:
        cut = json.load(fh)["cut"]["R"]
    raga, F, S = X.dataset()
    n, names = len(raga), sorted(set(raga.tolist()))
    group = {r["clip"]: r["song_group"] for r in rows_of(GROUPS)}
    mine = [group[r["clip"]] for r in rows_of(OUT_MANIFEST)]
    both = both_lengths()
    libs, song = {"69": (raga, F, S)}, np.array(["-"] * n + [v[1] for c, v in both["complete"].items() if c not in CONTRADICTED])
    for what, x in both.items():
        x = [v for c, v in x.items() if c not in CONTRADICTED]
        libs["69 + " + what] = (np.array(raga.tolist() + [v[0] for v in x]), [np.concatenate([f, np.array([v[2][i] for v in x])]) for i, f in enumerate(F)],
                                np.concatenate([S, np.array([np.sqrt(v[3]).ravel() for v in x])]))
    if len(song) != 93 or [r["clip"] for r, _ in clips() if r["source_group"] == "saraga_av"] != [c for c in both["complete"] if c not in CONTRADICTED]:
        stop("the 24 added recordings are not those of the candidate")
    Q69 = [(raga[i], [f[i] for f in F], S[i].reshape(X.BINS, X.BINS) ** 2, i) for i in range(n)]
    Q62 = [(*x, -1) for x in external()]
    runs = {}
    for lib, (g, f, s) in libs.items():
        for what, Q in (("69", Q69), ("62", Q62)):
            runs[what, lib] = [judge(x, su, str(t), g, f, s, (np.arange(len(g)) != i) & ((i < 0) | (song[:len(g)] != (mine[i] if i >= 0 else ""))), names, cut) for t, x, su, i in Q]
    for what, x in both.items():
        runs["25", what] = [judge(v[2], v[3], v[0], raga, F, S, np.ones(n, bool), names, cut) for v in x.values()]
    truth = {"69": raga.tolist(), "62": [q[0] for q in Q62], "25": [v[0] for v in both["complete"].values()]}

    def table(key):
        out = {}
        for k in ("v1.5.0", "BC", "TDMS"):
            a = [r[k] for r in runs[key]]
            out[k] = dict(first=sum(x[1] == t for x, t in zip(a, truth[key[0]])), lead=float(np.median([x[2] for x in a])))
            if k != "BC":
                out[k].update(cwu=[sum(x[0] == o for x in a) for o in ("correct", "wrong", "unknown")], removed=int(sum(x[3] for x in a)))
        return out

    got = {k: table(k) for k in runs}
    six = "69 + first 6 min"
    for key, first, v, t, gone in ((("69", "69"), [48, 61, 64], [33, 4, 32], [47, 1, 21], 21), (("69", six), [49, 62, 65], [33, 2, 34], [49, 1, 19], 17),
                                   (("62", "69"), [46, 59, 58], [22, 3, 37], [48, 1, 13], 16), (("62", six), [39, 58, 60], [24, 5, 33], [48, 0, 14], 13),
                                   (("25", "first 6 min"), [21, 21, 23], [16, 0, 9], [20, 0, 5], 3)):
        g = got[key]
        have = [g[k]["first"] for k in g], g["v1.5.0"]["cwu"], g["TDMS"]["cwu"], g["TDMS"]["removed"]
        if have != (first, v, t, gone):
            stop("control failed on %s: %s, expected %s" % (key, have, (first, v, t, gone)))
    print("controls passed: every recorded count came back\n")
    for key, g in got.items():
        for k, r in g.items():
            print("%s clips, %-18s %-7s first %2d  correct/wrong/UNKNOWN %-13s named with raga removed %-5s median lead %.4f" % (*key, k, r["first"], r.get("cwu", "-"), r.get("removed", "-"), r["lead"]))
    pairs = {}
    print()
    for what, a, b in (("69", "69", "69 + complete"), ("69", six, "69 + complete"), ("62", "69", "69 + complete"), ("62", six, "69 + complete"), ("25", "first 6 min", "complete")):
        for k in ("v1.5.0", "BC", "TDMS"):
            A_, B_, t = [r[k] for r in runs[what, a]], [r[k] for r in runs[what, b]], truth[what]
            d = np.array([y[2] - x[2] for x, y in zip(A_, B_)])
            pairs["%s: %s -> %s, %s" % (what, a, b, k)] = p = dict(
                gained_lost_p=X.sign_test([x[1] == g for x, g in zip(B_, t)], [x[1] == g for x, g in zip(A_, t)]), up=int((d > 1e-12).sum()), down=int((d < -1e-12).sum()), median_change=float(np.median(d)),
                per_raga={g: [sum(x[1] == g == h for x, h in zip(z, t)) for z in (A_, B_)] + [t.count(g)] for g in names})
            print("%s clips, %s -> %s, %-7s first gained %d lost %d p %.3f; lead up %d down %d, median change %+.4f" % (what, a, b, k, *p["gained_lost_p"], p["up"], p["down"], p["median_change"]))
            print("      ", p["per_raga"])
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_v160_full"))
    os.makedirs(d)
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(tables={", ".join(k): v for k, v in got.items()}, changes=pairs, clips={", ".join(k): v for k, v in runs.items()}, R=cut, commit=_git_commit(), versions=_versions()),
                  fh, indent=1, default=str)
    print("artifacts:", d)


if __name__ == "__main__":
    {"extract": extract, "build": build, "score": score}[sys.argv[1]]()
