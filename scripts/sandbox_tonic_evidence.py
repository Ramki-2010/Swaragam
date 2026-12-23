"""
TONIC evidence: is our Sa right, is the stability gate right, does the shipped
recogniser see the same input as its models?  Exploratory and descriptive; first
run 2026-12-23 from scratch scripts, consolidated here so it can be repeated.

A) our Sa against outside values (44 of 69 clips)
B) scale fit: which Sa makes the sung pitch fit the LABELLED raga's scale
   (uses labels and standard scales, never the recogniser)
C) two faults of the stability gate, counted on exact replicas of the stored arrays
D) leave-one-out with gated input (baseline) and ungated input (recognize_raga)

Writes one timestamped folder under "Tonic results/" (gitignored).
Usage: python scripts/sandbox_tonic_evidence.py [--saraga-zip PATH]
"""
import argparse
import contextlib
import csv
import io
import os
import time

import numpy as np

import sandbox_tonic_common as T

with contextlib.redirect_stdout(io.StringIO()):
    import recognize_raga_v12 as R
    from sandbox_q003_phase1d_normalized_dyads import compute_features, decide


def loo(clips, key):
    out = []
    for i, h in enumerate(clips):
        m = {r: dict(zip(("pcd", "mean_up", "mean_down"),
                         [np.mean([c["g"][k] for j, c in enumerate(clips)
                                   if j != i and c["raga"] == r], axis=0) for k in range(3)]))
             for r in T.SCALES}
        s = R._score_models(*h[key], m, R.PCD_WEIGHT, R.DYAD_WEIGHT,
                            pcd_weights=R.compute_pcd_weights(m))
        out.append((max(s, key=s.get), decide(s, h["raga"])[3]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saraga-zip", default=T.DEFAULT_ZIP)
    clips = T.add_outside_sa(T.load_clips(), ap.parse_args().saraga_zip)
    lines = []

    def say(s=""):
        print(s)
        lines.append(s)

    rows = [c for c in clips if c["ref"]]
    for c in rows:
        c["diff"] = float(T.fold(1200 * np.log2(c["sa"] / c["ref"])))
        c["fit_ours"] = T.scale_fit(c["f0"], c["sa"], c["raga"])
        rot = [T.scale_fit(c["f0"], c["ref"] * 2 ** (k / 12), c["raga"]) for k in range(12)]
        c["fit_ref"], c["rank"] = rot[0], 1 + sum(x > rot[0] for x in rot)
    ok = [c for c in rows if abs(c["diff"]) <= 50]
    bad = [c for c in rows if abs(c["diff"]) > 50]
    say("A) outside Sa on %d clips: agree within 50 cents %d, differ %d" % (len(rows), len(ok), len(bad)))
    for r in sorted(T.SCALES):
        say("   %-17s agree %d  differ %d" % (r, sum(c["raga"] == r for c in ok),
                                              sum(c["raga"] == r for c in bad)))
    say("B) scale fit (0 chance, 1 perfect)")
    for n, g in (("differ", bad), ("agree", ok)):
        say("   %-6s n=%d median ours %.2f outside %.2f | outside better %d | outside best of 12: %d" % (
            n, len(g), np.median([c["fit_ours"] for c in g]), np.median([c["fit_ref"] for c in g]),
            sum(c["fit_ref"] > c["fit_ours"] for c in g), sum(c["rank"] == 1 for c in g)))

    fake, lost, kept = [], [], []
    for c in clips:
        m, cents = T.gate_current(c["f0"], c["sa"], c["voiced"])
        if not np.array_equal(cents[m], c["cents_gated"]):
            raise SystemExit("STOP: gate replica differs from the stored array: %s" % c["clip"])
        v = ~np.isnan(c["f0"])
        idx = T._windows(len(v))
        u = np.where(v, 1200 * np.log2(np.where(v, c["f0"], 1.0) / c["sa"]), 0.0)[idx]
        steady = v[idx].all(1) & (np.abs(u[:, 5:].mean(1) - u[:, :5].mean(1)) < T.DRIFT)
        fake.append((m & ~v).sum())
        lost.append((T._spread(steady, len(v)) & ~m).sum())
        kept.append(m.sum())
        n = np.mod(1200 * np.log2(c["f0"][v] / c["sa"]), 1200)
        h, _ = np.histogram(n, bins=R.N_BINS, range=(0, 1200))
        c["a"] = (h / h.sum(), *R.compute_directional_dyads(n))
        c["g"] = compute_features(c["cents_gated"])
    fake, lost, kept = map(np.array, (fake, lost, kept))
    say("C) stored gated arrays replicated exactly: %d" % len(clips))
    for n, x in (("unvoiced frames kept as Sa", fake), ("steady voiced frames lost to octave folding", lost)):
        q = x / kept
        say("   %-45s share of kept frames: median %.3f max %.3f pooled %.3f" % (
            n, np.median(q), q.max(), x.sum() / kept.sum()))

    say("D) leave-one-out, same gated models (correct/wrong/UNKNOWN, right raga first)")
    res = {}
    for n, k in (("gated input (baseline)", "g"), ("ungated input (recognize_raga)", "a")):
        res[k] = loo(clips, k)
        o = [x[1] for x in res[k]]
        say("   %-32s %d/%d/%d  %d" % (n, o.count("correct"), o.count("wrong"), o.count("unknown"),
                                       sum(x[0] == c["raga"] for x, c in zip(res[k], clips))))
        if k == "g" and (o.count("correct"), o.count("wrong"), o.count("unknown")) != (25, 12, 32):
            raise SystemExit("STOP: control is not 25/12/32")

    out = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_evidence"))
    os.makedirs(out)
    with open(os.path.join(out, "summary.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    with open(os.path.join(out, "sa_table.csv"), "w", newline="", encoding="utf-8") as fh:
        k = ["clip", "raga", "ref_src", "sa", "ref", "diff", "fit_ours", "fit_ref", "rank"]
        w = csv.DictWriter(fh, k, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print("written:", out)


if __name__ == "__main__":
    main()
