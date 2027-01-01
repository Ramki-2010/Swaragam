"""
Checks on the built v1.5.0 models (v150_models.py).  Writes nothing; exits non-zero on the first failure.

Expected figures are those already recorded: 69 clips 33/4/32, first 48 (BINS_TEST.md, MARGIN_RULE.md) and the 62 external
recordings 22/3/37, first 46 (UNSEEN_TEST.md).  Reproducing them shows the saved models are the tested ones; it is not new evidence.
"""
import concurrent.futures as cf

import numpy as np

import recognize_raga_v12 as R
import s72_features as S72
import sandbox_external_common as X
import v150_models as V
from sandbox_tonic_test import feature_fingerprint, stop


def tally(answers, truth):
    """correct, wrong, UNKNOWN, right raga first."""
    top = [a["ranking"][0][0] for a in answers]
    named = [a["tier"] != "UNKNOWN" for a in answers]
    return [sum(n and t == g for n, t, g in zip(named, top, truth)), sum(n and t != g for n, t, g in zip(named, top, truth)),
            named.count(False), sum(t == g for t, g in zip(top, truth))]


def main():
    fp = feature_fingerprint()
    models, data = V.load(), V.clips()
    truth = [r for r, _ in data]
    feats = [S72.features(c) for _, c in data]
    for raga, m in models.items():
        fresh = V.average([f for f, r in zip(feats, truth) if r == raga])
        if any(not np.array_equal(m[k], fresh[k]) for k in V.KEYS):
            stop("saved model differs from a rebuild: " + raga)
    print("passed: saved models equal a rebuild, %d ragas" % len(models))
    if R.load_aggregated_models(V.MODELS):
        stop("the old loader can read the v1.5.0 models")
    print("passed: the old loader cannot read them")

    held = []
    for i, (_, c) in enumerate(data):
        rest = [(r, f) for j, (r, f) in enumerate(zip(truth, feats)) if j != i]
        held.append(V.score(c, {r: V.average([f for q, f in rest if q == r]) for r in models}))
    got = tally(held, truth)
    if got != [33, 4, 32, 48]:
        stop("leave-one-out %s, expected [33, 4, 32, 48]" % got)
    print("passed: leave-one-out correct/wrong/UNKNOWN/first %s of 69" % got)

    skip = set(X.our_mbids())
    E = [e for e in X.entries() if e["mbid"] not in skip]
    with cf.ProcessPoolExecutor(8) as ex:
        G = list(ex.map(X.gated, E))
    got = tally([V.score(g["cents"], models) for g in G], [e["raga"] for e in E])
    if len(E) != 62 or got != [22, 3, 37, 46]:
        stop("external %s of %d, expected [22, 3, 37, 46] of 62" % (got, len(E)))
    print("passed: external recordings correct/wrong/UNKNOWN/first %s of 62 (a reproduction, not a new test)" % got)
    if feature_fingerprint() != fp:
        stop("frozen cache changed")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
