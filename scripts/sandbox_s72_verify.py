"""
Checks on the shared S72 function (s72_features.py) before anything is built on it.  ADR-023.
In memory; writes nothing.  Exits non-zero on the first failure.
"""
import os
import subprocess
import sys

import numpy as np

import s72_features as S72
import sandbox_tonic_bins as B
import sandbox_tonic_common as T
from build_dataset_v140 import OUT_FEAT, OUT_MANIFEST, rows_of
from sandbox_s72_margins import counts, scores, top_margin
from sandbox_tonic_test import feature_fingerprint, sha256, stop

MINE = ["scripts/s72_features.py", "scripts/sandbox_s72_verify.py"]


def refuses(x):
    try:
        S72.features(x)
    except ValueError:
        return True
    return False


def main():
    g = lambda *a: subprocess.run(["git", "-C", T.ROOT, *a], capture_output=True, text=True).stdout.splitlines()
    if [x for x in g("status", "--porcelain") if not x.startswith("??")] or len(g("ls-files", "--", *MINE)) != len(MINE):
        stop("tracked files modified, or the function and checks are not committed")
    fp = feature_fingerprint()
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

    for c in cents:
        if any(not np.array_equal(x, y) for x, y in zip(S72.features(c), B.feature(c, 72, 1, 1))):
            stop("shared function differs from the tested S72 arm")
    print("passed: identical to the tested S72 arm on all 69 clips")

    on = cents[0]
    jitter = np.random.default_rng(0).uniform(-1, 1, len(on))
    bad = dict(interpolated=on + np.linspace(0, 3, len(on)), one_frame_off=np.r_[on, on[0] + 5.0],
               jitter_0_05=on + 0.05 * jitter, jitter_0_0004=on + 0.0004 * jitter,
               empty=on[:0], not_finite=np.r_[on, np.nan])
    for name, x in bad.items():
        if not refuses(x):
            stop("guard accepted: " + name)
    if refuses(np.mod(on + 3.7, 1200)):
        stop("guard refused grid pitch with an offset")
    print("passed: guard refuses %s and accepts an offset grid" % ", ".join(bad))

    # Scores through the shared function (same scorer as the margin run), then through arm B72.
    real = B.feature
    B.feature = lambda c, n, soft_hist, soft_dyads: S72.features(c) if soft_hist and soft_dyads else real(c, n, soft_hist, soft_dyads)
    try:
        for arm, want in (("S72", [33, 4, 32, 48]), ("B72", [32, 8, 29, 48])):
            S = scores(cents, raga, names, arm)
            got = counts(S, truth, 0.001, 0.003)[:3] + [int((top_margin(S)[0] == truth).sum())]
            if got != want:
                stop("control failed: %s %s, expected %s" % (arm, got, want))
            print("passed: %s correct/wrong/UNKNOWN/first %s at 0.001 and 0.003" % (arm, got))
    finally:
        B.feature = real
    if feature_fingerprint() != fp:
        stop("frozen cache changed")

    r = subprocess.run([sys.executable, os.path.join(T.ROOT, "benchmark.py")], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    if r.returncode or "BASELINE REPRODUCED" not in r.stdout:
        stop("benchmark.py did not reproduce the baseline:\n" + r.stdout[-800:] + r.stderr[-800:])
    print("passed: " + r.stdout.strip().splitlines()[-1])
    print("ALL CHECKS PASSED at commit " + g("rev-parse", "--short", "HEAD")[0])


if __name__ == "__main__":
    main()
