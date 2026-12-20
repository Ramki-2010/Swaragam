"""
Q-004 / benchmark.py: does re-extracting features from the seed audio reproduce
the stored feature cache?  (Read-only against the cache.)

Authorised by the researcher in session on 2026-12-20 ("Start with the
extraction-reproducibility test ... run it against a temporary output directory
so it doesn't overwrite the existing feature cache, and check whether any
differences are exact-byte mismatches vs. minor floating-point drift").

Method
  * Clip list and seed files: docs/benchmark/manifest.csv (70 clips).
  * The PRODUCTION extractor is imported unchanged:
    scripts/extract_pitch_batch_v12.py :: process_file.  Only its module-level
    FEATURE_DIR is re-pointed at a fresh directory for this run, so nothing is
    written to pcd_results/features_v12.  Fingerprint of the real cache is taken
    before and after and must be identical.
  * Each clip's re-extracted .npz is compared with its stored .npz (the single
    stored file whose name starts with "<clip>_"), key by key.

Difference classes, per array (checked in this order):
  BYTE_IDENTICAL   same dtype, shape and raw bytes
  VALUE_IDENTICAL  same shape, equal values with NaN==NaN, bytes differ
                   (e.g. NaN payload or dtype); no numeric drift
  FLOAT_DRIFT      same shape, finite values differ; max |diff| reported
  SHAPE_DIFFERS    different length (different frame count: e.g. decoder length)
  MISSING / ERROR  key absent, or the extractor failed on that clip

No tolerance is used to DECLARE a match; drift is only measured and reported.
Downstream effect: the 72-bin PCD (as in the canonical LOO) is recomputed from
both cents_gated arrays and compared exactly and by max |diff|.

Run:
  my_virtual_env_swarag\\Scripts\\python.exe scripts\\sandbox_q004_extraction_reproducibility.py [--workers N]
"""
import os
import re
import io
import sys
import csv
import json
import time
import argparse
import hashlib
import platform
import contextlib
import subprocess
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

BASE = r"D:\Swaragam"
SEED = os.path.join(BASE, "datasets", "seed_carnatic")
FEAT = os.path.join(BASE, "pcd_results", "features_v12")
MANIFEST = os.path.join(BASE, "docs", "benchmark", "manifest.csv")
RESULTS = os.path.join(BASE, "Q003 Bhairavi Diagnosis results")
N_BINS = 72
KEYS = ["f0", "voiced_flag", "cents_gated", "sa_hz", "gating_ratio", "window_size",
        "drift_threshold", "voiced_ratio_threshold", "raga", "feature_version"]


class Stop(SystemExit):
    pass


def stop(msg):
    raise Stop("STOP: " + msg)


def fingerprint(d):
    h, n = hashlib.sha256(), 0
    for f in sorted(os.listdir(d)):
        st = os.stat(os.path.join(d, f))
        h.update(("%s|%d|%d\n" % (f, st.st_size, st.st_mtime_ns)).encode())
        n += 1
    return h.hexdigest(), n


def git_porcelain():
    r = subprocess.run(["git", "-C", BASE, "status", "--porcelain"],
                       capture_output=True, text=True)
    return [l for l in r.stdout.splitlines() if l.strip()]


def git_commit():
    r = subprocess.run(["git", "-C", BASE, "rev-parse", "HEAD"],
                       capture_output=True, text=True)
    return r.stdout.strip()


# ---------------------------------------------------------------- worker ---
def extract_one(args):
    """Runs in a worker process: production process_file, output re-pointed."""
    audio_path, raga, out_dir = args
    try:
        import extract_pitch_batch_v12 as ex     # production module, unchanged
        ex.FEATURE_DIR = out_dir                 # the ONLY thing changed
        assert os.path.normcase(out_dir) != os.path.normcase(FEAT)
        with contextlib.redirect_stdout(io.StringIO()):
            ratio = ex.process_file(audio_path, raga)
        base = os.path.splitext(os.path.basename(audio_path))[0]
        got = [f for f in os.listdir(out_dir)
               if f.startswith(base + "_") and f.endswith(".npz")]
        return dict(audio=audio_path, base=base, ratio=ratio, files=got, error="")
    except BaseException as e:                   # noqa: BLE001 - report, don't hide
        return dict(audio=audio_path, base="", ratio=None, files=[],
                    error="%s: %s" % (type(e).__name__, e))


