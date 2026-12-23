"""
Extract features for every clip in a manifest, several files at a time.

Calls the production process_file() unchanged; only the output folder differs.
Never writes into an existing folder, so the frozen caches cannot be touched.

Usage: python scripts/extract_parallel.py --out NEW_FOLDER [--workers 8]
           [--manifest docs/benchmark/manifest_next.csv] [--saraga-zip PATH]
           [--compare pcd_results/features_next]
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")                 # one core per worker, set before numpy loads

import argparse
import concurrent.futures as cf
import contextlib
import csv
import io
import shutil
import tempfile
import time
import zipfile

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = os.path.join(ROOT, "datasets", "seed_carnatic")


def work(job):
    clip, raga, seed, zip_path, entry, out = job
    import extract_pitch_batch_v12 as E
    part = tempfile.mkdtemp(dir=out)               # one folder per job: no name clashes
    try:
        E.FEATURE_DIR = part
        path = os.path.join(SEED, seed) if seed else os.path.join(part, clip + ".mp3")
        if not seed:
            with zipfile.ZipFile(zip_path) as z, z.open(entry) as src, open(path, "wb") as dst:
                shutil.copyfileobj(src, dst)
        with contextlib.redirect_stdout(io.StringIO()):
            E.process_file(path, raga)
        made = [f for f in os.listdir(part) if f.endswith(".npz")]
        if len(made) != 1:
            raise RuntimeError("no feature file produced")
        os.replace(os.path.join(part, made[0]), os.path.join(out, made[0]))
        return clip, made[0], None
    except Exception as exc:
        return clip, None, repr(exc)
    finally:
        shutil.rmtree(part, ignore_errors=True)


def same(a, b):
    with np.load(a, allow_pickle=True) as x, np.load(b, allow_pickle=True) as y:
        if sorted(x.files) != sorted(y.files):
            return ["keys"]
        return [k for k in x.files if x[k].dtype != y[k].dtype or x[k].tobytes() != y[k].tobytes()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--manifest", default=os.path.join(ROOT, "docs", "benchmark", "manifest_next.csv"))
    ap.add_argument("--saraga-zip", default=r"G:\Swaragam\Datasets\Audio\saraga1.5_carnatic.zip")
    ap.add_argument("--compare")
    a = ap.parse_args()
    with open(a.manifest, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        raise SystemExit("STOP: empty manifest")
    os.makedirs(a.out)                             # fails if it exists
    t0, made = time.time(), {}
    jobs = [(r["clip"], r["raga_label"], r["seed_file"], a.saraga_zip, r["source_entry"],
             os.path.abspath(a.out)) for r in rows]
    with cf.ProcessPoolExecutor(a.workers) as ex:
        for i, (clip, name, err) in enumerate(ex.map(work, jobs), 1):
            print("%2d/%d %s %s" % (i, len(jobs), clip, err or "ok"), flush=True)
            if name:
                made[clip] = name
    print("extracted %d of %d in %.0f s with %d workers" % (len(made), len(rows), time.time() - t0, a.workers))
    ok = len(made) == len(rows)
    if a.compare:
        bad = {}
        for r in rows:
            d = same(os.path.join(a.out, made[r["clip"]]), os.path.join(a.compare, r["feature_file"])) \
                if r["clip"] in made else ["missing"]
            if d:
                bad[r["clip"]] = d
        print("byte-identical to %s: %d of %d" % (a.compare, len(rows) - len(bad), len(rows)), bad or "")
        ok = ok and not bad
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
