"""
Unseen recordings: is the spread histogram (S72) still steadier than the current one (B72)?
Rules: docs/research/TONIC/UNSEEN_TEST.md.  In memory; writes one folder under "Tonic results/".
"""
import concurrent.futures as cf
import csv
import json
import os
import subprocess
import time

import numpy as np

import sandbox_external_common as X
import sandbox_tonic_bins as B
import sandbox_tonic_common as T
from build_dataset_v140 import OUT_FEAT, OUT_MANIFEST, rows_of
from sandbox_tonic_test import DYAD_WEIGHT, EPS, PCD_WEIGHT, _git_commit, _versions, decide, feature_fingerprint, sha256, stop

ARMS, DELTAS, DRAWS, SEED = ("B72", "S72"), (3, 9), 200, 0
MIN_FRAMES = 200                          # as build_dataset_v140.py
RULES = "docs/research/TONIC/UNSEEN_TEST.md"
MINE = [RULES, "scripts/sandbox_external_test.py", "scripts/sandbox_external_common.py"]
DATA = {}
SONGS = ("Sri_Raghuvara_Sugunalaya", "Evarura", "Sarasuda", "Sarasuda_Ninne", "Vanajakshiro", "Dasarathi_Ni",
         "Varnam_Eranapai_Inta", "Sariyevaramma")          # songs also in our 69, by another performance


def check_tree():
    """Tracked files unmodified and this test committed; other untracked files are recorded, not blocked."""
    g = lambda *a: subprocess.run(["git", "-C", T.ROOT, *a], capture_output=True, text=True).stdout.splitlines()
    st = g("status", "--porcelain")
    if [x for x in st if not x.startswith("??")] or len(g("ls-files", "--", *MINE)) != len(MINE):
        stop("tracked files modified, or the rules and scripts are not committed")
    return st


def evaluate(train, raga, test, names, arm):
    n, sh, sd = B.ARMS[arm]
    pack = lambda cs: [np.array(v) for v in zip(*((f[0], np.concatenate([f[1].ravel(), f[2].ravel()]))
                                                  for f in (B.feature(c, n, sh, sd) for c in cs)))]
    P, D = pack(train)
    Q, E = pack(test)
    M = np.array([P[raga == r].mean(0) for r in names])
    w = B.weights(M, n)
    x, Y = Q * w, M * w
    x, Y = x / (x.sum(1, keepdims=True) + EPS), Y / (Y.sum(1, keepdims=True) + EPS)
    return PCD_WEIGHT * x @ Y.T + DYAD_WEIGHT * 0.5 * E @ np.array([D[raga == r].mean(0) for r in names]).T


def init(data):
    DATA.update(data)


def one(job):
    models, shift = job
    k = len(DATA["raga"])
    mv = lambda cs, s: [np.mod(c - d, 1200) for c, d in zip(cs, s)]
    out = {}
    for a in ARMS:
        S = evaluate(mv(DATA[models], shift[:k]), DATA["raga"], mv(DATA["test"], shift[k:]), DATA["names"], a)
        out[a] = [(DATA["names"][int(np.argmax(s))], decide(dict(zip(DATA["names"], s)), t)[3])
                  for s, t in zip(S, DATA["truth"])]
    return out


