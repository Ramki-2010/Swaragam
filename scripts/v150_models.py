"""
The v1.5.0 raga models (ADR-023): dataset v1.4.0 clips through the spread histogram (S72).

python scripts/v150_models.py      builds pcd_results/beta_models/v1.5.0/ (local, gitignored); refuses to overwrite.
load() and score() use them.       They are kept in one file, models.npz, which R.load_aggregated_models cannot read, on purpose:
the v1.4 path computes the old histogram, and mixing the two would be silent (the kind of fault in BUG-022).

Scoring, weights and margins are imported from recognize_raga_v12.py unchanged.  The home beta does not use this.
v1.3.2 stays canonical; FEATURE_VERSION is not changed, since no cached clip file changes.
"""
import contextlib
import hashlib
import io
import json
import os

import numpy as np

import s72_features as S72
import sandbox_tonic_common as T
from feature_constants import FEATURE_VERSION_V140

with contextlib.redirect_stdout(io.StringIO()):
    import recognize_raga_v12 as R

MODEL_VERSION = "v1.5.0"
FEATURE_TYPE = "S72"
MODELS = os.path.join(T.ROOT, "pcd_results", "beta_models", MODEL_VERSION)
KEYS = {"pcd": (72,), "mean_up": (5184,), "mean_down": (5184,)}
RAGAS = 7
MIN_FRAMES = 200                # as build_dataset_v140.py and beta_recognize.py; the gating-ratio limit is the caller's to check


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def sha256_text(path):
    """Of a script, with LF line endings: Git may rewrite them on checkout, which changes nothing that matters."""
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read().replace(b"\r\n", b"\n")).hexdigest()


def features(cents):
    """(pcd, up, down) with the dyads as vectors, the shape the production scorer takes."""
    pcd, up, down = S72.features(cents)
    return pcd, up.ravel(), down.ravel()


def average(feats):
    """One raga model: the mean of its clips' (pcd, up, down)."""
    return {k: np.mean([f[i] for f in feats], axis=0) for i, k in enumerate(KEYS)}


def score(cents, models):
    """Gated cents (on the tracker's 10-cent grid) -> ranking, margin and tier.  Off-grid or too little pitch raises ValueError."""
    if len(cents) < MIN_FRAMES:
        raise ValueError("fewer than %d steady frames" % MIN_FRAMES)
    s = R._score_models(*features(cents), models, R.PCD_WEIGHT, R.DYAD_WEIGHT, pcd_weights=R.compute_pcd_weights(models))
    ranked = sorted(s.items(), key=lambda x: x[1], reverse=True)
    margin = float(ranked[0][1] - ranked[1][1])
    tier = "HIGH" if margin >= R.MARGIN_STRICT else "MODERATE" if margin >= R.MIN_MARGIN_FINAL else "UNKNOWN"
    return dict(ranking=[(k, float(v)) for k, v in ranked], margin=margin, tier=tier)


def load(folder=MODELS):
    """{raga: {pcd, mean_up, mean_down}}, or RuntimeError if missing, altered, of another kind, or built by another
    version of s72_features.py (old models would otherwise silently score new features)."""
    path = os.path.join(folder, "models.npz")
    try:
        with open(os.path.join(folder, "meta.json"), encoding="utf-8") as fh:
            meta = json.load(fh)
        ok = (meta["model_version"], meta["feature_type"]) == (MODEL_VERSION, FEATURE_TYPE) \
            and meta["models_sha256"] == sha256(path) and meta["script_sha256"]["s72_features.py"] == sha256_text(S72.__file__)
    except (OSError, KeyError, ValueError) as e:
        raise RuntimeError("v1.5.0 models missing or unreadable in %s (%s); run v150_models.py" % (folder, e))
    if not ok:
        raise RuntimeError("the models in %s are not the ones v150_models.py built" % folder)
    with np.load(path) as d:
        shapes = {k: d[k].shape for k in d.files}
        if len(meta["clips"]) != RAGAS or shapes != {r + "." + k: s for r in meta["clips"] for k, s in KEYS.items()}:
            raise RuntimeError("the models in %s are incomplete or of the wrong shape" % folder)
        return {r: {k: d[r + "." + k] for k in KEYS} for r in meta["clips"]}


def clips():
    """[(raga, gated cents)] of the 69 v1.4.0 clips, every hash checked, or stop."""
    from build_dataset_v140 import OUT_FEAT, OUT_MANIFEST, rows_of
    from sandbox_dataset_v140_loo import MANIFEST_SHA256_LF
    with open(OUT_MANIFEST, "rb") as fh:
        if hashlib.sha256(fh.read().replace(b"\r\n", b"\n")).hexdigest() != MANIFEST_SHA256_LF:
            raise SystemExit("STOP: manifest_v140.csv does not match the pinned SHA-256")
    out = []
    for r in rows_of(OUT_MANIFEST):
        p = os.path.join(OUT_FEAT, r["feature_file"])
        with np.load(p) as d:
            if sha256(p) != r["feature_sha256"] or str(d["feature_version"]) != FEATURE_VERSION_V140 \
                    or str(d["raga"]) != r["raga_label"]:
                raise SystemExit("STOP: integrity check failed: " + r["clip"])
            out.append((r["raga_label"], d["cents_gated"]))
    if len(out) != 69 or len({r for r, _ in out}) != 7:
        raise SystemExit("STOP: expected 69 clips of 7 ragas")          # L-056
    return out


def main():
    from sandbox_dataset_v140_loo import MANIFEST_SHA256_LF
    from sandbox_q003_bhairavi_pcd_diagnostic import _git_commit, _versions
    if os.path.exists(MODELS):
        raise SystemExit("STOP: %s already exists; never overwritten" % MODELS)
    by = {}
    for raga, cents in clips():
        by.setdefault(raga, []).append(features(cents))
    by = dict(sorted(by.items()))
    os.makedirs(MODELS)
    path = os.path.join(MODELS, "models.npz")
    np.savez(path, **{r + "." + k: v for r, fs in by.items() for k, v in average(fs).items()})
    here = os.path.dirname(os.path.abspath(__file__))
    meta = dict(model_version=MODEL_VERSION, feature_type=FEATURE_TYPE, dataset="v1.4.0", clips={r: len(v) for r, v in by.items()},
                manifest_sha256_lf=MANIFEST_SHA256_LF, models_sha256=sha256(path), commit=_git_commit(),
                script_sha256={f: sha256_text(os.path.join(here, f)) for f in ("v150_models.py", "s72_features.py")}, versions=_versions())
    with open(os.path.join(MODELS, "meta.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=1, default=str)
    print("built %d raga models in %s\n%s" % (len(by), MODELS, meta["clips"]))


if __name__ == "__main__":
    main()
