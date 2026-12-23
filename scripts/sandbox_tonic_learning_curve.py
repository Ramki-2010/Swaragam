"""
CAUTION (2026-12-24): does NOT show that more data helps little. Top-1 is still rising
at the last step, k counts clips and not compositions, every model uses the unchecked Sa
(BUG-020), and the varnam check leaves one Saraga clip of the same Abhogi composition in
training.  Kept as a record of what was run on 2026-12-23.

Exploratory, descriptive only. Canonical scoring unchanged; writes nothing.
1) learning curve: k training clips per raga, all other clips tested
2) varnam check: hold out a varnam AND every other varnam of the same raga
"""
import sys, csv, os
sys.dont_write_bytecode = True
import numpy as np
from collections import defaultdict
from sandbox_q003_phase1d_normalized_dyads import compute_features, decide
from sandbox_loo_v131_canonical import idf_var_weights, EPS
from recognize_raga_v12 import PCD_WEIGHT, DYAD_WEIGHT
from build_dataset_next import OUT_FEAT, OUT_MANIFEST

clips = []
for r in csv.DictReader(open(OUT_MANIFEST, newline="", encoding="utf-8")):
    d = np.load(os.path.join(OUT_FEAT, r["feature_file"]), allow_pickle=True)
    p, u, dn = compute_features(d["cents_gated"])
    clips.append(dict(raga=r["raga_label"], src=r["source_group"], pcd=p, up=u, down=dn))
assert len(clips) == 69
ragas = sorted({c["raga"] for c in clips})
by = {r: [i for i, c in enumerate(clips) if c["raga"] == r] for r in ragas}

def score(held, train):
    m = {r: {k: np.mean([clips[i][k] for i in train[r]], axis=0) for k in ("pcd", "up", "down")}
         for r in ragas}
    w = idf_var_weights(m)
    wn = lambda v: v * w / (np.sum(v * w) + EPS)
    h = clips[held]; hw = wn(h["pcd"])
    s = {r: PCD_WEIGHT * float(hw @ wn(m[r]["pcd"])) + DYAD_WEIGHT * 0.5 *
         float(np.dot(h["up"], m[r]["up"]) + np.dot(h["down"], m[r]["down"])) for r in ragas}
    return max(s, key=s.get), decide(s, h["raga"])[3]

def summarise(res):
    n = len(res); c = sum(o == "correct" for _, _, o in res); w = sum(o == "wrong" for _, _, o in res)
    per = [np.mean([a == t for t, a, _ in res if t == r]) for r in ragas]
    return np.mean([a == t for t, a, _ in res]), np.mean(per), c / n, w / n

full = {}
for i, c in enumerate(clips):
    a, o = score(i, {r: [j for j in by[r] if j != i] for r in ragas})
    full[i] = (c["raga"], a, o)
o = [x[2] for x in full.values()]
print("control LOO", o.count("correct"), o.count("wrong"), o.count("unknown"),
      "top1", sum(a == t for t, a, _ in full.values()))
assert (o.count("correct"), o.count("wrong"), o.count("unknown")) == (25, 12, 32)

rng = np.random.default_rng(0)
print("k  top1(all clips)  top1(mean of ragas)  correct  wrong  (100 random draws, every clip tested)")
for k in (1, 2, 3, 4, 5, 6):
    rs = []
    for _ in range(100):
        res = []
        for i, c in enumerate(clips):
            tr = {r: rng.choice([j for j in by[r] if j != i], k, replace=False) for r in ragas}
            res.append((c["raga"], *score(i, tr)))
        rs.append(summarise(res))
    rs = np.array(rs)
    print(k, "  ".join("%.3f(sd %.3f)" % (m, s) for m, s in zip(rs.mean(0), rs.std(0))))
print("full LOO", "  ".join("%.3f" % x for x in summarise(list(full.values()))))

print("\nVARNAM CHECK")
var = [i for i, c in enumerate(clips) if c["src"] == "varnam"]
for r in sorted({clips[i]["raga"] for i in var}):
    ids = [i for i in var if clips[i]["raga"] == r]
    rest = [j for j in by[r] if j not in ids]
    base = [full[i] for i in ids]; new = []; ctl = []
    for i in ids:
        tr = {q: by[q] for q in ragas}; tr[r] = rest
        new.append((r, *score(i, tr)))
        # size control: same number of training clips, drawn from all others
        others = [j for j in by[r] if j != i]
        for _ in range(50):
            t2 = dict(tr); t2[r] = rng.choice(others, len(rest), replace=False)
            ctl.append(score(i, t2)[0] == r)
    print("%-10s n=%d train left=%d | normal top1 %d correct %d | no sibling varnams top1 %d correct %d | same-size control top1 rate %.2f" % (
        r, len(ids), len(rest), sum(a == t for t, a, _ in base), sum(x[2] == "correct" for x in base),
        sum(a == t for t, a, _ in new), sum(x[2] == "correct" for x in new), np.mean(ctl)))
g = defaultdict(list)
for i, c in enumerate(clips): g[c["src"]].append(full[i])
for s, v in g.items():
    print("source %-14s n=%d correct %d top1 %d" % (s, len(v), sum(x[2] == "correct" for x in v), sum(a == t for t, a, _ in v)))
