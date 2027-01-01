"""
Candidate dataset v1.6.0: the 69 clips of v1.4.0, untouched, plus new Saraga Audiovisual recordings.
Definition: docs/research/TONIC/DATASET_V160_DRAFT.md.  Run after sandbox_saraga_av_test.py score.

Writes pcd_results/features_v16_new/ (gitignored) and docs/benchmark/manifest_v160_candidate.csv; neither may exist.
"""
import csv
import os

import numpy as np

import beta_recognize as B
import sandbox_tonic_common as T
import v150_models as V
from build_dataset_v140 import OUT_MANIFEST, gate_by_hand, rows_of
from fetch_saraga_audiovisual import OUT as AUDIO
from feature_constants import FEATURE_VERSION_V140

OUT = os.path.join(T.ROOT, "pcd_results", "features_v16_new")
MANIFEST = os.path.join(T.ROOT, "docs", "benchmark", "manifest_v160_candidate.csv")
CONTRADICTED = ("sandhyaramaswamy__gatineeye",)          # clip names whose raga label an independent source contradicts; listed in the definition


def clips():
    """[(manifest row, gated cents)] of the candidate, every hash checked, or stop."""
    out = []
    for r in rows_of(MANIFEST):
        p = os.path.join(T.ROOT, "pcd_results", r["feature_dir"], r["feature_file"])
        with np.load(p) as d:
            if V.sha256(p) != r["feature_sha256"] or str(d["raga"]) != r["raga_label"] or str(d["feature_version"]) != r["feature_version"]:
                raise SystemExit("STOP: integrity check failed: " + r["clip"])
            out.append((r, d["cents_gated"]))
    return out


def main():
    from sandbox_saraga_av_test import CACHE, SAME, TABLE
    if os.path.exists(OUT) or os.path.exists(MANIFEST):
        raise SystemExit("STOP: output already exists; never overwritten")
    if not any(os.path.exists(os.path.join(T.RESULTS, x, "result.json")) for x in os.listdir(T.RESULTS) if "saraga_av_test" in x):
        raise SystemExit("STOP: the recordings are tested before they are added")
    V.clips()                                                   # v1.4.0 intact, or stop
    old = [dict(r, feature_dir="features_v14") for r in rows_of(OUT_MANIFEST)]
    src = {r["file"]: r for r in rows_of(os.path.join(AUDIO, "first_6_min", "fetched.csv"))}
    new, left = [], []
    os.makedirs(OUT)
    for r in rows_of(TABLE):
        why = "Sa not settled" if r["settled"] != "True" else "possible copy of " + r["match_clip"] if float(r["match"]) >= SAME \
            else "label contradicted" if r["clip"] in CONTRADICTED else None
        with np.load(os.path.join(CACHE, r["clip"] + ".npz")) as d:
            f0, voiced, sa = d["f0"], d["voiced_flag"], float(r["sa"])
        keep, c = T.gate_repaired(f0, sa, voiced)
        ratio = keep.sum() / max(int(voiced.sum()), 1)
        if not why and (keep.sum() < V.MIN_FRAMES or ratio < B.MIN_GATING):
            why = "too little steady singing"
        if why:
            left.append((r["clip"], why))
            continue
        if not np.array_equal(keep, gate_by_hand(f0, sa, voiced)):
            raise SystemExit("STOP: the two gate versions differ on " + r["clip"])
        name = r["clip"] + "__v14.npz"
        np.savez_compressed(os.path.join(OUT, name), feature_version=FEATURE_VERSION_V140, raga=r["raga"], sa_hz=sa, sa_source="drone", gate="repaired",
                            f0=f0, voiced_flag=voiced, cents_gated=c[keep], gating_ratio=ratio, window_size=T.WINDOW, drift_threshold=T.DRIFT,
                            voiced_ratio_threshold=T.VOICED)
        s = src[r["file"]]
        new.append(dict(dict.fromkeys(old[0], ""), clip=r["clip"], raga_label=r["raga"], source_group="saraga_av",
                        evidence="downloaded from the Zenodo record; raga from its metadata", source_archive="zenodo 17405610, saraga audio.zip",
                        source_entry=s["entry"], seed_file="G: saraga_audiovisual/first_6_min/" + r["file"], seed_size=s["bytes"], seed_sha256=s["sha256"],
                        licence_status="CC BY-NC 4.0 per Zenodo 17405610", label_note="raw stage microphone track; first 365 s",
                        feature_dir=os.path.basename(OUT), feature_file=name, feature_sha256=V.sha256(os.path.join(OUT, name)), extractor="build_dataset_v160.py",
                        window_size=T.WINDOW, drift_threshold=T.DRIFT, voiced_ratio_threshold=T.VOICED, feature_version=FEATURE_VERSION_V140,
                        gate="repaired", sa_source="drone"))
    with open(MANIFEST, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(old[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(old + new)
    got = clips()
    count = {g: (sum(r["raga_label"] == g for r in old), sum(r["raga_label"] == g for r in new)) for g in sorted({r["raga_label"] for r in old})}
    print("candidate v1.6.0: %d clips, %d of them new; per raga (before, added): %s" % (len(got), len(new), count))
    print("left out:", left)


if __name__ == "__main__":
    main()
