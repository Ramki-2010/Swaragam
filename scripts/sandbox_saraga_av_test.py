"""
v1.5.0, the beta's v1.4 models, and the two scores of BETTER_SCORES.md on Saraga Audiovisual recordings.  Rules: docs/research/TONIC/UNSEEN_TEST_2.md.

    python scripts/sandbox_saraga_av_test.py prepare    Sa, pitch, overlap with our clips; no raga score
    python scripts/sandbox_saraga_av_test.py score      once
"""
import concurrent.futures as cf
import csv
import hashlib
import json
import os
import subprocess
import sys
import time

import numpy as np

import beta_recognize as B
import sandbox_better_scores as X
import sandbox_tonic_common as T
import sandbox_tonic_drone as D
import v150_models as V
from build_dataset_v140 import OUT_FEAT, OUT_MANIFEST, rows_of
from fetch_saraga_audiovisual import OUT as AUDIO
from sandbox_external_common import HOP, LAG_MIN, STEP, onehot
from sandbox_tonic_test import _git_commit, _versions, stop

HEADS = os.path.join(AUDIO, "first_6_min")                         # the first 365 s of each; the extractor and drone method read 360
CACHE = os.path.join(T.ROOT, "pcd_results", "saraga_av")          # gitignored; Sa values stay local
TABLE = os.path.join(CACHE, "prepared.csv")
LEFT_OUT = "Sri VIshwanatham Bhaje"                               # fourteen ragas
REPEATED = {("Abhogi", "Nannu Brova"), ("Kalyani", "Vanajaksha Ninne"), ("Saveri", "Sarasuda"), ("Thodi", "Koluvamaragada"),
            ("Shankarabharanam", "Pullum Silambine")}
DOUBTFUL = "sandhyaramaswamy__gatineeye"                          # labelled Thodi, catalogued in Sahana
SAME = 0.5


def recordings():
    """[(clip name, voice row, mix row)] of the 25, every file's hash checked."""
    by = {}
    for r in rows_of(os.path.join(HEADS, "fetched.csv")):
        x, slot = by.setdefault((r["raga"], r["singer"], r["title"]), {}), "voice" if "vocal" in r["entry"].split("/")[-1].lower() else "mix"
        if slot in x:
            stop("two %s files: %s" % (slot, r["entry"]))
        x[slot] = r
    if len(by) != 26 or any(len(v) != 2 for v in by.values()):
        stop("expected 26 recordings with a voice track and a mix each, have %s" % sorted(map(len, by.values())))
    if not any(k[2] == "Gati Neeye" for k in by) or sum(k[2] != LEFT_OUT for k in by) != 25 or sum((k[0], k[2]) in REPEATED for k in by) != 5:
        stop("the left-out piece or the 5 repeated songs were not found by title")
    return [("%s__%s" % tuple(x["voice"]["file"].split("__")[1:3]), x["voice"], x["mix"]) for k, x in sorted(by.items()) if k[2] != LEFT_OUT]


def work(job):
    name, voice, mix = job
    for r in (voice, mix):
        h = hashlib.sha256()
        with open(os.path.join(HEADS, r["file"]), "rb") as fh:
            while b := fh.read(1 << 20):
                h.update(b)
        if h.hexdigest() != r["sha256"]:
            raise RuntimeError("STOP: file changed: " + r["file"])
    f0, voiced = B.extract(os.path.join(HEADS, voice["file"]))
    return f0, voiced, D.profile((name, os.path.join(HEADS, mix["file"])))[1]


def nearest(f0):
    """(share, clip) of our clip whose melody matches best when aligned; sandbox_external_common.overlap for our own pitch."""
    X, best = onehot(f0, HOP), (0, "")
    for r in rows_of(OUT_MANIFEST):
        with np.load(os.path.join(OUT_FEAT, r["feature_file"])) as d:
            Y = onehot(d["f0"], HOP)
        n = 1 << int(np.ceil(np.log2(X.shape[1] + Y.shape[1])))
        c = lambda A, B_: np.fft.irfft((np.fft.rfft(A, n) * np.conj(np.fft.rfft(B_, n))).sum(0), n)
        hit, both = c(X, Y), c(X.sum(0, keepdims=True), Y.sum(0, keepdims=True))
        best = max(best, (float(np.where(both * STEP >= LAG_MIN, hit / np.maximum(both, 1), 0).max()), r["clip"]))
    return best