def main():
    t0, untracked, fp = time.time(), check_tree(), feature_fingerprint()
    skip = set(X.our_mbids())
    rows, stored = rows_of(OUT_MANIFEST), {c["clip"]: c for c in T.load_clips()}
    E = [e for e in X.entries() if e["mbid"] not in skip]
    if len(E) != 62:
        stop("expected 62 unseen recordings")
    raga, new, old = np.array([r["raga_label"] for r in rows]), [], []
    for r in rows:
        p = os.path.join(OUT_FEAT, r["feature_file"])
        if sha256(p) != r["feature_sha256"]:
            stop("feature file changed: " + r["clip"])
        new.append(np.load(p)["cents_gated"])
        c = stored[r["clip"]]
        k, x = T.gate_repaired(c["f0"], c["sa"], c["voiced"])
        old.append(x[k])
    names = sorted(set(raga))
    b = B.evaluate(new, raga, names, "B72")
    if [sum(z[0] == o for z in b) for o in ("correct", "wrong", "unknown")] != [32, 8, 29]:
        stop("control failed: B72 on our 69 clips is not 32/8/29")
    with cf.ProcessPoolExecutor(8) as ex:
        G = list(ex.map(X.gated, E))
    short = [e["path"].split("/")[-1] for e, g in zip(E, G) if g["kept"] < MIN_FRAMES]
    E, G = zip(*[(e, g) for e, g in zip(E, G) if g["kept"] >= MIN_FRAMES])
    truth, n = [e["raga"] for e in E], len(E)
    print("unseen recordings %d (too few steady frames: %s); %s" % (n, short or "none",
          {r: truth.count(r) for r in names}))
    unit = np.random.default_rng(SEED).uniform(-1, 1, (DRAWS, len(raga) + n))
    shifts = [np.zeros(len(raga) + n)] + [u * d for d in DELTAS for u in unit]
    jobs = [(m, s) for m in ("correct", "old") for s in shifts]
    data = dict(correct=new, old=old, raga=raga, test=[g["cents"] for g in G], truth=truth, names=names)
    with cf.ProcessPoolExecutor(8, initializer=init, initargs=(data,)) as ex:
        res = list(ex.map(one, jobs, chunksize=4))
    first = lambda z: sum(a == t for (a, _), t in zip(z, truth))
    count = lambda z: [sum(o == k for _, o in z) for k in ("correct", "wrong", "unknown")] + [first(z)]
    f = lambda v: "%.1f (%.0f-%.0f)" % (np.mean(v), *np.percentile(v, [5, 95]))
    out, size = {}, len(shifts)
    for q, m in enumerate(("correct", "old")):
        block = res[q * size:(q + 1) * size]
        for a in ARMS:
            base = block[0][a]
            o = out[m + "_" + a] = dict(unshifted=count(base), top=[x for x, _ in base], outcome=[x for _, x in base],
                                        per_raga={r: "%d/%d" % (sum(x == r for (x, _), t in zip(base, truth) if t == r),
                                                                truth.count(r)) for r in names if r in truth})
            print("\n%s Sa models, %s: %d/%d/%d first %d of %d  %s" % (m, a, *count(base), n, o["per_raga"]))
            for j, d in enumerate(DELTAS):
                z = [r[a] for r in block[1 + j * DRAWS:1 + (j + 1) * DRAWS]]
                flip = np.array([[x[0] != y[0] for x, y in zip(k, base)] for k in z])
                k = np.array([count(x) for x in z])
                o["d%d" % d] = dict(top=flip.sum(1).tolist(), per_clip=flip.mean(0).tolist(), counts=k.tolist())
                print("   +/-%d: top raga changes %s | outcome changes %s | first %s" % (d, f(flip.sum(1)), f(
                    [sum(x[1] != y[1] for x, y in zip(w, base)) for w in z]), f(k[:, 3])))
    other = [i for i, e in enumerate(E) if e["path"].split("/")[-1] not in SONGS]
    print("\nsongs not in our 69 (%d recordings), correct Sa models, first: %s" % (len(other), {
        a: sum(out["correct_" + a]["top"][i] == truth[i] for i in other) for a in ARMS}))
    ok = []
    for d in DELTAS:
        x, y = (out["correct_" + a]["d%d" % d] for a in ("B72", "S72"))
        lim = np.percentile(x["top"], 5)
        fb, fs = (np.mean([c[3] for c in v["counts"]]) for v in (x, y))
        ok += [np.mean(y["top"]) < lim, fs >= fb]
        pc = np.array(y["per_clip"]) - np.array(x["per_clip"])
        print("\n+/-%d rule: S72 changes %.2f, needs below %.2f | first S72 %.2f, needs at least %.2f | recordings that change "
              "less / more often under S72: %d / %d" % (d, np.mean(y["top"]), lim, fs, fb, (pc < 0).sum(), (pc > 0).sum()))
    print("VERDICT: S72 %s the rule on unseen recordings" % ("MEETS" if all(ok) else "DOES NOT MEET"))
    if feature_fingerprint() != fp:
        stop("frozen cache changed")
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_external_test"))
    os.makedirs(d)
    with open(os.path.join(d, "per_recording.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["mbid", "raga", "recording", "kept_frames"] + list(out))
        for i, (e, g) in enumerate(zip(E, G)):
            w.writerow([e["mbid"], e["raga"], "/".join(e["path"].split("/")[4:7]), g["kept"]] + [v["top"][i] for v in out.values()])
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(result=out, rule=[bool(x) for x in ok], excluded=sorted(skip), too_short=short, commit=_git_commit(),
                       untracked=untracked, zip_md5="5dfc26dd1c2652ab75a62faec7f45f08", versions=_versions(),
                       draws=DRAWS, seed=SEED), fh, indent=1, default=str)
    print("artifacts: %s  (%.0f s)" % (d, time.time() - t0))


if __name__ == "__main__":
    main()
