"""
Home-beta recogniser: the singer gives Sa; features match the v1.4.0 models.

Differs from recognize_raga_v12.py in three ways only: Sa is supplied (never estimated), the repaired
stability gate is applied, as it was to the models, and a take with fewer than MIN_NOTES different steady
notes is refused.  Scoring, weights and margins are
imported from recognize_raga_v12.py unchanged.  Not a baseline; v1.3.2 stays canonical.

Usage: python scripts/beta_recognize.py AUDIO --sa D#        (note name, A4 = 440)
       python scripts/beta_recognize.py AUDIO --sa 155.6     (Hz; the octave does not matter)
       python scripts/beta_recognize.py AUDIO --sa-audio SA_HELD   (measures Sa first)
Prints one JSON object: status is "named", "cant_tell" or "couldnt_process".
"""
import argparse
import contextlib
import io
import json
import os

import librosa
import numpy as np

import fast_pyin
import s72_features as S72
import sandbox_tonic_common as T
from feature_constants import FEATURE_VERSION_V140

with contextlib.redirect_stdout(io.StringIO()):
    import recognize_raga_v12 as R
    from extract_pitch_batch_v12 import FMAX, FMIN, MAX_DURATION_SEC, SR

MODELS = os.path.join(T.ROOT, "pcd_results", "beta_models", FEATURE_VERSION_V140)
NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
MIN_FRAMES, MIN_GATING = 200, 0.05          # the limits build_dataset_v140.py uses
# Fewest notes in any Carnatic raga (M. Balamuralikrishna's three-note ragas; secondary source, Wikipedia): a definition, not a tuned figure.  It stops held
# notes, which the scoring would name.  Passing it does not show that the input is a raga: glides and random notes pass.
MIN_NOTES = 3
# What counts as a held note: rule and its reasons in docs/research/TONIC/BETA.md, last section.  Used by this check only, never by the scoring.
NOTE_FRAMES, NOTE_BAND, NOTE_APART, NOTE_SHARE = S72.MIN_RUN, 50.0, 75.0, 1.0       # about 0.12 s; cents; cents; share of the kept frames (1.0 = not set yet)


def sa_to_hz(text):
    """Note name (equal temperament, A4 = 440, octave 3) or a frequency in Hz."""
    name = str(text).strip().upper()
    if name in NOTES:
        return 440.0 * 2 ** ((NOTES.index(name) + 48 - 69) / 12)
    hz = float(name)                                        # ValueError if neither
    if not 50 <= hz <= 1000:
        raise ValueError("Sa in Hz must be between 50 and 1000")
    return hz


# Held-Sa measurement: the rules of sandbox_tonic_listen.py (densest cluster within 40 cents in one
# octave, its median, at least 60% of voiced frames in it, about 1 s of voice). pYIN only decides which
# frames are voiced; the pitch is interpolated YIN, because pYIN's 10-cent steps are too coarse here.
SA_SECONDS, SA_HOP, SA_WINDOW, SA_STEADY = 20, 512, 40.0, 0.6
SA_MIN_FRAMES = int(np.ceil(1.0 * SR / SA_HOP))


