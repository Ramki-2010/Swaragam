"""
Build dataset version v1.4.0: the same 69 clips with a correct Sa and the repaired gate.

Definition: docs/research/TONIC/CORRECTED_VERSION_DRAFT.md, approved by the researcher 2026-12-26.
Reads  : docs/benchmark/manifest_next.csv, pcd_results/features_next (stored f0), the drone run's
         saved Sa values and the researcher's sung answers ("Tonic results/", gitignored).
Writes : pcd_results/features_v14/ (gitignored) and docs/benchmark/manifest_v140.csv; neither may exist.
Sa values are kept in the local feature files only; the manifest says where each came from.
Never touches features_v12, features_next, their manifests or the seed audio.
"""
import concurrent.futures as cf
import csv
import os
from collections import Counter

import numpy as np

import sandbox_tonic_common as T
from feature_constants import FEATURE_VERSION_V140

OUT_FEAT = os.path.join(T.ROOT, "pcd_results", "features_v14")
OUT_MANIFEST = os.path.join(T.ROOT, "docs", "benchmark", "manifest_v140.csv")
UNSETTLED_KNOWN = "Kannanai Paadu Maname.vocal"


def rows_of(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def gate_by_hand(f0, sa, voiced):
    """The repaired gate written as a plain loop, to check the vectorised one."""
    n, h, keep = len(f0), T.WINDOW // 2, np.zeros(len(f0), bool)
    u = [None if np.isnan(x) else 1200 * np.log2(x / sa) for x in f0]
    for i in range(n - T.WINDOW):
        a = [x for x in u[i:i + h] if x is not None]
        b = [x for x in u[i + h:i + T.WINDOW] if x is not None]
        if a and b and sum(voiced[i:i + T.WINDOW]) / T.WINDOW >= T.VOICED \
                and abs(sum(b) / len(b) - sum(a) / len(a)) < T.DRIFT:
            keep[i:i + T.WINDOW] = True
    return keep & ~np.isnan(f0)


def one(job):
    c, sa, src, dst, src_sha = job
    from sandbox_bug019_ungated_thodi import sha256
    keep, cents = T.gate_repaired(c["f0"], sa, c["voiced"])
    if np.count_nonzero(keep != gate_by_hand(c["f0"], sa, c["voiced"])):
        raise RuntimeError("STOP: the two gate versions differ on " + c["clip"])
    gated, ratio = cents[keep], keep.sum() / max(int(c["voiced"].sum()), 1)
    if len(gated) < 200 or ratio < 0.05:
        raise RuntimeError("STOP: too few frames kept in " + c["clip"])
    np.savez_compressed(dst, feature_version=FEATURE_VERSION_V140, raga=c["raga"], sa_hz=sa, sa_source=src,
                        gate="repaired", f0=c["f0"], voiced_flag=c["voiced"], cents_gated=gated,
                        gating_ratio=ratio, window_size=T.WINDOW, drift_threshold=T.DRIFT,
                        voiced_ratio_threshold=T.VOICED, source_feature_sha256=src_sha)
    d = np.load(dst)
    if not (np.array_equal(d["cents_gated"], gated) and np.array_equal(d["f0"], c["f0"], equal_nan=True)):
        raise RuntimeError("STOP: file does not read back as written: " + c["clip"])
    return c["clip"], sha256(dst)


def main():
    from sandbox_bug019_ungated_thodi import sha256
    from sandbox_q003_phase1d_normalized_dyads import git_porcelain
    from sandbox_q004_extraction_reproducibility import FEAT, MANIFEST, fingerprint, stop
    from sandbox_tonic_test import ear_value
    if git_porcelain():
        stop("working tree not clean")
    if os.path.exists(OUT_FEAT) or os.path.exists(OUT_MANIFEST):
        stop("output already exists; never overwritten")
    before = (fingerprint(FEAT), fingerprint(T.FEAT), sha256(MANIFEST), sha256(T.MANIFEST))

    drone = os.path.join(T.RESULTS, "drone")
    sa = {}
    for name in ("result_known.csv", "result_unknown.csv"):
        for r in rows_of(os.path.join(drone, name)):
            if r["settled"] == "True":
                sa[r["clip"]] = (float(r["drone_sa"]), "drone")
            elif r["clip"] == UNSETTLED_KNOWN:
                sa[r["clip"]] = (float(r["outside"]), "outside value (drone not settled, but agrees)")
    for clip, v in ear_value().items():
        sa[clip] = (float(v), "sung by the researcher (drone not settled, but agrees)")

    clips, man = T.load_clips(), rows_of(T.MANIFEST)
    if {c["clip"] for c in clips} != set(sa) or [c["clip"] for c in clips] != [r["clip"] for r in man]:
        stop("Sa list and manifest name different clips")
    count = Counter(s.split(" ")[0] for _, s in sa.values())
    if dict(count) != {"drone": 67, "outside": 1, "sung": 1}:
        stop("unexpected Sa sources: %s" % dict(count))
    for r in man:
        if sha256(os.path.join(T.FEAT, r["feature_file"])) != r["feature_sha256"]:
            stop("source feature differs from its manifest: " + r["clip"])

    os.makedirs(OUT_FEAT)
    jobs = [(c, *sa[c["clip"]], os.path.join(OUT_FEAT, c["clip"] + "__v14.npz"), r["feature_sha256"])
            for c, r in zip(clips, man)]
    with cf.ProcessPoolExecutor(8) as ex:
        done = dict(ex.map(one, jobs))
    cols = list(man[0]) + ["feature_version", "gate", "sa_source"]
    for r in man:
        r.update(feature_file=r["clip"] + "__v14.npz", feature_sha256=done[r["clip"]],
                 extractor="build_dataset_v140.py", feature_version=FEATURE_VERSION_V140, gate="repaired",
                 sa_source=sa[r["clip"]][1])
    with open(OUT_MANIFEST, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, cols, lineterminator="\n")
        w.writeheader()
        w.writerows(man)
    if before != (fingerprint(FEAT), fingerprint(T.FEAT), sha256(MANIFEST), sha256(T.MANIFEST)):
        stop("an existing cache or manifest changed during the build")
    print("built %d files in %s" % (len(os.listdir(OUT_FEAT)), OUT_FEAT))
    print("Sa sources: %s; two gate versions agree on every frame of all clips" % dict(count))
    print("manifest_v140 sha256 (LF): " + sha256(OUT_MANIFEST))
    print("features_v12, features_next and their manifests unchanged")


if __name__ == "__main__":
    main()
