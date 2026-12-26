"""
Build the home-beta raga models from dataset v1.4.0 (correct Sa, repaired gate).

Reads only through docs/benchmark/manifest_v140.csv (SHA-256 pinned, every file hash checked).
Writes pcd_results/beta_models/v1.4/ (local, gitignored); refuses to overwrite.
Production models, caches and recognize_raga_v12.py are not touched.  v1.3.2 stays canonical.
"""
import hashlib
import json
import os
from collections import defaultdict

import numpy as np

import sandbox_tonic_common as T
from build_dataset_v140 import OUT_FEAT, OUT_MANIFEST, rows_of
from feature_constants import FEATURE_VERSION_V140
from sandbox_bug019_ungated_thodi import sha256
from sandbox_dataset_v140_loo import MANIFEST_SHA256_LF
from sandbox_q003_bhairavi_pcd_diagnostic import _git_commit, _versions
from sandbox_q003_phase1d_normalized_dyads import compute_features

MODELS = os.path.join(T.ROOT, "pcd_results", "beta_models", FEATURE_VERSION_V140)


def load_v140():
    """[(manifest row, feature dict)] for the 69 clips, or stop."""
    with open(OUT_MANIFEST, "rb") as fh:
        if hashlib.sha256(fh.read().replace(b"\r\n", b"\n")).hexdigest() != MANIFEST_SHA256_LF:
            raise SystemExit("STOP: manifest_v140.csv does not match the pinned SHA-256")
    man = rows_of(OUT_MANIFEST)
    out = []
    for r in man:
        p = os.path.join(OUT_FEAT, r["feature_file"])
        d = np.load(p)
        if sha256(p) != r["feature_sha256"] or str(d["feature_version"]) != FEATURE_VERSION_V140 \
                or str(d["raga"]) != r["raga_label"]:
            raise SystemExit("STOP: integrity check failed: " + r["clip"])
        out.append((r, dict(zip(("pcd", "up", "down"), compute_features(d["cents_gated"])))))
    if len(out) != 69 or len({r["raga_label"] for r, _ in out}) != 7:
        raise SystemExit("STOP: expected 69 clips of 7 ragas")          # L-056
    return out


def main():
    if os.path.exists(MODELS):
        raise SystemExit("STOP: %s already exists; never overwritten" % MODELS)
    by = defaultdict(list)
    for r, f in load_v140():
        by[r["raga_label"]].append(f)
    os.makedirs(os.path.join(MODELS, "pcd_stats"))
    os.makedirs(os.path.join(MODELS, "dyad_stats"))
    for raga, fs in by.items():
        mean = {k: np.mean([f[k] for f in fs], axis=0) for k in ("pcd", "up", "down")}
        np.savez(os.path.join(MODELS, "pcd_stats", raga + "_pcd_stats.npz"),
                 mean_pcd=mean["pcd"], clip_count=len(fs))
        np.savez(os.path.join(MODELS, "dyad_stats", raga + "_dyad_stats.npz"),
                 mean_up=mean["up"], mean_down=mean["down"], clip_count=len(fs))
    with open(os.path.join(MODELS, "meta.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(version=FEATURE_VERSION_V140, clips={r: len(v) for r, v in sorted(by.items())},
                       manifest_sha256_lf=MANIFEST_SHA256_LF, commit=_git_commit(),
                       script_sha256=sha256(os.path.abspath(__file__)), versions=_versions()),
                  fh, indent=1, default=str)
    print("built %d raga models in %s" % (len(by), MODELS))
    print({r: len(v) for r, v in sorted(by.items())})


if __name__ == "__main__":
    main()