# ------------------------------------------------------------- comparison ---
def classify(a, b):
    a, b = np.asarray(a), np.asarray(b)
    if a.dtype == b.dtype and a.shape == b.shape and a.tobytes() == b.tobytes():
        return "BYTE_IDENTICAL", 0.0, 0
    if a.shape != b.shape:
        return "SHAPE_DIFFERS", float("nan"), 0
    if a.dtype.kind in "fc" or b.dtype.kind in "fc":
        af, bf = a.astype(float), b.astype(float)
        if np.array_equal(af, bf, equal_nan=True):
            return "VALUE_IDENTICAL", 0.0, 0
        both = np.isfinite(af) & np.isfinite(bf)
        nan_mismatch = int(np.sum(np.isnan(af) != np.isnan(bf)))
        d = np.abs(af[both] - bf[both]) if both.any() else np.array([0.0])
        n_diff = int(np.sum(af[both] != bf[both])) + nan_mismatch
        return "FLOAT_DRIFT", float(d.max()), n_diff
    if np.array_equal(a, b):
        return "VALUE_IDENTICAL", 0.0, 0
    return "FLOAT_DRIFT", float("nan"), int(np.sum(a != b))


def pcd72(cents):
    hist, _ = np.histogram(cents, bins=N_BINS, range=(0, 1200))
    return hist / (np.sum(hist) + 1e-8)


