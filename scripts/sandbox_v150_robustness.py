"""
v1.5.0 on the 69 clips: shared songs and singers, take length, unknown ragas.
Rules: docs/research/TONIC/ROBUSTNESS_CHECKS.md.  In memory; writes one folder under "Tonic results/".
"""
import csv
import json
import os
import subprocess
import time

import numpy as np

import recognize_raga_v12 as R
import sandbox_tonic_common as T
import v150_models as V
from build_dataset_v140 import OUT_FEAT, OUT_MANIFEST, rows_of
from sandbox_tonic_test import _git_commit, _versions, stop

GROUPS = os.path.join(T.ROOT, "docs", "benchmark", "groups_v140.csv")
MINE = ["docs/research/TONIC/ROBUSTNESS_CHECKS.md", "docs/benchmark/groups_v140.csv", "scripts/sandbox_v150_robustness.py"]
DRAWS, SEED, SECONDS, FRAME = 200, 0, (30, 60, 120, 240), 512 / 22050
FIRM = ("record", "filename")


def score(x, M):
    """Scores of one clip's (pcd, up, down) against stacked models; the arithmetic of recognize_raga_v12._score_models."""
    w = R.compute_pcd_weights({i: dict(pcd=p) for i, p in enumerate(M[0])})
    a, Y = x[0] * w, M[0] * w
    a, Y = a / (a.sum() + R.EPS), Y / (Y.sum(1, keepdims=True) + R.EPS)
    return R.PCD_WEIGHT * Y @ a + R.DYAD_WEIGHT * .5 * (M[1] @ x[1] + M[2] @ x[2])


def answer(s, names, true):
    """(outcome, first raga) where outcome is correct, wrong or unknown."""
    o = np.argsort(-s, kind="stable")
    first = names[o[0]]
    return ("unknown" if s[o[0]] - s[o[1]] < R.MIN_MARGIN_FINAL else "correct" if first == true else "wrong"), first


