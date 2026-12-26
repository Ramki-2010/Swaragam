"""
Loader for the Zenodo 7278506 features (pitch and tonic, no audio; CC BY 4.0), kept in
datasets/raga_recognition_features/ (gitignored; ADR-022: nothing from it enters the repository).

`python scripts/sandbox_external_common.py` finds recordings that are also in our 69 clips, by melody.  It uses no
raga score.  Writes one folder under "Tonic results/".
"""
import concurrent.futures as cf
import csv
import json
import os
import time
import zipfile

import librosa
import numpy as np

import sandbox_tonic_common as T
from build_dataset_v140 import OUT_FEAT, OUT_MANIFEST, rows_of

ZIP = os.path.join(T.ROOT, "datasets", "raga_recognition_features", "features.zip")
INFO = "RagaDataset/Carnatic/_info_/"
NAMES = {"Kalyāṇi": "Kalyani", "Bhairavi": "Bhairavi", "Mōhanaṁ": "Mohanam", "Sāvēri": "Saveri",
         "Tōḍi": "Thodi", "Śankarābharaṇaṁ": "Shankarabharanam"}
HOP = 512 / 22050                       # our extractor's frame step, seconds
FMIN = librosa.note_to_hz("C1")
STEP, LAG_MIN = 0.1, 60                 # overlap check: seconds per point, seconds of overlap needed


def entries():
    with zipfile.ZipFile(ZIP) as z:
        names = json.loads(z.read(INFO + "ragaId_to_ragaName_mapping.json"))
        table = json.loads(z.read(INFO + "path_mbid_ragaid.json"))
    out = [dict(mbid=k, raga=NAMES[names[e["ragaid"]]], path=e["path"]) for k, e in table.items()
           if names[e["ragaid"]] in NAMES]
    out.sort(key=lambda e: e["path"])
    if len(out) != 72 or any(sum(e["raga"] == r for e in out) != 12 for r in NAMES.values()):
        raise SystemExit("STOP: expected 12 recordings in each of 6 ragas")
    return out


def read(e):
    """(times, hz with 0 = unvoiced, tonic, tani segments) of one recording, as published."""
    base = e["path"].replace("/audio/", "/features/")
    with zipfile.ZipFile(ZIP) as z:
        a = np.array(z.read(base + ".pitch").split(), dtype=float).reshape(-1, 2)
        sa = float(z.read(base + ".tonicFine").split()[0])
        tani = np.array(z.read(base + ".taniSegKNN").split(), dtype=float).reshape(-1, 2)
    return a[:, 0], a[:, 1], sa, tani


def like_ours(t, hz, seconds=None):
    """Same frame step and same 10-cent pitch grid as our extractor; unvoiced is NaN."""
    k = np.arange(int(min(t[-1], seconds or t[-1]) / HOP))
    f = hz[np.clip(np.searchsorted(t, k * HOP), 0, len(t) - 1)]
    f = np.where(f > 0, f, np.nan)
    return FMIN * 2 ** (np.round(120 * np.log2(f / FMIN)) / 120)


def our_mbids():
    """MusicBrainz id -> our clip, for the clips cut from Saraga (exact: folder of the recorded source entry)."""
    table = os.path.join(T.ROOT, "datasets", "staging_saraga", "saraga1.5_carnatic", "file_paths.csv")
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
    with open(table, encoding="utf-8") as fh:
        db = [(r["filepath"].split("/"), r["mbid"]) for r in csv.DictReader(fh)]
    out, words = {}, lambda s: {w for w in "".join(c if c.isalnum() else " " for c in s.lower()).split()}
    clips = [r for r in rows_of(OUT_MANIFEST) if r["source_group"] == "saraga"]
    for r in clips:
        concert, title = r["source_entry"].split("/")[1:3]
        hit = [(len(words(k[0]) & words(concert)), m) for k, m in db if norm(k[1]) == norm(title)]
        out[max(hit)[1]] = r["clip"]
    if len(clips) != 26 or len(out) != 26:
        raise SystemExit("STOP: expected 26 Saraga clips with distinct ids, got %d of %d" % (len(out), len(clips)))
    return out


