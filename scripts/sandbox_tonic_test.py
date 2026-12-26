"""
TONIC test: correct Sa and repaired gate, leave-one-out, in memory.

Design and rules: docs/research/TONIC/PRE_REGISTRATION.md.  No pass mark, no retuning.
Writes one timestamped folder under "Tonic results/" (gitignored).
Usage: python scripts/sandbox_tonic_test.py
       python scripts/sandbox_tonic_test.py --ear RUN     section 8: adds set C (69 clips, with the clip
       whose Sa was sung); stops unless sets A and B reproduce RUN/result.json exactly.  Outside values
       come from the drone run's result_known.csv, so the Saraga zip is not needed.
"""
import argparse
import concurrent.futures as cf
import contextlib
import csv
import io
import json
import os
import time
from collections import Counter, defaultdict

import numpy as np

import sandbox_tonic_common as T

with contextlib.redirect_stdout(io.StringIO()):
    from recognize_raga_v12 import DYAD_WEIGHT, PCD_WEIGHT
    from sandbox_bug019_ungated_thodi import score_arm, sha256
    from sandbox_q003_bhairavi_pcd_diagnostic import _git_commit, _versions
    from sandbox_q003_phase1d_normalized_dyads import (
        compute_features, decide, feature_fingerprint, git_porcelain, tally)
    from sandbox_q003_phase1f_scalefree_pcd import fold_pass
    from sandbox_loo_v131_canonical import EPS, idf_var_weights

SHAMS, WORKERS = 100, 8
ARMS = ("T0", "T1", "T2", "T3", "T4")
SONGS = {"Evvari Bodhana": "Abhogi varnam", "Vanajakshi": "Kalyani varnam",
         "Sarasuda Ninne Kori": "Saveri varnam", "Eranapai": "Eranapai"}


def stop(msg):
    raise SystemExit("STOP: " + msg)


def feats(f0, voiced, sa, gate):
    if gate == "none":
        v = ~np.isnan(f0)
        cents = np.mod(1200 * np.log2(f0[v] / sa), 1200)
    else:
        m, c = (T.gate_current if gate == "current" else T.gate_repaired)(f0, sa, voiced)
        cents = c[m]
    if len(cents) < 200:
        raise RuntimeError("fewer than 200 frames")
    return dict(zip(("pcd", "up", "down"), compute_features(cents)))


def one_clip(job):
    """Arm features plus the sham features for every other clip's error."""
    f0, voiced, sa, ok, errors = job
    arms = dict(T0=feats(f0, voiced, sa, "current"), T1=feats(f0, voiced, ok, "current"),
                T2=feats(f0, voiced, sa, "repaired"), T3=feats(f0, voiced, ok, "repaired"),
                T4=feats(f0, voiced, ok, "none"))
    return arms, [feats(f0, voiced, ok * 2 ** (e / 1200), "current") for e in errors]


def song(c):
    if c["src"] == "varnam":
        return c["raga"] + " varnam"
    return next((g for k, g in SONGS.items() if k in c["clip"]), c["clip"])


def loo(clips, fs):
    return score_arm(fold_pass([dict(fname=c["clip"], raga=c["raga"], **f)
                                for c, f in zip(clips, fs)])[0])


def loo_songs(clips, fs):
    """Same score, with every clip of the held-out clip's song left out of training."""
    rows = []
    for i, h in enumerate(clips):
        g = defaultdict(list)
        for j, c in enumerate(clips):
            if j != i and song(c) != song(h):
                g[c["raga"]].append(fs[j])
        m = {r: {k: np.mean([x[k] for x in v], axis=0) for k in ("pcd", "up", "down")} for r, v in g.items()}
        w = idf_var_weights(m)

        def wn(v):
            return v * w / (np.sum(v * w) + EPS)
        x = wn(fs[i]["pcd"])
        s = {r: PCD_WEIGHT * float(x @ wn(m[r]["pcd"])) + DYAD_WEIGHT * 0.5 * float(
            fs[i]["up"] @ m[r]["up"] + fs[i]["down"] @ m[r]["down"]) for r in m}
        margin, tier, pred, outcome = decide(s, h["raga"])
        rows.append(dict(fname=h["clip"], true=h["raga"], margin=margin, tier=tier, pred=pred,
                         outcome=outcome, argmax=max(s, key=s.get)))
    return rows


