"""
UNKNOWN margins for the spread histogram (S72) from small Sa shifts.
Rules: docs/research/TONIC/MARGIN_RULE.md.  In memory; writes one folder under "Tonic results/".
"""
import concurrent.futures as cf
import hashlib
import json
import os
import subprocess
import time

import numpy as np

import sandbox_tonic_bins as B
import sandbox_tonic_common as T
from build_dataset_v140 import OUT_FEAT, OUT_MANIFEST, rows_of
from sandbox_tonic_test import (DYAD_WEIGHT, EPS, PCD_WEIGHT, _git_commit, _versions, decide, feature_fingerprint,
                                sha256, stop)
from sandbox_dataset_v140_loo import MANIFEST_SHA256_LF

SHIFT, DRAWS, SEED, WORKERS = 3, 200, 0, 8
P_NAME, P_HIGH = 75, 95
OLD = (0.001, 0.003)
MINE = ["docs/research/TONIC/MARGIN_RULE.md", "scripts/sandbox_s72_margins.py"]
DATA = {}


def check_tree():
    g = lambda *a: subprocess.run(["git", "-C", T.ROOT, *a], capture_output=True, text=True).stdout.splitlines()
    st = g("status", "--porcelain")
    if [x for x in st if not x.startswith("??")] or len(g("ls-files", "--", *MINE)) != len(MINE):
        stop("tracked files modified, or the rule and script are not committed")
    return st


def scores(cents, raga, names, arm):
    """Leave-one-out score matrix (clips x ragas); the arithmetic of sandbox_tonic_bins.evaluate."""
    n, sh, sd = B.ARMS[arm]
    P, U, D = zip(*(B.feature(c, n, sh, sd) for c in cents))
    P = np.array(P)
    X = np.array([np.concatenate([u.ravel(), d.ravel()]) for u, d in zip(U, D)])
    G = 0.5 * (X @ X.T)
    out = np.zeros((len(P), len(names)))
    for i in range(len(P)):
        js = [np.flatnonzero((raga == r) & (np.arange(len(P)) != i)) for r in names]
        M = np.array([P[j].mean(0) for j in js])
        w = B.weights(M, n)
        x, Y = P[i] * w, M * w
        x, Y = x / (x.sum() + EPS), Y / (Y.sum(1, keepdims=True) + EPS)
        out[i] = PCD_WEIGHT * (Y @ x) * (n / 72) + DYAD_WEIGHT * np.array([G[i, j].mean() for j in js]) * (n / 72) ** 2
    return out


def top_margin(S):
    order = np.argsort(-S, axis=1, kind="stable")
    i = np.arange(len(S))
    return order[:, 0], order[:, 1], S[i, order[:, 0]] - S[i, order[:, 1]]


def counts(S, truth, lo, hi):
    """correct, wrong, UNKNOWN, HIGH correct, HIGH wrong."""
    top, _, m = top_margin(S)
    ok, named, high = top == truth, m >= lo, m >= hi
    return [int((ok & named).sum()), int((~ok & named).sum()), int((~named).sum()),
            int((ok & high).sum()), int((~ok & high).sum())]


def init(data):
    DATA.update(data)


def one(shift):
    return scores([np.mod(c - s, 1200) for c, s in zip(DATA["cents"], shift)], DATA["raga"], DATA["names"], "S72")