def measure_sa(audio_path):
    """Sa of one held note: {"status": "measured", "sa_hz", "note", "steady"} or couldnt_process."""
    try:
        y, sr = librosa.load(audio_path, sr=SR, duration=SA_SECONDS)
        voiced = fast_pyin.pyin(y, fmin=70, fmax=700, sr=sr, hop_length=SA_HOP)[1]
        f0 = librosa.yin(y, fmin=70, fmax=700, sr=sr, hop_length=SA_HOP)
    except Exception as e:
        return dict(status="couldnt_process", reason="%s: %s" % (type(e).__name__, e))
    f0 = f0[voiced[:len(f0)]]
    if len(f0) < SA_MIN_FRAMES:
        return dict(status="couldnt_process", reason="no clear note; hold Sa for at least 2 seconds")
    cents = (1200 * np.log2(f0 / 100.0)) % 1200
    gap = (cents[:, None] - cents[None, :] + 600) % 1200 - 600
    counts = (np.abs(gap) <= SA_WINDOW).sum(axis=1)
    best = int(np.argmax(counts))
    steady = counts[best] / len(cents)
    if steady < SA_STEADY:
        return dict(status="couldnt_process", reason="the note moved too much; hold one steady Sa")
    near = np.abs(gap[:, best]) <= SA_WINDOW
    centre = cents[best] + np.median(gap[near, best])
    # report it in the octave that was actually sung
    ref = 100.0 * 2 ** (centre / 1200)
    hz = float(ref * 2 ** np.round(np.log2(np.median(f0[near]) / ref)))
    note = NOTES[int(np.round(12 * np.log2(hz / 440.0) + 69)) % 12]
    return dict(status="measured", sa_hz=round(hz, 3), note=note, steady=round(float(steady), 2))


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
    f0, voiced, _ = fast_pyin.pyin(y, fmin=FMIN, fmax=FMAX, sr=sr)
    return f0, voiced


def distinct_notes(gated, share=None):
    """How many different notes are held.  Stretches of NOTE_FRAMES frames that stay within NOTE_BAND cents are steady; a note counts if steady stretches around it
    make up NOTE_SHARE of all kept frames; the answer is the most such notes that lie at least NOTE_APART cents from each other, octaves ignored.
    A note that wavers across the border between two semitones stays one, and a short slide into a note adds none."""
    c, share = np.asarray(gated, dtype=float), NOTE_SHARE if share is None else share
    if len(c) < NOTE_FRAMES:
        return 0
    w = np.lib.stride_tricks.sliding_window_view(c, NOTE_FRAMES)
    d = (w - w[:, :1] + 600) % 1200 - 600
    steady = np.ptp(d, axis=1) <= NOTE_BAND + 1e-6
    notes, n = np.unique(np.round(w[:, 0] + np.median(d, axis=1), 3)[steady] % 1200, return_counts=True)
    near = np.abs((notes[:, None] - notes[None] + 600) % 1200 - 600) < NOTE_APART / 2
    notes = notes[near @ n >= share * len(c)]
    most = 0
    for first in notes:
        k, last = 1, 0.0
        for x in np.sort((notes - first) % 1200):
            if x - last >= NOTE_APART - 1e-6 and 1200 - x >= NOTE_APART - 1e-6:
                k, last = k + 1, x
        most = max(most, k)
    return most


def recognise_pitch(f0, voiced, sa_hz, models):
    keep, cents = T.gate_repaired(f0, sa_hz, voiced)
    gated = cents[keep]
    ratio = keep.sum() / max(int(voiced.sum()), 1)
    info = dict(sa_hz=round(float(sa_hz), 3), model_version=FEATURE_VERSION_V140,
                kept_frames=int(len(gated)), gating_ratio=round(float(ratio), 3))
    if len(gated) < MIN_FRAMES or ratio < MIN_GATING:
        return dict(status="couldnt_process", reason="not enough steady singing", **info)
    info["distinct_notes"] = distinct_notes(gated)
    if info["distinct_notes"] < MIN_NOTES:
        return dict(status="couldnt_process", reason="fewer than 3 different steady notes; sing a longer phrase or the "
                    "full scale, holding some notes", **info)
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
    how = ap.add_mutually_exclusive_group(required=True)
    how.add_argument("--sa", help="note name (C..B) or Hz")
    how.add_argument("--sa-audio", help="recording of Sa held for a few seconds")
    a = ap.parse_args()
    if a.sa_audio:
        m = measure_sa(a.sa_audio)
        print(json.dumps(m))
        if m["status"] != "measured":
            raise SystemExit(1)
        a.sa = m["sa_hz"]
    print(json.dumps(recognise(a.audio, a.sa), indent=1))
