"""
The home beta's three-note check, set from held notes only.  Rule: docs/research/TONIC/BETA.md, last section.

    python scripts/sandbox_beta_notes.py held     how much of a held note, imitated or real, lies in one note region; what one and two notes give
    python scripts/sandbox_beta_notes.py same     answers of takes that pass the old and the new check are equal, and which takes change sides
"""
import glob
import itertools
import os
import sys

import numpy as np

import beta_recognize as B
import s72_features as S72
import sandbox_tonic_common as T

FPS = 22050 / 512


def held(place, vibrato, rate, wander, scoop, rise, rng):
    """Pitch track (Hz) of one note held for 30 s, on the tracker's 10-cent steps; Sa is 200 Hz."""
    n = int(30 * FPS)
    t = np.arange(n) / FPS
    slow = np.convolve(rng.normal(size=n + 42), np.ones(43) / 43, "valid")[:n]
    c = 700 + place + vibrato * np.sin(2 * np.pi * rate * t + rng.uniform(0, 6.3)) + wander * slow / slow.std()
    c -= scoop * np.clip(1 - (t % 4) / rise, 0, 1)
    f0 = 200 * 2 ** (np.round(c / 10) * 10 / 1200)
    f0[t % 4 > 3.7] = np.nan                                    # a breath
    return f0


def gated(f0, sa):
    v = ~np.isnan(f0)
    keep, c = T.gate_repaired(f0, sa, v)
    return c[keep]


def old_count(g):
    return len(set(np.round(S72._steady_notes(g) / 100).astype(int) % 12))


def imitated(seed):
    """Kept frames of 3600 imitated held notes."""
    rng = np.random.default_rng(seed)
    for place, vib, rate, wander, (scoop, rise) in itertools.product(range(0, 100, 5), (0, 15, 30, 50), (4, 5.5, 7), (0, 10, 20), ((0, .1), (100, .1), (100, .3), (200, .1), (200, .3), (200, .5))):
        if vib or rate == 4:
            yield gated(held(place, vib, rate, wander, scoop, rise, rng), 200.)


def held_notes():
    real = []
    for p in glob.glob(os.path.join(T.ROOT, "pcd_results", "home_takes", "Sa*")):
        f0, v = B.extract(p)
        for sa in (200., B.measure_sa(p)["sa_hz"]):
            keep, c = T.gate_repaired(f0, sa, v.astype(bool))
            real.append(c[keep])
    for seed in (0, 1):
        x = list(imitated(seed))
        one = [B.note_cover(g)[0] for g in x]
        two = [(B.note_cover(np.r_[a, b + 500 * (-1) ** k]) + [1.])[1] for k, (a, b) in enumerate(zip(x[::2], x[1::2]))]      # one take, two held notes a fourth or a fifth apart
        print("drawn with seed %d, %d held notes: least share in one region %.3f, 1st percentile %.3f; the same for two held notes, %d pairs, in two regions %.3f, %.3f" % (
            seed, len(x), min(one), np.percentile(one, 1), len(two), min(two), np.percentile(two, 1)))
        print("  refused with %d%%: %d of %d, two notes %d of %d; the old check refuses %d" % (100 * B.NOTE_COVER, sum(B.distinct_notes(g) < B.MIN_NOTES for g in x), len(x), sum(t >= B.NOTE_COVER for t in two), len(two),
                                                                                             sum(old_count(g) < B.MIN_NOTES for g in x)))
    print("real held Sa: %s" % [round(float(B.note_cover(g)[0]), 3) for g in real])


def same():
    import sandbox_outside_ragas as O
    models = B.load_models()
    sets, tab, equal = O.known(), {}, 0
    for s in ("69", "25"):
        for sec in (30, 60):
            n = int(sec * 22050) // 512 + 1
            for q in sets[s]:
                f0, v, sa = q[3]
                for a in range(0, len(f0) - n + 1, n):
                    keep, c = T.gate_repaired(f0[a:a + n], sa, v[a:a + n])
                    g = c[keep]
                    if len(g) < B.MIN_FRAMES or len(g) / max(int(v[a:a + n].sum()), 1) < B.MIN_GATING:
                        continue
                    o = old_count(g) >= B.MIN_NOTES
                    r = B.recognise_pitch(f0[a:a + n], v[a:a + n], sa, models)
                    w = r["status"] != "couldnt_process"
                    x = B.score(*B.R_features(g), models)
                    equal += (not w) or (x["raga"] == r["raga"] and x["margin"] == r["margin"])
                    k = ("passes" if o else "refused", "passes" if w else "refused")
                    tab.setdefault((s, sec), {}).setdefault(k, []).append("no name" if x["raga"] is None else "right" if x["raga"] == q[0] else "wrong")
    for key, t in tab.items():
        print("%s clips, %d s takes (old check, new check): %s" % (*key, {k: (len(x), {o: x.count(o) for o in sorted(set(x))}) for k, x in sorted(t.items())}))
    print("every take that passes gets the same answer as the scoring alone: %s" % (equal == sum(len(x) for t in tab.values() for x in t.values())))


if __name__ == "__main__":
    {"held": held_notes, "same": same}[sys.argv[1]]()
