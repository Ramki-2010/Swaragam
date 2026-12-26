"""
Checks for the home-beta recogniser.  Writes one folder under "Tonic results/" (gitignored).

1. Leave-one-out through beta_recognize.py's own feature and scoring code must give the recorded
   v1.4.0 result, 32/8/29 with the right raga first on 48 of 69.
2. Full path from audio on the first clip of three ragas, with the stored Sa: f0 and gated cents must
   equal the stored arrays.  Those clips are in the models, so their answers are not accuracy.
3. EXPLORATORY, rule fixed before the run, no pass mark, nothing tuned: what a 12-note Sa picker
   loses.  Models stay as built; only the held-out clip's Sa is replaced by the nearest equal-tempered
   semitone (A4 = 440) of its stored Sa, and it is gated and scored again.
"""
import csv
import json
import os
import time
from collections import Counter

import numpy as np

import beta_recognize as B
import sandbox_tonic_common as T
from beta_build_models import load_v140
from build_dataset_v140 import OUT_FEAT

SEED = os.path.join(T.ROOT, "datasets", "seed_carnatic")
KEYS = ("pcd", "up", "down")


def stop(msg):
    raise SystemExit("STOP: " + msg)


def nearest_semitone(hz):
    return 440.0 * 2 ** (round(12 * np.log2(hz / 440.0)) / 12)


def main():
    data = load_v140()
    stored = [np.load(os.path.join(OUT_FEAT, r["feature_file"])) for r, _ in data]
    feats = [dict(zip(KEYS, B.R_features(d["cents_gated"]))) for d in stored]

    def fold(i):
        by = {}
        for j, (r, _) in enumerate(data):
            if j != i:
                by.setdefault(r["raga_label"], []).append(feats[j])
        return {g: dict(pcd=np.mean([f["pcd"] for f in v], axis=0),
                        mean_up=np.mean([f["up"] for f in v], axis=0),
                        mean_down=np.mean([f["down"] for f in v], axis=0)) for g, v in by.items()}

    rows = []
    for i, (r, _) in enumerate(data):
        true, models = r["raga_label"], fold(i)
        d = stored[i]
        x = B.score(*[feats[i][k] for k in KEYS], models)
        near = nearest_semitone(float(d["sa_hz"]))
        y = B.recognise_pitch(d["f0"], d["voiced_flag"].astype(bool), near, models)
        rows.append(dict(clip=r["clip"], raga=true,
                         off_cents=round(float(1200 * np.log2(near / float(d["sa_hz"]))), 1),
                         first=x["ranking"][0][0], answer=x["raga"] or "UNKNOWN",
                         picker_first=y["ranking"][0][0] if "ranking" in y else "-",
                         picker_answer=y.get("raga") or y["status"]))

    def tally(a, f):
        c = sum(r[a] == r["raga"] for r in rows)
        w = sum(r[a] not in (r["raga"], "UNKNOWN", "cant_tell", "couldnt_process") for r in rows)
        return (c, w, len(rows) - c - w, sum(r[f] == r["raga"] for r in rows))

    exact, picker = tally("answer", "first"), tally("picker_answer", "picker_first")
    if exact != (32, 8, 29, 48):
        stop("leave-one-out gives %s, not 32/8/29 with 48 first" % (exact,))
    print("check 1 passed: 32/8/29, right raga first 48")

    paths = []
    for raga in ("Mohanam", "Kalyani", "Saveri"):
        i, (r, _) = next((i, x) for i, x in enumerate(data) if x[0]["raga_label"] == raga)
        d = stored[i]
        f0, voiced = B.extract(os.path.join(SEED, r["seed_file"]))
        keep, cents = T.gate_repaired(f0, float(d["sa_hz"]), voiced)
        if not (np.array_equal(f0, d["f0"], equal_nan=True) and np.array_equal(cents[keep], d["cents_gated"])):
            stop("audio path differs from the stored features: " + r["clip"])
        paths.append(r["clip"])
    print("check 2 passed: audio path equals the stored features on %d clips" % len(paths))

    off = np.abs([r["off_cents"] for r in rows])
    per = {g: (sum(r["picker_answer"] == g for r in rows if r["raga"] == g),
               sum(r["picker_first"] == g for r in rows if r["raga"] == g), n)
           for g, n in sorted(Counter(r["raga"] for r in rows).items())}
    print("check 3 (exploratory): 12-note picker correct/wrong/UNKNOWN %d/%d/%d, right raga first %d" % picker)
    print("  Sa moved by: median %.0f cents, max %.0f, over 25 cents on %d clips" % (
        np.median(off), off.max(), (off > 25).sum()))
    print("  per raga (named right, ranked first, n):", per)

    out = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_beta_checks"))
    os.makedirs(out)
    with open(os.path.join(out, "per_clip.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(out, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(exact=exact, picker=picker, audio_checked=paths, per=per,
                       median_off=float(np.median(off)), max_off=float(off.max())), fh, indent=1)
    print("written", out)


if __name__ == "__main__":
    main()
