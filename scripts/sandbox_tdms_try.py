"""
Try the melody-surface method (TDMS with the ratio rule) on one recording.  Exploratory, not adopted, not the home beta.
What it is and how far it was tested: docs/research/TONIC/BETTER_SCORES.md sections 9 to 11.

    python scripts/sandbox_tdms_try.py song.m4a --sa G          a note name or Hz
    python scripts/sandbox_tdms_try.py song.m4a --sa-file sa.m4a
    python scripts/sandbox_tdms_try.py --check                  same answers as the recorded run on the 25 new recordings
"""
import argparse
import os

import numpy as np

import beta_recognize as B
import sandbox_better_scores as X
import sandbox_tonic_common as T
import v150_models as V

R = 0.7549          # run_20270101_190239_tdms_relative, set on the 69 clips only


def answer(f0, voiced, sa, raga, S):
    """Ragas with their nearest distance, best first; the ratio of the first two; whether a name is given."""
    d = X.distances(X.surface(f0, voiced, sa), S)
    near = sorted((float(d[raga == g].min()), str(g)) for g in set(raga.tolist()))
    ratio = near[0][0] / near[1][0]
    return [(g, v) for v, g in near], ratio, ratio <= R


def check(raga, S):
    import sandbox_saraga_av_test as A
    n = [0, 0, 0]
    for r in A.rows_of(A.TABLE):
        with np.load(os.path.join(A.CACHE, r["clip"] + ".npz")) as z:
            near, _, named = answer(z["f0"], z["voiced_flag"].astype(bool), float(r["sa"]), raga, S)
        n[2 if not named else near[0][0] != r["raga"]] += 1
    print("correct / wrong / UNKNOWN on the 25:", n, "as recorded" if n == [20, 0, 5] else "DIFFERS from 20, 0, 5")
    return n == [20, 0, 5]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio", nargs="?")
    ap.add_argument("--sa")
    ap.add_argument("--sa-file")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    raga, _, S = X.dataset()
    if a.check:
        raise SystemExit(0 if check(raga, S) else 1)
    if not a.audio or bool(a.sa) == bool(a.sa_file):
        ap.error("give one recording, and either --sa or --sa-file")
    if a.sa_file:
        m = B.measure_sa(a.sa_file)
        if m["status"] != "measured":
            raise SystemExit("Sa could not be measured from that file (%s); sing one steady Sa and try again" % m["status"])
        sa = m["sa_hz"]
    else:
        sa = B.sa_to_hz(a.sa)
    f0, voiced = B.extract(a.audio)
    voiced = np.asarray(voiced, bool)
    sung = voiced.sum() * 512 / B.SR
    keep, c = T.gate_repaired(f0, sa, voiced)                # the home beta's own input checks
    if keep.sum() < V.MIN_FRAMES or B.distinct_notes(c[keep]) < B.MIN_NOTES:
        raise SystemExit("too little steady singing, or fewer than %d different notes; sing for about a minute" % B.MIN_NOTES)
    near, ratio, named = answer(f0, voiced, sa, raga, S)
    print("Sa %.1f Hz, %.0f s of singing" % (sa, sung))
    print("Closest of the seven ragas: %s" % near[0][0] if named else "NOT SURE. Closest are %s and %s" % (near[0][0], near[1][0]))
    print("ratio %.3f (a name is given at %.3f or less)" % (ratio, R))
    for g, v in near:
        print("  %-18s %.4f" % (g, v))
    print("It knows only these seven ragas and can still name one of them for a raga it does not know.")


if __name__ == "__main__":
    main()
