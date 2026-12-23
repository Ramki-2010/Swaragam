"""
Measure Sa from the drone in full recordings (docs/research/TONIC/DRONE_METHOD.md).

Steps, run in this order and never the other way round:
  features --set dev|known    spectral-peak occupancy profile per recording (cached)
  develop                     choose settings and the "settled" margin on DEV only
  validate                    apply the frozen settings once to the 44 known clips
  apply                       apply them to the 25 clips with no outside Sa

DEV   = Saraga recordings with an outside Sa that are NOT among our 69 clips.
KNOWN = our 44 clips with an outside Sa (26 Saraga mixes, 18 varnams).
The method never sees a raga label.  Output: "Tonic results/drone/" (gitignored).
"""
import argparse
import concurrent.futures as cf
import csv
import json
import os
import subprocess
import zipfile

import numpy as np

import sandbox_tonic_common as T

OUT = os.path.join(T.RESULTS, "drone")
SR, NFFT, HOP, SECONDS = 11025, 8192, 4096, 360
F_LO, BIN, NB = 80.0, 10, 520                     # 10-cent bins from 80 Hz to about 1600 Hz
SEED = os.path.join(T.ROOT, "datasets", "seed_carnatic")


def decode(src):
    """First SECONDS of audio, mono.  src = path, or (zip, entry)."""
    data, inp = None, src
    if isinstance(src, tuple):
        with zipfile.ZipFile(src[0]) as z, z.open(src[1]) as fh:
            data = fh.read(int(SECONDS * 320000 / 8 * 1.1) + 2_000_000)   # enough at 320 kbit/s
        inp = "pipe:0"
    p = subprocess.run(["ffmpeg", "-v", "error", "-t", str(SECONDS), "-i", inp, "-ac", "1",
                        "-ar", str(SR), "-f", "f32le", "pipe:1"], input=data, capture_output=True)
    y = np.frombuffer(p.stdout, np.float32)
    if len(y) < 20 * SR:
        raise RuntimeError("decoded only %.1f s: %s" % (len(y) / SR, p.stderr[-200:]))
    return y


def profile(job):
    """Share of frames that have a clear spectral peak in each 10-cent bin."""
    name, src = job
    y = decode(src)
    n = 1 + (len(y) - NFFT) // HOP
    win, occ, used = np.hanning(NFFT), np.zeros(NB), 0
    lo, hi = int(F_LO * NFFT / SR), int(1600 * NFFT / SR)
    for i in range(n):
        s = np.abs(np.fft.rfft(y[i * HOP:i * HOP + NFFT] * win))[: hi + 2]
        if s.max() < 1e-4:
            continue
        used += 1
        db = 20 * np.log10(s + 1e-9)
        k = np.arange(lo, hi)
        pk = k[(db[k] > db[k - 1]) & (db[k] >= db[k + 1]) & (db[k] > db.max() - 60)]
        floor = np.array([np.median(db[max(0, q - 12):q + 13]) for q in pk])
        pk = pk[db[pk] - floor > 9]
        d = 0.5 * (db[pk - 1] - db[pk + 1]) / (db[pk - 1] - 2 * db[pk] + db[pk + 1])
        b = np.round(1200 * np.log2((pk + d) * SR / NFFT / F_LO) / BIN).astype(int)
        occ[np.unique(b[(b >= 0) & (b < NB)])] += 1
    return name, (occ / max(used, 1)).astype(np.float32)


