"""
librosa.pyin with a faster Viterbi step and the same output, bit for bit.

pYIN allows only small pitch moves between frames; every other move has one floor value (the log of the smallest float).
librosa compares all 1202 x 1202 moves per frame.  Here each frame compares the allowed moves, and falls back to all of them
when the best allowed move does not clearly beat the best value any floor move could give.  So the winner, ties included, is
always librosa's.  Same additions in the same precision, hence identical numbers.

Used by the home beta.  Production extraction is unchanged.  Checked by scripts/sandbox_fast_pyin_checks.py.
"""
import threading

import librosa
import numpy as np
from numba import jit

_lock = threading.Lock()


@jit(nopython=True, cache=True)
def _sparse(log_prob, log_trans, log_p_init, floor, first, source):
    n_steps, n_states = log_prob.shape
    state = np.zeros(n_steps, dtype=np.uint16)
    value = np.zeros((n_steps, n_states), dtype=np.float64)
    ptr = np.zeros((n_steps, n_states), dtype=np.uint16)
    value[0] = log_prob[0] + log_p_init
    for t in range(1, n_steps):
        before = value[t - 1]
        limit = before.max() + floor
        for j in range(n_states):
            best, arg = -np.inf, 0
            for q in range(first[j], first[j + 1]):
                k = source[q]
                v = before[k] + log_trans[k, j]
                if v > best:
                    best, arg = v, k
            if not best > limit:                    # a floor move could win or tie: look at all of them
                best, arg = -np.inf, 0
                for k in range(n_states):
                    v = before[k] + log_trans[k, j]
                    if v > best:
                        best, arg = v, k
            ptr[t, j] = arg
            value[t, j] = log_prob[t, j] + best
    state[-1] = np.argmax(value[-1])
    for t in range(n_steps - 2, -1, -1):
        state[t] = ptr[t + 1, state[t + 1]]
    return state, value[-1:, state[-1]]


def viterbi_core(log_prob, log_trans, log_p_init):
    """Drop-in for librosa.sequence._viterbi."""
    floor = log_trans.min()
    j, k = np.nonzero(log_trans.T > floor)          # sorted by target, then source: the first of equals wins, as in argmax
    first = np.searchsorted(j, np.arange(log_trans.shape[1] + 1))
    return _sparse(log_prob, log_trans, log_p_init, floor, first, k)


def pyin(*args, **kwargs):
    """librosa.pyin, same arguments and same output."""
    with _lock:                                     # librosa's function is swapped for the length of the call
        original = librosa.sequence._viterbi
        librosa.sequence._viterbi = viterbi_core
        try:
            return librosa.pyin(*args, **kwargs)
        finally:
            librosa.sequence._viterbi = original
