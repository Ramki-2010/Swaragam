"""
Do two or more held-Sa recordings of one singer agree?  Preparation for the home pilot: docs/research/TONIC/HOME_PILOT.md section 4.
It reports the distance in cents, octave ignored, and sets no pass mark: that is the researcher's to decide after the pilot.

    python scripts/sandbox_sa_twice.py sa1.m4a sa2.m4a [sa3.m4a ...] [--pa pa.m4a]
    python scripts/sandbox_sa_twice.py --check        synthetic tones a known distance apart

--pa: one held Pa of the same sitting.  Two agreeing notes can both be Pa instead of Sa; a Pa should lie near 702 cents above the real Sa.
"""
import argparse
import itertools
import json
import os
import tempfile

import numpy as np

import beta_recognize as B

PA = 1200 * np.log2(3 / 2)                  # a just fifth


def apart(a, b):
    """Cents from a to b, octave ignored, from -600 to 600."""
    return float((1200 * np.log2(b / a) + 600) % 1200 - 600)


def compare(files, pa=None):
    got = [B.measure_sa(f) for f in files]
    bad = [f for f, m in zip(files, got) if m["status"] != "measured"]
    if bad:
        return dict(status="couldnt_process", sing_again=[os.path.basename(f) for f in bad], measured=got)
    hz = [m["sa_hz"] for m in got]
    out = dict(status="measured", sa_hz=hz, notes=[m["note"] for m in got],
               largest_distance_cents=round(max(abs(apart(a, b)) for a, b in itertools.combinations(hz, 2)), 1))
    if pa:
        m = B.measure_sa(pa)
        out["pa_from_fifth_cents"] = [round(apart(h * 2 ** (PA / 1200), m["sa_hz"]), 1) for h in hz] if m["status"] == "measured" else m["reason"]
    return out


def check():
    import soundfile
    with tempfile.TemporaryDirectory() as d:
        def tone(name, hz):
            t, p = np.arange(4 * 22050) / 22050, os.path.join(d, name)
            soundfile.write(p, sum(a * np.sin(2 * np.pi * k * hz * t) for k, a in ((1, .5), (2, .25), (3, .12))) * .6, 22050)
            return p
        sa = tone("sa.wav", 146.8)
        for cents in (0, 10, 25, 1200, 702):
            r = compare([sa, tone("b.wav", 146.8 * 2 ** (cents / 1200))], tone("pa.wav", 146.8 * 1.5))
            want = abs(apart(1, 2 ** (cents / 1200)))
            ok = abs(r["largest_distance_cents"] - want) < 5 and abs(r["pa_from_fifth_cents"][0]) < 5
            print("%s  second note %4d cents higher: %.1f apart, expected %.1f; Pa off a fifth by %s" % ("ok  " if ok else "FAIL", cents, r["largest_distance_cents"], want, r["pa_from_fifth_cents"]))
            if not ok:
                raise SystemExit(1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sa", nargs="*")
    ap.add_argument("--pa")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.check:
        check()
    elif len(a.sa) < 2:
        ap.error("give at least two recordings of the held Sa")
    else:
        print(json.dumps(compare(a.sa, a.pa), indent=1))