def main():
    t0 = time.time()
    g = lambda *a: subprocess.run(["git", "-C", T.ROOT, *a], capture_output=True, text=True).stdout.splitlines()
    if [x for x in g("status", "--porcelain") if not x.startswith("??")] or len(g("ls-files", "--", *MINE)) != len(MINE):
        stop("tracked files modified, or the rules, labels and script are not committed")
    rows, data = rows_of(OUT_MANIFEST), V.clips()
    raga = np.array([r for r, _ in data])
    names = sorted(set(raga))
    F = [np.array(v) for v in zip(*(V.features(c) for _, c in data))]
    n = len(raga)
    with open(GROUPS, encoding="utf-8", newline="") as fh:
        lab = {r["clip"]: r for r in csv.DictReader(fh)}
    if [lab.get(r["clip"], {}).get("raga") for r in rows] != list(raga):
        stop("labels do not match the manifest")
    lab = [lab[r["clip"]] for r in rows]

    def model(names_, i, drop=()):
        keep = np.ones(n, bool)
        keep[[i, *drop]] = False
        js = [np.flatnonzero((raga == r) & keep) for r in names_]
        if min(map(len, js)) == 0:
            return None
        return [np.array([f[j].mean(0) for j in js]) for f in F]

    def loo(drop=lambda i: ()):
        out = []
        for i in range(n):
            M = model(names, i, drop(i))
            out.append(("no model", "-") if M is None else answer(score([f[i] for f in F], M), names, raga[i]))
        return out

    def tally(a, idx=None):
        idx = range(n) if idx is None else idx
        return [sum(a[i][0] == k for i in idx) for k in ("correct", "wrong", "unknown")] + [sum(a[i][1] == raga[i] for i in idx)]

    base = loo()
    if tally(base) != [33, 4, 32, 48]:
        stop("control failed: %s, expected [33, 4, 32, 48]" % tally(base))
    print("control passed: plain leave-one-out 33/4/32, first 48\n\nA. correct/wrong/UNKNOWN/first after removing clips that share a label")
    out = dict(plain=tally(base), per_clip={r["clip"]: dict(raga=x, plain=b) for r, x, b in zip(rows, raga, base)})
    rng = np.random.default_rng(SEED)
    for tier, ok in (("established", FIRM), ("with inferred", FIRM + ("inferred",))):
        def same(i, j, kinds):
            return any(lab[i][k + "_group"] == lab[j][k + "_group"] != "?" and all(
                lab[x][k + "_evidence"].split(" ")[0] in ok for x in (i, j)) for k in kinds)
        for what, kinds in (("song", ["song"]), ("singer", ["singer"]), ("either", ["song", "singer"])):
            mates = [[j for j in range(n) if j != i and raga[j] == raga[i] and same(i, j, kinds)] for i in range(n)]
            free = [[j for j in range(n) if j != i and raga[j] == raga[i] and not same(i, j, ["song", "singer"])] for i in range(n)]
            got = loo(lambda i: mates[i])
            short = sum(len(f) < len(m) for m, f in zip(mates, free))
            hit = [i for i in range(n) if mates[i]]
            plain = {i: base[i] for i in range(n)}
            ctl = []
            for _ in range(DRAWS):
                z = dict(plain)
                for i in hit:
                    d = rng.permutation(free[i])[:len(mates[i])].astype(int).tolist()
                    M = model(names, i, d)
                    z[i] = ("no model", "-") if M is None else answer(score([f[i] for f in F], M), names, raga[i])
                ctl.append(tally(z))
            ctl = np.array(ctl)
            lo, hi = np.percentile(ctl, [5, 95], axis=0)
            out["A %s %s" % (what, tier)] = dict(result=tally(got), control_mean=ctl.mean(0).tolist(), control_5_95=[lo.tolist(), hi.tolist()],
                                                 clips_affected=len(hit), control_short=short, no_model=sum(a[0] == "no model" for a in got))
            print("  %-7s %-14s %s | control mean %s, 5-95%% %s to %s | %d clips affected, control short on %d, no model %d" % (
                what, tier, tally(got), ctl.mean(0).round(1).tolist(), lo.round(0).astype(int).tolist(), hi.round(0).astype(int).tolist(), len(hit), short,
                sum(a[0] == "no model" for a in got)))

    print("\nB. first seconds of the take: correct/wrong/UNKNOWN/first, refused")
    stored = []
    for r in rows:
        with np.load(os.path.join(OUT_FEAT, r["feature_file"])) as d:
            stored.append((d["f0"], d["voiced_flag"].astype(bool), float(d["sa_hz"]), d["cents_gated"]))
    long = [i for i in range(n) if len(stored[i][0]) * FRAME >= max(SECONDS)]
    for sec in SECONDS + (None,):
        a = []
        for i, (f0, v, sa, full) in enumerate(stored):
            k = None if sec is None else 1 + int(sec * 22050) // 512
            keep, c = T.gate_repaired(f0[:k], sa, v[:k])
            if sec is None and not np.array_equal(c[keep], full):
                stop("gating again differs from the stored cents: " + rows[i]["clip"])
            a.append(("refused", "-") if keep.sum() < V.MIN_FRAMES else answer(score(V.features(c[keep]), model(names, i)), names, raga[i]))
        res = {w: tally(a, idx) + [sum(a[i][0] == "refused" for i in idx)] for w, idx in (("all", range(n)), ("long", long))}
        out["B %s" % (sec or "full")] = dict(res, per_raga={q: tally(a, np.flatnonzero(raga == q)) for q in names})
        print("  %-5s all 69: %s   the %d of 240 s or more: %s" % (sec or "full", res["all"], len(long), res["long"]))

    print("\nC. the clip's raga removed from the models: named (always wrong) of clips, and as what")
    total = 0
    for q in names:
        rest = [x for x in names if x != q]
        a = [answer(score([f[i] for f in F], model(rest, i)), rest, q) for i in np.flatnonzero(raga == q)]
        as_ = [x for o, x in a if o != "unknown"]
        total += len(as_)
        out["C " + q] = dict(named=len(as_), clips=len(a), named_as={x: as_.count(x) for x in rest if x in as_})
        print("  %-17s %2d of %2d  %s" % (q, len(as_), len(a), out["C " + q]["named_as"]))
    out["C total"] = total
    print("  all               %2d of %2d" % (total, n))
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_v150_robustness"))
    os.makedirs(d)
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(result=out, commit=_git_commit(), versions=_versions(), draws=DRAWS, seed=SEED), fh, indent=1, default=str)
    print("artifacts: %s  (%.0f s)" % (d, time.time() - t0))


if __name__ == "__main__":
    main()
