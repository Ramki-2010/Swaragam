"""
Is fast_pyin.pyin bit-identical to librosa.pyin?  Writes nothing; exits non-zero on the first difference.

1. Viterbi alone on random and awkward inputs (ties, moves that need the fallback), against librosa's own function.
2. The 68 clips that have a local file from audio, against the stored f0 and voiced_flag, which librosa.pyin made.
"""
import concurrent.futures as cf
import os
import sys
import time

import librosa
import numpy as np

import fast_pyin
import sandbox_tonic_common as T

SEED = os.path.join(T.ROOT, "datasets", "seed_carnatic")


def viterbi_cases():
    rng = np.random.default_rng(0)
    tiny = np.finfo(np.float64).tiny
    fallback = 0
    for case in range(300):
        n, t = int(rng.integers(3, 40)), int(rng.integers(2, 60))
        move = librosa.sequence.transition_local(n, min(n, int(rng.integers(1, 6))), window="ones" if case % 2 else "triangle", wrap=False)
        move = np.kron(librosa.sequence.transition_loop(2, .99), move)
        p = rng.random((t, 2 * n))
        if case % 3 == 0:
            p = np.round(p * 2) / 2                     # many exact ties and zeros
        if case % 5 == 0:
            p = np.zeros_like(p)                        # one certain state per frame, often out of reach
            p[np.arange(t), rng.integers(0, 2 * n, t)] = 1
            fallback += 1
        args = [np.log(x + tiny) for x in (p, move, np.full(2 * n, 1 / (2 * n)))]
        a, b = librosa.sequence._viterbi(*args), fast_pyin.viterbi_core(*args)
        if not (np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1])):
            raise SystemExit("STOP: Viterbi differs on case %d" % case)
    print("passed: Viterbi identical on 300 cases, %d of them made of jumps" % fallback)


def one(job):
    import beta_recognize as B
    name, f0, voiced = job
    y, sr = librosa.load(os.path.join(SEED, name), sr=B.SR, duration=B.MAX_DURATION_SEC)
    t = time.time()
    a, b, _ = fast_pyin.pyin(y, fmin=B.FMIN, fmax=B.FMAX, sr=sr)
    return name, np.array_equal(a, f0, equal_nan=True) and np.array_equal(b, voiced), time.time() - t, len(y) / sr


def main():
    viterbi_cases()
    jobs = [(c["seed_file"], c["f0"], c["voiced"]) for c in T.load_clips() if c["seed_file"]]      # one clip has no seed file
    if len(jobs) != 68:
        sys.exit("STOP: expected 68 clips, have %d" % len(jobs))
    bad, took, audio = [], 0, 0
    with cf.ProcessPoolExecutor(8) as ex:
        for name, same, sec, length in ex.map(one, jobs):
            took, audio = took + sec, audio + length
            if not same:
                bad.append(name)
    print("%d of %d clips identical to the stored pitch; %.0f s of work for %.0f s of audio, 8 at a time" % (
        len(jobs) - len(bad), len(jobs), took, audio))
    if bad:
        print("STOP: different: " + ", ".join(bad))
        sys.exit(1)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