def line(rows):
    st, t = tally(rows)
    if sum(x["t"] for x in st.values()) != len(rows) or t["c"] + t["w"] + t["u"] != len(rows):
        stop("row sums do not match the total")
    return dict(first=sum(r["argmax"] == r["true"] for r in rows), cwu=(t["c"], t["w"], t["u"]),
                per={r: dict(n=st[r]["t"], first=sum(x["argmax"] == r for x in rows if x["true"] == r),
                             cwu=(st[r]["c"], st[r]["w"], st[r]["u"])) for r in sorted(st)})


def saved_outside(clips):
    """Outside Sa as stored by the drone run (44 clips)."""
    with open(os.path.join(T.RESULTS, "drone", "result_known.csv"), encoding="utf-8") as fh:
        ref = {r["clip"]: float(r["outside"]) for r in csv.DictReader(fh)}
    for c in clips:
        c["ref"] = ref.get(c["clip"])
    if sum(c["ref"] is not None for c in clips) != 44:
        stop("expected 44 stored outside values")
    return clips


def ear_value():
    """Midpoint (in cents) of the sung takes of the one unsettled clip; all must be confident and
    within 50 cents of each other and of the drone value (DRONE_METHOD.md rule 5)."""
    from sandbox_tonic_listen import ANSWERS, items
    with open(ANSWERS, encoding="utf-8") as fh:
        got = json.load(fh)
    with open(os.path.join(T.RESULTS, "drone", "result_unknown.csv"), encoding="utf-8") as fh:
        todo = {r["clip"]: float(r["drone_sa"]) for r in csv.DictReader(fh) if r["settled"] != "True"}
    (clip, drone), = todo.items()
    a = [got[str(i["n"])] for i in items() if i["clip"] == clip]
    c = [float(T.fold(1200 * np.log2(x["hz"] / drone))) for x in a]
    if len(c) != 2 or any(x["confidence"] != "confident" for x in a) or max(map(abs, c)) > 50 or abs(c[0] - c[1]) > 50:
        stop("the sung takes do not meet the rules: %s" % c)
    return {clip: drone * 2 ** (sum(c) / 2400)}


