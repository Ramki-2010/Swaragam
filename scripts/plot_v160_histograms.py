"""
Histograms of the seven ragas: the 69 clips against the complete new recordings.  Writes docs/research/TONIC/v160_histograms.png.
Shape only; no score is computed here.  Data: manifest_v160_full_candidate.csv, v1.5.0 (S72) histogram.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import sandbox_tonic_common as T
import v150_models as V
from build_dataset_v140 import rows_of
from sandbox_v160_full import NEW_MANIFEST

INK, SOFT, LINE = "#191919", "#666666", "#e7e7e7"


def main():
    H = {}
    for r in rows_of(NEW_MANIFEST):
        p = os.path.join(T.ROOT, "pcd_results", r["feature_dir"], r["feature_file"])
        if V.sha256(p) != r["feature_sha256"]:
            raise SystemExit("STOP: integrity check failed: " + r["clip"])
        with np.load(p) as d:
            H.setdefault((r["raga_label"], r["source_group"] == "saraga_av"), []).append(100 * V.features(d["cents_gated"])[0])
    ragas = sorted({g for g, _ in H})
    fig, ax = plt.subplots(len(ragas), 1, figsize=(10, 13), sharex=True, sharey=True, facecolor="white")
    x = np.arange(73) * 100 / 6
    for a, g in zip(ax, ragas):
        for new, colour, name in ((False, "#257de0", "clips we had"), (True, "#f47230", "new, complete recordings")):
            m = np.mean(H[g, new], 0)
            a.plot(x, np.append(m, m[0]), color=colour, lw=2, label=name)
        a.set_title("%s: %d clips before, %d new" % (g, len(H[g, False]), len(H[g, True])), loc="left", fontsize=11, color=INK)
        a.grid(axis="x", color=LINE, lw=.8)
        a.set_axisbelow(True)
        a.tick_params(colors=SOFT, length=0)
        for s in a.spines.values():
            s.set_color(LINE)
        a.spines[["top", "right"]].set_visible(False)
    ax[0].set_ylim(0, 1.05 * max(np.mean(h, 0).max() for h in H.values()))         # shared by all seven
    ax[3].set_ylabel("share of steady singing, %", color=SOFT)
    ax[-1].set_xticks(np.arange(13) * 100, "S R1 R2 G2 G3 M1 M2 P D1 D2 N2 N3 S".split())
    ax[-1].set_xlim(0, 1200)
    h, l = ax[0].get_legend_handles_labels()
    fig.suptitle("Where the steady notes lie, averaged per raga", x=.07, y=.992, ha="left", fontsize=14, color=INK)
    fig.legend(h, l, loc="upper right", bbox_to_anchor=(.98, .995), ncol=2, frameon=False, labelcolor=SOFT)
    fig.tight_layout(rect=(0, 0, 1, .975))
    out = os.path.join(T.ROOT, "docs", "research", "TONIC", "v160_histograms.png")
    fig.savefig(out, dpi=110)
    print("wrote", out)


if __name__ == "__main__":
    main()
