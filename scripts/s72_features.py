"""
The spread histogram (S72): PCD and directional dyads from gated cents.  ADR-023 (v1.5.0).

Each frame is spread over its own 10-cent tracker step across the 72 bins; steady notes for the dyads are runs of equal
tracker steps, spread the same way.  Same arithmetic as arm S72 of sandbox_tonic_bins.py.

The input must be the pitch tracker's 10-cent grid (any offset, since Sa is subtracted).  Interpolated pitch would give almost
no steady notes, so it is refused.  Numpy only; importing this has no side effects.
"""
import numpy as np

N_BINS = 72
STEP = 10.0             # cents; pYIN's default resolution
GRID_TOLERANCE = 1e-9   # cents; allows rounding error only (v1.4.0 files are within 1e-11).  Steady notes need steps equal to
                        # 3 decimals, so even 0.0004 cents of jitter loses some.  Snap other pitch to the grid first.
MIN_RUN = 5             # frames
ALPHA = 0.01
EPS = 1e-8


def check_grid(cents):
    c = np.asarray(cents, dtype=float)
    if c.ndim != 1 or c.size == 0 or not np.all(np.isfinite(c)):
        raise ValueError("S72 needs a non-empty 1-D array of finite cents")
    off = np.mod(c - c[0], STEP)
    worst = float(np.minimum(off, STEP - off).max())
    if worst > GRID_TOLERANCE:
        raise ValueError("S72 needs pitch on a %g-cent grid; a frame is %.3g cents off it" % (STEP, worst))
    return c


def _spread(c):
    """The two bins a step centred on c touches, and the share in the second."""
    w = 1200 / N_BINS
    a = np.mod(c - STEP / 2, 1200)
    b = np.minimum((a // w).astype(int), N_BINS - 1)
    return b, (b + 1) % N_BINS, np.clip(a + STEP - (b + 1) * w, 0, STEP) / STEP


def _steady_notes(c):
    states = np.round(c, 3)
    start = np.concatenate([[0], np.flatnonzero(np.diff(states)) + 1])
    return c[start[np.diff(np.concatenate([start, [len(c)]])) >= MIN_RUN]]


def features(cents):
    """(pcd, up, down), each normalised to sum to about 1."""
    c = check_grid(cents)
    b, b2, o = _spread(c)
    pcd = np.bincount(b, 1 - o, N_BINS) + np.bincount(b2, o, N_BINS)
    up, down = np.zeros((N_BINS, N_BINS)), np.zeros((N_BINS, N_BINS))
    notes = _steady_notes(c)
    f, t = notes[:-1], notes[1:]
    (fb, fb2, fo), (tb, tb2, to) = _spread(f), _spread(t)
    for m, k in ((up, t > f + 1e-3), (down, t < f - 1e-3)):
        for i, wi in ((fb, 1 - fo), (fb2, fo)):
            for j, wj in ((tb, 1 - to), (tb2, to)):
                np.add.at(m, (i[k], j[k]), (wi * wj)[k])
    up, down = up + ALPHA, down + ALPHA
    return pcd / (pcd.sum() + EPS), up / (up.sum() + EPS), down / (down.sum() + EPS)