def load_manifest():
    with open(MANIFEST, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if len(rows) != 70:
        stop("L-056: manifest has %d rows, expected 70" % len(rows))
    return rows


def stored_feature(clip):
    hits = [f for f in os.listdir(FEAT)
            if f.startswith(clip + "_") and f.endswith(".npz")
            and re.fullmatch(r"\d{8}_\d{6}\.npz", f[len(clip) + 1:])]
    if len(hits) != 1:
        stop("expected exactly one stored feature file for %r, found %d" %
             (clip, len(hits)))
    return os.path.join(FEAT, hits[0])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    t0 = time.time()
    ts = time.strftime("%Y%m%d_%H%M%S")
    run_dir = os.path.join(RESULTS, "run_%s_q004_extraction_repro" % ts)
    out_dir = os.path.join(run_dir, "features_reextracted")
    os.makedirs(out_dir)

    print("=" * 74)
    print("Q-004  EXTRACTION REPRODUCIBILITY (re-extract into a NEW directory)")
    print("=" * 74)
    dirty = git_porcelain()
    if dirty:
        stop("working tree not clean: %s" % dirty[:5])
    fp0, n0 = fingerprint(FEAT)
    print("commit: %s  clean tree: yes" % git_commit())
    print("python %s | numpy %s | platform %s" %
          (platform.python_version(), np.__version__, platform.platform()))
    import librosa
    print("librosa %s | feature cache %d files, fingerprint %s" %
          (librosa.__version__, n0, fp0[:16]))
    print("output dir (NOT the cache): %s" % out_dir)

    rows = load_manifest()
    jobs = []
    for r in rows:
        ap_ = os.path.join(SEED, *r["seed_file"].split("/"))
        if not os.path.isfile(ap_):
            stop("seed file missing: %s" % ap_)
        jobs.append((ap_, r["raga_label"], out_dir))

    results = {}
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futs = {pool.submit(extract_one, j): j for j in jobs}
        for k, fu in enumerate(as_completed(futs), 1):
            res = fu.result()
            results[res["audio"]] = res
            print("  [%2d/70] %s %s" % (k, "ok " if not res["error"] else "ERR",
                                       os.path.basename(res["audio"])[:60]
                                       + (("  " + res["error"][:80]) if res["error"] else "")),
                  flush=True)

    # ---- compare --------------------------------------------------------
    out_rows, summary = [], {}
    for r in rows:
        clip = r["clip"]
        ap_ = os.path.join(SEED, *r["seed_file"].split("/"))
        res = results[ap_]
        rec = dict(clip=clip, raga=r["raga_label"], seed_file=r["seed_file"],
                   error=res["error"])
        if res["error"] or len(res["files"]) != 1:
            rec["overall"] = "ERROR"
            rec["error"] = rec["error"] or ("%d re-extracted files" % len(res["files"]))
            out_rows.append(rec)
            continue
        old = np.load(stored_feature(clip), allow_pickle=True)
        new = np.load(os.path.join(out_dir, res["files"][0]), allow_pickle=True)
        worst = "BYTE_IDENTICAL"
        order = ["BYTE_IDENTICAL", "VALUE_IDENTICAL", "FLOAT_DRIFT", "SHAPE_DIFFERS",
                 "MISSING"]
        for k in KEYS:
            if k not in old.files or k not in new.files:
                cl, mx, nd = "MISSING", float("nan"), 0
            else:
                cl, mx, nd = classify(old[k], new[k])
            rec[k] = cl
            rec[k + "_maxabs"] = mx
            rec[k + "_ndiff"] = nd
            if order.index(cl) > order.index(worst):
                worst = cl
        rec["overall"] = worst
        # downstream: the 72-bin PCD used by the canonical LOO
        try:
            p_old, p_new = pcd72(old["cents_gated"]), pcd72(new["cents_gated"])
            rec["pcd72_identical"] = bool(np.array_equal(p_old, p_new))
            rec["pcd72_maxabs"] = float(np.max(np.abs(p_old - p_new)))
        except Exception as e:                          # noqa: BLE001
            rec["pcd72_identical"], rec["pcd72_maxabs"] = False, float("nan")
        rec["gated_len_old"] = int(len(old["cents_gated"]))
        rec["gated_len_new"] = int(len(new["cents_gated"]))
        out_rows.append(rec)

    # ---- guard: real cache untouched -----------------------------------
    fp1, n1 = fingerprint(FEAT)
    print("\nfeature cache unchanged: %s (%d files)" % (fp1 == fp0, n1))
    if fp1 != fp0:
        stop("the real feature cache changed during the run")

    # ---- report ---------------------------------------------------------
    from collections import Counter
    print("\n" + "=" * 74)
    print("RESULT (worst class across all keys, per clip)")
    print("=" * 74)
    cnt = Counter(r["overall"] for r in out_rows)
    for k in ["BYTE_IDENTICAL", "VALUE_IDENTICAL", "FLOAT_DRIFT", "SHAPE_DIFFERS",
              "MISSING", "ERROR"]:
        if cnt.get(k):
            print("  %-16s %d" % (k, cnt[k]))
    pc = [r for r in out_rows if "pcd72_identical" in r]
    print("  72-bin PCD exactly identical: %d of %d" %
          (sum(r["pcd72_identical"] for r in pc), len(pc)))
    print("\nper source group (manifest):")
    grp = {r["clip"]: r for r in rows}
    byg = {}
    for r in out_rows:
        byg.setdefault(grp[r["clip"]]["source_group"], Counter())[r["overall"]] += 1
    for g, c in sorted(byg.items()):
        print("  %-14s %s" % (g, dict(c)))
    bad = [r for r in out_rows if r["overall"] != "BYTE_IDENTICAL"]
    print("\nnon-byte-identical clips (%d):" % len(bad))
    for r in bad:
        keys = [k for k in KEYS if r.get(k) not in (None, "BYTE_IDENTICAL")]
        print("  %-14s %-52s %s" % (r["overall"], r["clip"][:52],
              "; ".join("%s=%s(max %.3g, n=%s)" % (k, r[k], r[k + "_maxabs"], r[k + "_ndiff"])
                        for k in keys if k in r)[:200]
              if r["overall"] != "ERROR" else r["error"][:160]))

    # ---- artifacts ------------------------------------------------------
    with open(os.path.join(run_dir, "extraction_reproducibility.csv"), "w",
              newline="", encoding="utf-8") as fh:
        cols = sorted({k for r in out_rows for k in r})
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(out_rows)
    with open(os.path.join(run_dir, "run_metadata.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(commit=git_commit(), python=platform.python_version(),
                       numpy=np.__version__, librosa=librosa.__version__,
                       platform=platform.platform(), cache_files=n0,
                       cache_fingerprint=fp0, counts=dict(cnt),
                       elapsed_s=time.time() - t0), fh, indent=2, sort_keys=True)
    print("\nartifacts: %s" % run_dir)
    print("elapsed: %.1fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
