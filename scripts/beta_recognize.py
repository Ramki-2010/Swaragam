"""
Home-beta recogniser: the singer gives Sa; features match the v1.4.0 models.

Differs from recognize_raga_v12.py in two ways only: Sa is supplied (never estimated), and the
repaired stability gate is applied, as it was to the models.  Scoring, weights and margins are
imported from recognize_raga_v12.py unchanged.  Not a baseline; v1.3.2 stays canonical.

Usage: python scripts/beta_recognize.py AUDIO --sa D#        (note name, A4 = 440)
       python scripts/beta_recognize.py AUDIO --sa 155.6     (Hz; the octave does not matter)
Prints one JSON object: status is "named", "cant_tell" or "couldnt_process".
"""
import argparse
import contextlib
import io
import json
import os

import librosa
import numpy as np

import sandbox_tonic_common as T
from feature_constants import FEATURE_VERSION_V140

with contextlib.redirect_stdout(io.StringIO()):
    import recognize_raga_v12 as R
    from extract_pitch_batch_v12 import FMAX, FMIN, MAX_DURATION_SEC, SR

MODELS = os.path.join(T.ROOT, "pcd_results", "beta_models", FEATURE_VERSION_V140)
NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
MIN_FRAMES, MIN_GATING = 200, 0.05          # the limits build_dataset_v140.py uses


def sa_to_hz(text):
    """Note name (equal temperament, A4 = 440, octave 3) or a frequency in Hz."""
    name = str(text).strip().upper()
    if name in NOTES:
        return 440.0 * 2 ** ((NOTES.index(name) + 48 - 69) / 12)
    hz = float(name)                                        # ValueError if neither
    if not 50 <= hz <= 1000:
        raise ValueError("Sa in Hz must be between 50 and 1000")
    return hz


def load_models(folder=MODELS):
    models = R.load_aggregated_models(folder)
    if len(models) != 7:
        raise RuntimeError("beta models missing or incomplete in %s; run beta_build_models.py" % folder)
    return models


def score(pcd, up, down, models):
    """Production scoring and margins on ready-made features."""
    s = R._score_models(pcd, up, down, models, R.PCD_WEIGHT, R.DYAD_WEIGHT,
                        pcd_weights=R.compute_pcd_weights(models))
    ranked = sorted(s.items(), key=lambda x: x[1], reverse=True)
    margin = float(ranked[0][1] - ranked[1][1])
    tier = "HIGH" if margin >= R.MARGIN_STRICT else "MODERATE" if margin >= R.MIN_MARGIN_FINAL else "UNKNOWN"
    return dict(status="cant_tell" if tier == "UNKNOWN" else "named",
                raga=None if tier == "UNKNOWN" else ranked[0][0],
                ranking=[(k, float(v)) for k, v in ranked], margin=margin, tier=tier)


def extract(audio_path):
    """Pitch track with the extraction settings the models were built from."""
    y, sr = librosa.load(audio_path, sr=SR, duration=MAX_DURATION_SEC)
    f0, voiced, _ = librosa.pyin(y, fmin=FMIN, fmax=FMAX, sr=sr)
    return f0, voiced


def recognise_pitch(f0, voiced, sa_hz, models):
    keep, cents = T.gate_repaired(f0, sa_hz, voiced)
    gated = cents[keep]
    ratio = keep.sum() / max(int(voiced.sum()), 1)
    info = dict(sa_hz=round(float(sa_hz), 3), model_version=FEATURE_VERSION_V140,
                kept_frames=int(len(gated)), gating_ratio=round(float(ratio), 3))
    if len(gated) < MIN_FRAMES or ratio < MIN_GATING:
        return dict(status="couldnt_process", reason="not enough steady singing", **info)
    return dict(score(*R_features(gated), models), **info)


def R_features(gated):
    """PCD and directional dyads exactly as the models were built."""
    hist, _ = np.histogram(gated, bins=R.N_BINS, range=(0, 1200))
    up, down = R.compute_directional_dyads(gated)
    return hist / (hist.sum() + R.EPS), up, down


def recognise(audio_path, sa, models=None):
    sa_hz = sa_to_hz(sa)                                    # a bad Sa is the caller's error
    models = models or load_models()                        # missing models raise
    try:
        f0, voiced = extract(audio_path)
    except Exception as e:                                  # unreadable audio
        return dict(status="couldnt_process", reason="%s: %s" % (type(e).__name__, e),
                    sa_hz=round(sa_hz, 3), model_version=FEATURE_VERSION_V140)
    return recognise_pitch(f0, voiced, sa_hz, models)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--sa", required=True, help="note name (C..B) or Hz")
    a = ap.parse_args()
    print(json.dumps(recognise(a.audio, a.sa), indent=1))