def committed():
    g = lambda *a: subprocess.run(["git", "-C", T.ROOT, *a], capture_output=True, text=True).stdout.splitlines()
    mine = ["docs/research/TONIC/UNSEEN_TEST_2.md", "scripts/sandbox_saraga_av_test.py"]
    if [x for x in g("status", "--porcelain", "--", *mine, "scripts", "docs") if not x.startswith("??")] or len(g("ls-files", "--", *mine)) != 2:
        stop("rules or scripts not committed")


def prepare():
    committed()
    if os.path.exists(CACHE):
        stop(CACHE + " exists; never overwritten")
    R = recordings()
    with cf.ProcessPoolExecutor(6) as ex:
        got = list(ex.map(work, R))
        near = list(ex.map(nearest, [g[0] for g in got]))
    os.makedirs(CACHE)
    np.savez(os.path.join(D.OUT, "profiles_saraga_av.npz"), names=np.array([r[0] for r in R]), P=np.array([g[2] for g in got]),
             ref=np.full(len(R), np.nan))
    _, X, r0, clean = D.dev_model()
    sa, margin, _ = D.measure(D.load("saraga_av")[1], D.fit(X, r0, clean))
    rows = []
    for (name, v, _), (f0, voiced, _), s, m, n in zip(R, got, sa, margin, near):
        np.savez_compressed(os.path.join(CACHE, name + ".npz"), f0=f0, voiced_flag=voiced)
        keep, _ = T.gate_repaired(f0, float(s), voiced)
        if keep.sum() >= V.MIN_FRAMES:
            V.features(T.gate_repaired(f0, float(s), voiced)[1][keep])          # raises here rather than during the one scoring run
        rows.append(dict(clip=name, raga=v["raga"], singer=v["singer"], title=v["title"], file=v["file"], sa=repr(float(s)), margin=round(float(m), 3),
                         settled=bool(m >= D.SETTLED), voiced=round(float(voiced.mean()), 3), kept=int(keep.sum()),
                         ratio=round(float(keep.sum() / max(voiced.sum(), 1)), 3), minutes=round(len(f0) * HOP / 60, 1),
                         match=round(n[0], 3), match_clip=n[1], repeated=(v["raga"], v["title"]) in REPEATED))
        print({k: rows[-1][k] for k in ("clip", "sa", "margin", "voiced", "kept", "ratio", "minutes", "match")})
    with open(TABLE, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for s in sorted({r["singer"] for r in rows}):
        x = [r for r in rows if r["singer"] == s]
        if len(x) > 2:
            stop("more than two recordings of " + s)
        if len(x) == 2:
            print("same singer, Sa apart by %4.0f cents: %s" % (abs(float(T.fold(1200 * np.log2(float(x[0]["sa"]) / float(x[1]["sa"]))))), s))
    print("not settled, left out:", [r["clip"] for r in rows if not r["settled"]])
    print("repeated songs %d of 5; settled %d of %d; possible copies: %s" % (sum(r["repeated"] for r in rows), sum(r["settled"] for r in rows), len(rows),
                                                                      [r["clip"] for r in rows if r["match"] >= SAME]))


def wilson(k, n, z=1.96):
    p, d = k / n, 1 + z * z / n
    h = z * np.sqrt(p * (1 - p) / n + z * z / 4 / n / n)
    return (p + z * z / 2 / n - h) / d, (p + z * z / 2 / n + h) / d


def score():
    committed()
    if any("saraga_av_test" in x for x in os.listdir(T.RESULTS)):
        stop("already scored; this test is run once")
    rows = [r for r in rows_of(TABLE) if r["settled"] == "True" and float(r["match"]) < SAME]
    if DOUBTFUL not in {r["clip"] for r in rows_of(TABLE)}:
        stop("the doubtful clip is not in the table under its expected name")
    left = [r["clip"] for r in rows_of(TABLE) if r["clip"] not in {x["clip"] for x in rows}]
    print("left out:", left)
    new, old = V.load(), B.load_models()
    raga, F, S = X.dataset()
    names = sorted(set(raga.tolist()))
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_saraga_av_test"))
    os.makedirs(d)                                  # before any score is shown: a crash does not allow a second run
    out = []
    for r in rows:
        with np.load(os.path.join(CACHE, r["clip"] + ".npz")) as z:
            f0, voiced = z["f0"], z["voiced_flag"]
        sa = float(r["sa"])
        keep, c = T.gate_repaired(f0, sa, voiced)
        ok = keep.sum() >= V.MIN_FRAMES and keep.sum() / max(voiced.sum(), 1) >= B.MIN_GATING
        a = V.score(c[keep], new) if ok else None
        b = B.recognise_pitch(f0, voiced, sa, old)
        two = X.firsts(V.features(c[keep]), X.surface(f0, voiced, sa), raga, F, S, np.ones(len(raga), bool), names) if ok else {}
        rec = dict(clip=r["clip"], raga=r["raga"], singer=r["singer"], repeated=r["repeated"] == "True")
        for arm, x in (("v1.5.0", a), ("v1.4", b if "ranking" in b else None)):
            first = x["ranking"][0][0] if x else "-"
            rec[arm] = "refused" if not x else "unknown" if x["tier"] == "UNKNOWN" else "correct" if first == r["raga"] else "wrong"
            rec[arm + " first"], rec[arm + " margin"] = first, round(x["margin"], 5) if x else None
        if ok and two["v1.5.0"][0] != rec["v1.5.0 first"]:
            stop("the two v1.5.0 scorers disagree on " + r["clip"])
        for arm in ("BC", "TDMS"):
            rec[arm + " first"] = two[arm][0] if ok else "-"
        out.append(rec)
        print("%-46s %-17s v1.5.0 %-8s %-17s v1.4 %-8s %-17s BC %-17s TDMS %s" % (r["clip"], r["raga"], rec["v1.5.0"], rec["v1.5.0 first"], rec["v1.4"], rec["v1.4 first"], rec["BC first"],
              rec["TDMS first"]))
    res = {}
    for arm in ("v1.5.0", "v1.4", "BC", "TDMS"):
        for what, x in (("all", out), ("song not in our 69", [r for r in out if not r["repeated"]]),
                        ("without the doubtful label", [r for r in out if r["clip"] != DOUBTFUL])):
            k = sum(r[arm + " first"] == r["raga"] for r in x)
            lo, hi = wilson(k, len(x))
            n = [sum(r.get(arm) == s for r in x) for s in ("correct", "wrong", "unknown", "refused")]
            res[arm + ", " + what] = dict(n=len(x), cwur=n, first=k, interval=[float(lo), float(hi)])
            print("%-6s %-26s correct/wrong/UNKNOWN/refused %s, right raga first %d of %d (95%% %.0f-%.0f%%)" % (arm, what, n, k, len(x), 100 * lo, 100 * hi))
        res[arm + " per raga"] = {g: [sum(r[arm + " first"] == g for r in out if r["raga"] == g), sum(r["raga"] == g for r in out)] for g in sorted(new)}
        print("       right raga first of n:", res[arm + " per raga"])
        if arm != "v1.5.0":
            res[arm + " against v1.5.0"] = X.sign_test([r[arm + " first"] == r["raga"] for r in out], [r["v1.5.0 first"] == r["raga"] for r in out])
            net = {}
            for r in out:
                net[r["singer"]] = net.get(r["singer"], 0) + (r[arm + " first"] == r["raga"]) - (r["v1.5.0 first"] == r["raga"])
            res[arm + " against v1.5.0, singers"] = s = X.sign_test([v > 0 for v in net.values()], [v < 0 for v in net.values()])
            a, b = (sum(r[k + " first"] == r["raga"] for r in out) for k in (arm, "v1.5.0"))
            print("       against v1.5.0, recordings gained, lost, p: %d, %d, %.3f; singers: %d, %d, %.3f -> %s" % (
                *res[arm + " against v1.5.0"], *s, "confirmed" if s[2] < .05 and s[0] > s[1] else "consistent" if a > b else "not confirmed"))
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(summary=res, clips=out, left_out=left, commit=_git_commit(), versions=_versions()), fh, indent=1, default=str)
    print("artifacts:", d)


if __name__ == "__main__":
    {"prepare": prepare, "score": score}[sys.argv[1]]()
