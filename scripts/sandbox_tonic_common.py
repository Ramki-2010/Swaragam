"""
Shared helpers for the TONIC sandbox scripts (docs/research/TONIC/).

Read-only on the project: loads the 69-clip version (manifest_next.csv,
pcd_results/features_next) and the outside Sa values.  Nothing is written here.

Outside Sa values stay OUT of the repository (ADR-022).  They are read from:
  - the Saraga zip, `*.ctonic.txt` (automatic values; "Derived" per Saraga)
  - datasets/carnatic_varnam_1.0/.../tonics.yaml (one value per performer)
"""
import csv
import os
import re
import zipfile

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEAT = os.path.join(ROOT, "pcd_results", "features_next")
MANIFEST = os.path.join(ROOT, "docs", "benchmark", "manifest_next.csv")
VARNAM_YAML = os.path.join(ROOT, "datasets", "carnatic_varnam_1.0", "Notations_Annotations",
                           "annotations", "tonics.yaml")
RESULTS = os.path.join(ROOT, "Tonic results")
DEFAULT_ZIP = r"G:\Swaragam\Datasets\Audio\saraga1.5_carnatic.zip"

WINDOW, DRIFT, VOICED = 10, 25, 0.6      # production gate parameters (checked in load_clips)

# Standard scale degrees in semitones from Sa, used only for the label-based scale-fit check.
SCALES = {"Abhogi": [0, 2, 3, 5, 9], "Kalyani": [0, 2, 4, 6, 7, 9, 11],
          "Shankarabharanam": [0, 2, 4, 5, 7, 9, 11], "Mohanam": [0, 2, 4, 7, 9],
          "Thodi": [0, 1, 3, 5, 7, 8, 10], "Saveri": [0, 1, 4, 5, 7, 8, 11],
          "Bhairavi": [0, 2, 3, 5, 7, 8, 9, 10]}


def fold(cents):
    """Difference folded to -600..600 cents."""
    return (np.asarray(cents) + 600) % 1200 - 600


def load_clips():
    clips = []
    with open(MANIFEST, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            d = np.load(os.path.join(FEAT, r["feature_file"]), allow_pickle=True)
            if (int(d["window_size"]), int(d["drift_threshold"]),
                    float(d["voiced_ratio_threshold"])) != (WINDOW, DRIFT, VOICED):
                raise SystemExit("STOP: gate parameters differ in %s" % r["clip"])
            clips.append(dict(clip=r["clip"], raga=r["raga_label"], src=r["source_group"],
                              seed_file=r["seed_file"], source_entry=r["source_entry"],
                              feature_file=r["feature_file"], f0=d["f0"],
                              voiced=d["voiced_flag"].astype(bool), sa=float(d["sa_hz"]),
                              cents_gated=d["cents_gated"]))
    if len(clips) != 69:
        raise SystemExit("STOP: expected 69 clips, found %d" % len(clips))      # L-056
    return clips


def add_outside_sa(clips, zip_path=DEFAULT_ZIP):
    """Set clip['ref'] (Hz or None) and clip['ref_src'].  Expects 44 matches."""
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    ton = {}
    with zipfile.ZipFile(zip_path) as z:
        for n in z.namelist():
            if n.endswith(".ctonic.txt") and "__MACOSX" not in n:
                ton[n] = float(z.read(n).decode().split()[0])
    var = {}
    with open(VARNAM_YAML, encoding="utf-8") as fh:
        for line in fh:
            m = re.match(r"\s*([A-Za-z]+)\s*:\s*([\d.]+)", line)
            if m:
                var[m.group(1).lower()] = float(m.group(2))
    for c in clips:
        c["ref"], c["ref_src"], c["ref_entry"] = None, None, None
        if c["src"] == "varnam":
            p = re.search(r"varnam-by-([a-z]+)-in", c["clip"]).group(1)
            c["ref"], c["ref_src"] = var[p], "varnam yaml"
        elif c["src"] == "saraga":
            title = re.sub(r"\.(vocal|demucs-vocal|vocal-s)$", "", c["clip"])
            key = norm(title.split(" - ", 1)[-1])
            perf = norm(title.split(" - ")[0]) if " - " in title else ""
            hits = [n for n in ton
                    if norm(os.path.basename(n)[:-11].split(" - ", 1)[-1]) == key
                    and (not perf or perf in norm(n))]
            if c["source_entry"]:
                hits = [n for n in hits
                        if os.path.dirname(n) == os.path.dirname(c["source_entry"])] or hits
            if len(hits) != 1:
                raise SystemExit("STOP: %d Sa files match %s" % (len(hits), c["clip"]))
            c["ref"], c["ref_src"], c["ref_entry"] = ton[hits[0]], "saraga ctonic", hits[0]
    if sum(c["ref"] is not None for c in clips) != 44:
        raise SystemExit("STOP: expected 44 clips with an outside Sa")          # L-056
    return clips


def _windows(n):
    return np.arange(max(n - WINDOW, 0))[:, None] + np.arange(WINDOW)


def _spread(starts, n):
    m = np.zeros(n, bool)
    for i in np.where(starts)[0]:
        m[i:i + WINDOW] = True
    return m


def gate_current(f0, sa, voiced):
    """The production gate, vectorised.  Returns (kept mask, folded cents)."""
    ok = ~np.isnan(f0)
    c = np.zeros(len(f0))
    c[ok] = np.mod(1200 * np.log2(f0[ok] / sa), 1200)        # unvoiced stay at 0 = Sa
    idx = _windows(len(f0))
    w, h = c[idx], WINDOW // 2
    keep = (voiced[idx].mean(1) >= VOICED) & \
           (np.abs(w[:, h:].mean(1) - w[:, :h].mean(1)) < DRIFT)
    return _spread(keep, len(f0)), c


def gate_repaired(f0, sa, voiced):
    """Same window, drift and voiced-ratio parameters, two faults removed:
    drift is measured on unfolded cents over voiced frames only, and unvoiced
    frames are never kept.  A half with no voiced frame cannot pass."""
    ok = ~np.isnan(f0)
    u = np.zeros(len(f0))
    u[ok] = 1200 * np.log2(f0[ok] / sa)
    idx, h = _windows(len(f0)), WINDOW // 2
    w, v = u[idx], ok[idx]
    n1, n2 = v[:, :h].sum(1), v[:, h:].sum(1)
    both = (n1 > 0) & (n2 > 0)
    m1 = (w[:, :h] * v[:, :h]).sum(1) / np.maximum(n1, 1)
    m2 = (w[:, h:] * v[:, h:]).sum(1) / np.maximum(n2, 1)
    keep = (voiced[idx].mean(1) >= VOICED) & both & (np.abs(m2 - m1) < DRIFT)
    return _spread(keep, len(f0)) & ok, np.where(ok, np.mod(u, 1200), 0.0)


def scale_fit(f0, sa, raga):
    """Share of voiced frames nearest a scale note of the labelled raga,
    rescaled so that 0 is chance and 1 is every frame."""
    v = f0[~np.isnan(f0)]
    c = np.round(1200 * np.log2(v / sa) / 100).astype(int) % 12
    k = len(SCALES[raga]) / 12
    return float((np.isin(c, SCALES[raga]).mean() - k) / (1 - k))