def jobs_for(which):
    clips = T.add_outside_sa(T.load_clips())
    with zipfile.ZipFile(T.DEFAULT_ZIP) as z:
        names = set(z.namelist())
        ton = {n: float(z.read(n).decode().split()[0]) for n in names
               if n.endswith(".ctonic.txt") and "__MACOSX" not in n}

    def mix(entry):
        m = [entry[:-11] + e for e in (".mp3.mp3", ".mp3") if entry[:-11] + e in names]
        if len(m) != 1:
            raise SystemExit("STOP: no unique mix for %s" % entry)
        return (T.DEFAULT_ZIP, m[0])

    if which == "dev":
        ours = {c["ref_entry"] for c in clips if c["ref_entry"]}
        return {n: (mix(n), ton[n]) for n in sorted(ton) if n not in ours}
    if which == "known":
        return {c["clip"]: (mix(c["ref_entry"]) if c["ref_entry"] else
                            os.path.join(SEED, c["seed_file"]), c["ref"])
                for c in clips if c["ref"]}
    out = {}
    for c in clips:
        if c["ref"] is None:
            f = c["seed_file"]
            if f.startswith("Thodi/") and f.endswith(".vocal.wav"):        # original, not the stem
                f = "Thodi/excluded/" + f[6:].replace(".vocal.wav", ".mp3")
            out[c["clip"]] = (os.path.join(SEED, f), None)
    return out


def features(which, workers=8):
    jobs = jobs_for(which)
    if len(jobs) != dict(dev=171, known=44, unknown=25)[which]:                    # L-056
        raise SystemExit("STOP: %d recordings in %s" % (len(jobs), which))
    got = {}
    with cf.ProcessPoolExecutor(workers) as ex:
        for name, p in ex.map(profile, [(n, j[0]) for n, j in jobs.items()]):
            got[name] = p
    os.makedirs(OUT, exist_ok=True)
    np.savez(os.path.join(OUT, "profiles_%s.npz" % which), names=np.array(list(jobs)),
             P=np.array([got[n] for n in jobs]),
             ref=np.array([j[1] or np.nan for j in jobs.values()]))
    print(which, "profiles:", len(jobs))


# ---- frozen settings (DRONE_METHOD.md section 1) -------------------------------------
BANDS, RIDGE, TARGET, SETTLED = [(80, 200), (200, 450), (450, 1600)], 0.1, 2.0, 0.20
N = 120                                                           # positions per octave


