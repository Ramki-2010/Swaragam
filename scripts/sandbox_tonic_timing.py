"""
Run 2026-12-23 on one clip; usage: python scripts/sandbox_tonic_timing.py AUDIO_FILE

Timing only. One seed clip. Writes nothing."""
import sys, time, os, glob
sys.dont_write_bytecode = True
import numpy as np, librosa
from utils import estimate_tonic
import recognize_raga_v12 as R
from extract_pitch_batch_v12 import apply_pitch_stability_gate
f = sys.argv[1]
t = time.perf_counter(); y, sr = librosa.load(f, sr=22050, duration=360); print("load %.1fs, audio %.0fs, cpus %d" % (time.perf_counter() - t, len(y) / sr, os.cpu_count()))
n = librosa.note_to_hz
librosa.pyin(y[:22050 * 5], fmin=n("C1"), fmax=n("C6"), sr=sr)  # warm-up (numba)
def run(seg, **k):
    t = time.perf_counter(); r = librosa.pyin(seg, sr=sr, **k); return time.perf_counter() - t, r
full, (f0, vf, _) = run(y, fmin=n("C1"), fmax=n("C6")); print("pyin current settings, full clip %.1fs" % full)
v = f0[~np.isnan(f0)]; print("voiced f0 percentiles Hz 0.1/1/50/99/99.9:", np.round(np.percentile(v, [0.1, 1, 50, 99, 99.9]), 1))
t = time.perf_counter(); sa = estimate_tonic(v); a = time.perf_counter() - t
t = time.perf_counter(); apply_pitch_stability_gate(f0, sa, vf); b = time.perf_counter() - t
c = np.mod(1200 * np.log2(v / sa), 1200); t = time.perf_counter(); R.compute_directional_dyads(c); d = time.perf_counter() - t
print("tonic %.3fs gate %.2fs dyads %.2fs" % (a, b, d))
s = y[:22050 * 60]
for name, k in (("current C1-C6", dict(fmin=n("C1"), fmax=n("C6"))), ("70-800 Hz", dict(fmin=70, fmax=800)),
                ("70-800 Hz hop 1024", dict(fmin=70, fmax=800, hop_length=1024))):
    q, _ = run(s, **k); print("  60s segment, %-20s %.1fs" % (name, q))