def main(ear_run=None):
    t0 = time.time()
    if git_porcelain():
        stop("working tree not clean")
    fp = feature_fingerprint()
    clips = saved_outside(T.load_clips()) if ear_run else T.add_outside_sa(T.load_clips())
    stored = [dict(zip(("pcd", "up", "down"), compute_features(c["cents_gated"]))) for c in clips]
    if line(loo(clips, stored))["cwu"] != (25, 12, 32):
        stop("69-clip control is not 25/12/32")
    for c in clips:
        m, x = T.gate_current(c["f0"], c["sa"], c["voiced"])
        if not np.array_equal(x[m], c["cents_gated"]):
            stop("T0 gate differs from the stored array: " + c["clip"])

    with open(os.path.join(T.RESULTS, "drone", "result_unknown.csv"), encoding="utf-8") as fh:
        drone = {r["clip"]: float(r["drone_sa"]) for r in csv.DictReader(fh) if r["settled"] == "True"}
    for c in clips:
        c["ok"] = c["ref"] or drone.get(c["clip"])
    sets = {"A": [c for c in clips if c["ref"] and c["raga"] != "Shankarabharanam"],
            "B": [c for c in clips if c["ok"]]}
    if [len(sets[k]) for k in "AB"] != [41, 68] or len({c["raga"] for c in sets["B"]}) != 7 \
            or min(Counter(c["raga"] for c in sets["A"]).values()) < 5:
        stop("population differs from the pre-registration")
    if ear_run:
        ear = ear_value()
        print("sung Sa:", {k: round(v, 2) for k, v in ear.items()})
        for c in clips:
            c["ok"] = c["ok"] or ear.get(c["clip"])
        sets["C"] = [c for c in clips if c["ok"]]
        if len(sets["C"]) != 69:
            stop("set C is not 69 clips")

    print("controls passed: 25/12/32, 69 gate replicas exact")
    result, table = {}, []
    with cf.ProcessPoolExecutor(WORKERS) as ex:
        for name, cs in sets.items():
            err = [float(T.fold(1200 * np.log2(c["sa"] / c["ok"]))) for c in cs]
            got = list(ex.map(one_clip, [(c["f0"], c["voiced"], c["sa"], c["ok"], err) for c in cs]))
            res = {}
            for a in ARMS:
                fs = [g[0][a] for g in got]
                rows, held = loo(cs, fs), loo_songs(cs, fs)
                res[a] = dict(loo=line(rows), songs=line(held))
                if a == "T0":
                    base = {r["fname"]: r for r in rows}
                won = [r["fname"] for r in rows if r["argmax"] == r["true"] != base[r["fname"]]["argmax"]]
                lost = [r["fname"] for r in rows if r["argmax"] != r["true"] == base[r["fname"]]["argmax"]]
                res[a].update(gained=won, lost=lost)
                for r, h in zip(rows, held):
                    table.append(dict(set=name, arm=a, clip=r["fname"], raga=r["true"], first=r["argmax"],
                                      outcome=r["outcome"], margin=r["margin"], first_song_out=h["argmax"],
                                      outcome_song_out=h["outcome"]))
            rng, sham = np.random.default_rng(0), []
            for _ in range(SHAMS):
                p = rng.permutation(len(cs))
                x = line(loo(cs, [got[i][1][p[i]] for i in range(len(cs))]))
                sham.append((x["first"], *x["cwu"]))
            sham = np.array(sham)
            res["Sham"] = dict(mean=sham.mean(0).tolist(), low=sham.min(0).tolist(), high=sham.max(0).tolist())
            result[name] = res

            print("\nSET %s, n=%d   right raga first | correct/wrong/UNKNOWN | song held out: first, c/w/u" % (name, len(cs)))
            for a in ARMS:
                x, y = res[a]["loo"], res[a]["songs"]
                print("  %s  %2d | %d/%d/%d | %2d, %d/%d/%d | gained %d lost %d" % (
                    a, x["first"], *x["cwu"], y["first"], *y["cwu"], len(res[a]["gained"]), len(res[a]["lost"])))
            print("  Sham first mean %.1f (range %d-%d), c/w/u mean %.1f/%.1f/%.1f" % (
                sham[:, 0].mean(), sham[:, 0].min(), sham[:, 0].max(), *sham[:, 1:].mean(0)))
            for r in res["T0"]["loo"]["per"]:
                print("  %-17s n=%2d  first: %s   c/w/u: %s" % (
                    r, res["T0"]["loo"]["per"][r]["n"],
                    " ".join("%s=%d" % (a, res[a]["loo"]["per"][r]["first"]) for a in ARMS),
                    " ".join("%d/%d/%d" % res[a]["loo"]["per"][r]["cwu"] for a in ARMS)))

    if ear_run:
        with open(os.path.join(ear_run, "result.json"), encoding="utf-8") as fh:
            old = json.load(fh)["result"]
        if json.loads(json.dumps({k: result[k] for k in "AB"}, default=str)) != old:
            stop("sets A and B do not reproduce " + ear_run)
        print("\nsets A and B reproduce the earlier run exactly")
    if feature_fingerprint() != fp:
        stop("frozen cache changed")
    out = os.path.join(T.RESULTS, time.strftime("run_%Y%m%d_%H%M%S_test"))
    os.makedirs(out)
    with open(os.path.join(out, "per_clip.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(table[0]))
        w.writeheader()
        w.writerows(table)
    with open(os.path.join(out, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(result=result, commit=_git_commit(), script_sha256=sha256(os.path.abspath(__file__)),
                       versions=_versions(), shams=SHAMS, seed=0, cache_files=fp[1],
                       manifest_sha256=sha256(T.MANIFEST)), fh, indent=1, default=str)
    print("\nwritten %s in %.0f s" % (out, time.time() - t0))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ear")
    main(ap.parse_args().ear)