def main():
    t0, untracked, fp = time.time(), check_tree(), feature_fingerprint()
    with open(OUT_MANIFEST, "rb") as fh:
        if hashlib.sha256(fh.read().replace(b"\r\n", b"\n")).hexdigest() != MANIFEST_SHA256_LF:
            stop("manifest_v140.csv does not match the pinned SHA-256")
    cents, raga = [], []
    for r in rows_of(OUT_MANIFEST):
        p = os.path.join(OUT_FEAT, r["feature_file"])
        if sha256(p) != r["feature_sha256"]:
            stop("feature file changed: " + r["clip"])
        cents.append(np.load(p)["cents_gated"])
        raga.append(r["raga_label"])
    raga = np.array(raga)
    names = sorted(set(raga))
    if len(raga) != 69 or len(names) != 7:
        stop("expected 69 clips of 7 ragas")
    truth = np.array([names.index(r) for r in raga])

    # Controls: present margins, unshifted, and agreement with the committed bins scorer.
    base = None
    for arm, want in (("B72", [32, 8, 29, 48]), ("S72", [33, 4, 32, 48])):
        S = scores(cents, raga, names, arm)
        ref = B.evaluate(cents, raga, names, arm)
        top, _, m = top_margin(S)
        if [names[t] for t in top] != [x[1] for x in ref] or np.abs(m - [x[2] for x in ref]).max() > 1e-12:
            stop("scorer differs from sandbox_tonic_bins: " + arm)
        got = [sum(decide(dict(zip(names, s)), t)[3] == o for s, t in zip(S, raga))
               for o in ("correct", "wrong", "unknown")] + [int((top == truth).sum())]
        if got != want:
            stop("control failed: %s %s, expected %s" % (arm, got, want))
        print("control passed: %s %s" % (arm, got))
        base = S

    unit = np.random.default_rng(SEED).uniform(-1, 1, (DRAWS, len(raga)))
    with cf.ProcessPoolExecutor(WORKERS, initializer=init, initargs=(dict(cents=cents, raga=raga, names=names),)) as ex:
        Z = list(ex.map(one, unit * SHIFT, chunksize=4))

    a, b, gap = top_margin(base)
    i = np.arange(len(raga))
    change = np.array([np.abs((S[i, a] - S[i, b]) - gap) for S in Z])
    if change.size != DRAWS * len(raga) or not np.all(np.isfinite(change)):
        stop("bad change array")
    lo, hi = (float(v) for v in np.percentile(change, [P_NAME, P_HIGH]))
    print("\ncut-offs: name %.6f (percentile %d) | high %.6f (percentile %d)" % (lo, P_NAME, hi, P_HIGH))

    out = dict(cut_name=lo, cut_high=hi)
    f = lambda v: "%.1f (%.0f-%.0f)" % (np.mean(v), *np.percentile(v, [5, 95]))
    # "present" is for comparison only; MARGIN_RULE.md section 7 asks for the new cut-offs.
    for label, (x, y) in (("new", (lo, hi)), ("present", OLD)):
        u = counts(base, truth, x, y)
        d = np.array([counts(S, truth, x, y) for S in Z])
        named0 = gap >= x
        swap, cross = [], []
        for S in Z:
            top, _, m = top_margin(S)
            named = m >= x
            swap.append(int((named & named0 & (top != a)).sum()))
            cross.append(int((named != named0).sum()))
        out[label] = dict(cut_name=x, cut_high=y, unshifted=u, draws=d.tolist(), swap=swap, cross=cross)
        print("\n%s cut-offs %.6f / %.6f" % (label, x, y))
        print("  unshifted: correct %d wrong %d UNKNOWN %d | HIGH correct %d wrong %d" % tuple(u))
        print("  over draws: correct %s wrong %s UNKNOWN %s | HIGH correct %s wrong %s" % tuple(f(d[:, k]) for k in range(5)))
        print("  named answer becomes another named raga: %s | moves between named and UNKNOWN: %s" % (f(swap), f(cross)))

    if feature_fingerprint() != fp:
        stop("frozen cache changed")
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_s72_margins"))
    os.makedirs(d)
    np.savez_compressed(os.path.join(d, "changes.npz"), change=change, gap=gap)
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(result=out, commit=_git_commit(), script_sha256=sha256(os.path.abspath(__file__)),
                       manifest_sha256_lf=MANIFEST_SHA256_LF, versions=_versions(), untracked=untracked,
                       shift_cents=SHIFT, draws=DRAWS, seed=SEED, percentiles=[P_NAME, P_HIGH]),
                  fh, indent=1, default=str)
    print("artifacts: %s  (%.0f s)" % (d, time.time() - t0))


if __name__ == "__main__":
    main()