def gated(e, seconds=360):
    """Gated cents of one published recording through our repaired gate; drum solos count as unvoiced."""
    t, hz, sa, tani = read(e)
    f0 = like_ours(t, hz, seconds)
    k = np.arange(len(f0)) * HOP
    for a, b in tani:
        f0[(k >= a) & (k <= b)] = np.nan
    keep, c = T.gate_repaired(f0, sa, ~np.isnan(f0))
    return dict(cents=c[keep], sa=sa, voiced=float((~np.isnan(f0)).mean()), kept=int(keep.sum()), frames=len(f0))


def control(job):
    """One recording held by both: our Sa and histogram against the published pitch through this loader."""
    e, clip = job
    d = np.load(os.path.join(OUT_FEAT, next(r["feature_file"] for r in rows_of(OUT_MANIFEST) if r["clip"] == clip)))
    g = gated(e)
    h = [np.histogram(x, bins=72, range=(0, 1200), density=True)[0] for x in (d["cents_gated"], g["cents"])]
    diff = (1200 * np.log2(g["sa"] / float(d["sa_hz"])) + 600) % 1200 - 600
    return clip, diff, float(np.corrcoef(h)[0, 1]), g["kept"], len(d["cents_gated"])


def grid(e):
    """Largest distance, in cents, of any published pitch from our 10-cent grid."""
    _, hz, _, _ = read(e)
    x = 120 * np.log2(hz[hz > 0] / FMIN)
    return float(10 * np.abs(x - np.round(x)).max())


def onehot(f0, hop):
    """12 rows: is the pitch in this semitone class (absolute pitch, octave ignored) at each point."""
    f = f0[np.round(np.arange(0, len(f0) * hop - STEP, STEP) / hop).astype(int)]
    m = np.full(len(f), -1)
    ok = ~np.isnan(f)
    m[ok] = np.round(12 * np.log2(f[ok] / 440)).astype(int) % 12
    return (m[None] == np.arange(12)[:, None]).astype(np.float32)


def overlap(e):
    """Best-aligned share of equal semitone classes with each of our clips."""
    t, hz, _, _ = read(e)
    X = onehot(np.where(hz > 0, hz, np.nan), np.median(np.diff(t)))
    out = []
    for r in rows_of(OUT_MANIFEST):
        Y = onehot(np.load(os.path.join(OUT_FEAT, r["feature_file"]))["f0"], HOP)
        n = 1 << int(np.ceil(np.log2(X.shape[1] + Y.shape[1])))
        c = lambda A, B: np.fft.irfft((np.fft.rfft(A, n) * np.conj(np.fft.rfft(B, n))).sum(0), n)
        hit, both = c(X, Y), c(X.sum(0, keepdims=True), Y.sum(0, keepdims=True))
        s = np.where(both * STEP >= LAG_MIN, hit / np.maximum(both, 1), 0)
        i = int(np.argmax(s))
        out.append((float(s[i]), float((i if i < X.shape[1] else i - n) * STEP), r["clip"], r["raga_label"]))
    return sorted(out, reverse=True)[:3]


def main():
    t0, E, ours = time.time(), entries(), our_mbids()
    shared = [(e, ours[e["mbid"]]) for e in E if e["mbid"] in ours]
    with cf.ProcessPoolExecutor(8) as ex:
        a, b, c = ex.map(overlap, E), ex.map(grid, E), ex.map(control, shared)
        res, off, ctl = list(a), list(b), list(c)
    print("largest distance from our 10-cent grid, all 72: %.4f cents" % max(off))
    print("shared by id: %d.  Sa difference in cents, histogram correlation, frames kept there / here" % len(shared))
    for r in ctl:
        print("  %-50s %+7.1f  %.3f  %d / %d" % r)
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_external_overlap"))
    os.makedirs(d)
    with open(os.path.join(d, "overlap.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["mbid", "raga", "recording", "match", "offset_s", "our_clip", "our_raga", "second_match", "same_id_clip"])
        for e, r in sorted(zip(E, res), key=lambda x: -x[1][0][0]):
            row = [e["mbid"], e["raga"], "/".join(e["path"].split("/")[4:7]), "%.3f" % r[0][0], "%.1f" % r[0][1],
                   r[0][2], r[0][3], "%.3f" % r[1][0], ours.get(e["mbid"], "")]
            w.writerow(row)
            print("%s %6s %-16s %-62s ~ %s (next %s) %s" % (row[3], row[4], row[1], row[2][:62], row[5][:42], row[7], "SAME ID" if row[8] else ""))
    print("artifacts: %s  (%.0f s)" % (d, time.time() - t0))


if __name__ == "__main__":
    main()