def wrap(x):
    return (np.asarray(x) + N // 2) % N - N // 2


def load(which):
    z = np.load(os.path.join(OUT, "profiles_%s.npz" % which))
    P = z["P"].astype(float)
    hz = F_LO * 2 ** (np.arange(NB) / N)
    k = np.exp(-0.5 * np.minimum(np.arange(N), N - np.arange(N)) ** 2)
    X = []
    for lo, hi in BANDS:
        c = np.zeros((len(P), N))
        for b in np.where((hz >= lo) & (hz < hi))[0]:
            c[:, b % N] += P[:, b]
        c = np.real(np.fft.ifft(np.fft.fft(c, axis=1) * np.fft.fft(k / k.sum()), axis=1))
        c -= c.mean(1, keepdims=True)
        X.append(c / (c.std(1, keepdims=True) + 1e-9))
    X = np.stack(X, 1)
    R = np.stack([np.roll(X, -q, axis=2) for q in range(N)], 1).reshape(len(P), N, -1)
    return [str(n) for n in z["names"]], R, z["ref"]


def position(hz):
    return (1200 * np.log2(np.asarray(hz) / F_LO) / BIN) % N


def fit(R, r0, use):
    Y = np.exp(-0.5 * (wrap(np.arange(N)[None] - r0[:, None]) / TARGET) ** 2)
    A = R[use].reshape(-1, R.shape[2])
    return np.linalg.solve(A.T @ A + RIDGE * len(A) * np.eye(A.shape[1]),
                           A.T @ (Y[use].ravel() - Y.mean()))


def measure(R, w):
    """Sa as Hz in 100-200 Hz (pitch class only) and the margin, per recording."""
    S = R @ w
    b = S.argmax(1)
    far = np.abs(wrap(np.arange(N)[None] - b[:, None])) > 5
    margin = S.max(1) - np.where(far, S, -np.inf).max(1)
    hz = F_LO * 2 ** (b / N)
    return np.where(hz < 100, hz * 2, hz), margin, b


def dev_model():
    names, R, ref = load("dev")
    conc, r0 = np.array([n.split("/")[1] for n in names]), position(ref)
    clean = np.zeros(len(names), bool)
    for c in set(conc):
        i = np.where(conc == c)[0]
        near = np.abs(wrap(r0[i][:, None] - r0[i][None])) <= 5
        clean[i] = near[int(near.sum(1).argmax())]
    clean &= np.array(["Sundar" not in c for c in conc])
    return conc, R, r0, clean


def develop():
    conc, R, r0, clean = dev_model()
    right = 0
    for c in sorted(set(conc)):
        te = conc == c
        _, m, b = measure(R[te], fit(R, r0, clean & ~te))
        ok = np.abs(wrap(b - r0[te])) <= 5
        right += int((ok & clean[te]).sum())
        for x in np.where(clean[te] & ~ok)[0]:
            print("miss in %s, margin %.3f" % (c, m[x]))
    print("concert-held-out, consistent references: %d of %d right" % (right, clean.sum()))


def report(which):
    conc, R, r0, clean = dev_model()
    names, Rk, ref = load(which)
    clips = {c["clip"]: c for c in T.add_outside_sa(T.load_clips())}
    full, rows = fit(R, r0, clean), []
    cache = {}
    for i, n in enumerate(names):
        e, w = clips[n]["ref_entry"], full
        if e:
            c = e.split("/")[1]
            if c not in cache:
                cache[c] = fit(R, r0, clean & (conc != c))
            w = cache[c]
        hz, m, _ = measure(Rk[i:i + 1], w)
        ours = clips[n]["sa"]
        rows.append(dict(clip=n, raga=clips[n]["raga"], source=clips[n]["src"], drone_sa=round(float(hz[0]), 2),
                         margin=round(float(m[0]), 3), settled=bool(m[0] >= SETTLED),
                         outside=ref[i], drone_minus_outside=float(T.fold(1200 * np.log2(hz[0] / ref[i]))),
                         doubtful="Sundar" in (e or ""),
                         ours_minus_drone=float(T.fold(1200 * np.log2(ours / hz[0])))))
    with open(os.path.join(OUT, "result_%s.csv" % which), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print("%-46s %-17s drone %6.1f margin %.3f %-11s vs outside %+6.0f  ours vs drone %+6.0f%s" % (
            r["clip"][:46], r["raga"], r["drone_sa"], r["margin"], "settled" if r["settled"] else "NOT SETTLED",
            r["drone_minus_outside"], r["ours_minus_drone"], "  (doubtful reference)" if r["doubtful"] else ""))
    if which == "known":
        for g in ("saraga", "varnam"):
            s = [r for r in rows if r["source"] == g and r["settled"] and not r["doubtful"]]
            print("%s: settled %d of %d, within 50 cents %d" % (
                g, len(s), sum(r["source"] == g and not r["doubtful"] for r in rows),
                sum(abs(r["drone_minus_outside"]) <= 50 for r in s)))
        s = [r for r in rows if r["settled"] and not r["doubtful"]]
        k = sum(abs(r["drone_minus_outside"]) <= 50 for r in s)
        go = k / len(s) >= 0.95
        print("GO/NO-GO: %d of %d = %.1f%% -> %s" % (k, len(s), 100 * k / len(s), "GO" if go else "NO-GO"))
        with open(os.path.join(OUT, "go.json"), "w") as fh:
            json.dump(dict(go=go, right=k, settled=len(s)), fh)
    else:
        print("settled %d of %d" % (sum(r["settled"] for r in rows), len(rows)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["features", "develop", "validate", "apply"])
    ap.add_argument("--set", dest="which", choices=["dev", "known", "unknown"])
    a = ap.parse_args()
    if a.step == "features":
        features(a.which)
    elif a.step == "develop":
        develop()
    elif a.step == "validate":
        report("known")
    else:
        with open(os.path.join(OUT, "go.json")) as fh:
            if not json.load(fh)["go"]:
                raise SystemExit("STOP: validation was NO-GO; all 25 go to the listening page")
        report("unknown")
