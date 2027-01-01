"""
Do the added recordings help v1.5.0 scoring?  Rules: docs/research/TONIC/DATASET_V160_DRAFT.md section 2.  In memory; one folder under "Tonic results/".
"""
import json
import os
import time
from math import comb

import numpy as np

import sandbox_tonic_common as T
import v150_models as V
from build_dataset_v160 import clips
from sandbox_saraga_av_test import REPEATED, TABLE
from build_dataset_v140 import rows_of
from sandbox_tonic_test import _git_commit, _versions, stop
from sandbox_v150_robustness import GROUPS, answer, score

OLD_SONG = {"Nannu Brova": "nannu_brova_neeku", "Vanajaksha Ninne": "vanajakshi", "Sarasuda": "sarasuda_ninne_kori",
            "Koluvamaragada": "koluvamaregada", "Pullum Silambine": "pullum_silambena_kan"}


def main():
    from sandbox_external_common import entries, gated, our_mbids
    C = clips()
    raga, is_new = np.array([r["raga_label"] for r, _ in C]), np.array([r["source_group"] == "saraga_av" for r, _ in C])
    names, n = sorted(set(raga)), len(C)
    F = [np.array(v) for v in zip(*(V.features(c) for _, c in C))]
    title = {r["clip"]: r["title"] for r in rows_of(TABLE)}
    group = {r["clip"]: r["song_group"] for r in rows_of(GROUPS)}
    song = [OLD_SONG[title[r["clip"]]] if (r["raga_label"], title.get(r["clip"])) in REPEATED else title[r["clip"]] if new
            else group[r["clip"]] for (r, _), new in zip(C, is_new)]
    if set(OLD_SONG.values()) - set(group.values()):
        stop("a repeated song has no group among the 69")

    def run(i, use, labels=names):
        keep = use.copy()
        keep[i] = False
        M = [np.array([f[keep & (raga == g)].mean(0) for g in labels]) for f in F]
        return answer(score([f[i] for f in F], M), labels, raga[i])

    def tally(a, truth):
        return [sum(x[0] == k for x in a) for k in ("correct", "wrong", "unknown")] + [sum(x[1] == g for x, g in zip(a, truth))]

    def without_song(i):
        s = song[i]
        return np.array([not (is_new[j] and s != "?" and song[j] == s) for j in range(n)])

    old = np.flatnonzero(~is_new)
    a = [run(i, ~is_new) for i in old]
    if tally(a, raga[old]) != [33, 4, 32, 48]:
        stop("control failed: %s" % tally(a, raga[old]))
    b = [run(i, without_song(i)) for i in old]
    gain = [C[i][0]["clip"] for i, x, y in zip(old, a, b) if x[1] != raga[i] == y[1]]
    lost = [C[i][0]["clip"] for i, x, y in zip(old, a, b) if x[1] == raga[i] != y[1]]
    m, k = len(gain) + len(lost), min(len(gain), len(lost))
    p = min(1, 2 * sum(comb(m, j) for j in range(k + 1)) / 2 ** m)
    res = {"69, models from the 69": tally(a, raga[old]), "69, models with the new ones": tally(b, raga[old]), "gained first": gain, "lost first": lost, "sign test p": p}
    res["69 per raga, first before/after/n"] = {g: [sum(x[1] == g for x, i in zip(s, old) if raga[i] == g) for s in (a, b)] + [int((raga[old] == g).sum())] for g in names}
    every = np.ones(n, bool)
    full = [run(i, every) for i in range(n)]
    res["leave-one-out on all %d" % n] = tally(full, raga)
    res["of which the new ones"] = tally([x for x, w in zip(full, is_new) if w], raga[is_new])
    for what, idx, use in (("69 alone", old, ~is_new), ("69, with new in the models", old, every)):
        res["own raga removed, named of 69: " + what] = sum(run(i, use, [g for g in names if g != raga[i]])[0] != "unknown" for i in idx)
    mine = our_mbids()
    E = [e for e in entries() if e["mbid"] not in mine]
    X = [V.features(gated(e)["cents"]) for e in E]
    for what, use in (("models from the 69", ~is_new), ("with the new ones", every)):
        M = [np.array([f[use & (raga == g)].mean(0) for g in names]) for f in F]
        res["62 external (seen before), " + what] = tally([answer(score(x, M), names, e["raga"]) for x, e in zip(X, E)], [e["raga"] for e in E])
    print("correct / wrong / UNKNOWN / right raga first")
    for k_, v in res.items():
        print("  %-52s %s" % (k_, v))
    d = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_v160_growth"))
    os.makedirs(d)
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(result=res, commit=_git_commit(), versions=_versions()), fh, indent=1, default=str)
    print("artifacts:", d)


if __name__ == "__main__":
    main()
