"""
Staging DRAFT for a possible v1.7.0: which clips stay, which Saraga Audiovisual recordings could replace the 25 clips without a licence, and
which new ragas have enough recordings.  A plan only: builds no features, downloads no audio, changes no existing version.
Text: docs/research/DATASET-NEXT/V170_STAGING_DRAFT.md.

    python scripts/plan_dataset_v170.py META.zip [END.bin]   META.zip = "saraga metadata.zip" of Zenodo 17405610; the audio archive's index is read from Zenodo, or from END.bin, its saved last bytes
    python scripts/plan_dataset_v170.py score          seen recordings only: what leaving out the 25 clips does to the answers
"""
import csv
import hashlib
import json
import os
import struct
import sys
import zipfile
from collections import Counter, defaultdict

import fetch_saraga_audiovisual as F
import sealed_set_2 as Z

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BENCH = os.path.join(ROOT, "docs", "benchmark")
OUT = os.path.join(BENCH, "staging_v170_draft.csv")
NEED = 5                                                            # independent singers and songs per raga, set by the researcher 2027-01-02
SPELLING = {"Poorvikalyani": "Purvikalyani", "Poorvi Kalyani": "Purvikalyani", "Khamas": "Khamas", "Varali": "Varali", "Hindolam": "Hindolam",
            "Kharaharapriya": "Kharaharapriya", "Reethigowla": "Reetigowla", "Maya Malava Gowla": "Mayamalavagowla", "Hamsadhwani": "Hamsadhwani",
            "Behag": "Behag", "Shankarabharnam": "Shankarabharanam", **F.RAGAS}
OURS = set(F.RAGAS.values())
SAME_SONG = {"Ka Vaa Vaa": "Kaa Vaa Vaa", "Lambodharaya Namaste": "Shri Lamboradharaya Namaste"}        # by title, not by ear
NOT_USED = {"Gati Neeye": "label contradicted (Sahana in an independent list)", "Sri VIshwanatham Bhaje": "a garland of fourteen ragas"}
BY_TITLE = {"05-Koluvamaregada-MalladiBros": "Koluvamaragada"}      # the one unlicensed clip whose own song is in the collection
COLUMNS = "clip,raga,status,replaces,source,source_entry,singer,title,bytes,sha256,licence,licence_ready,what_is_missing".split(",")


def rows_of(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def index(saved=None):
    """{file in the audio archive: bytes}, from the archive's own table of contents: its last bytes, from Zenodo or from a saved copy."""
    if saved:
        with open(saved, "rb") as fh:
            b = fh.read()
    else:
        b = F.fetch(F.AUDIO, F.AUDIO_SIZE - (1 << 20), F.AUDIO_SIZE - 1)
    e = b.rfind(b"PK\x06\x06")
    total, size, start = struct.unpack("<QQQ", b[e + 32:e + 56])
    i, out = start - (F.AUDIO_SIZE - len(b)), {}
    for _ in range(total):
        if b[i:i + 4] != b"PK\x01\x02":
            raise SystemExit("STOP: the archive's index could not be read")
        big, n, x, c = struct.unpack("<IHHH", b[i + 24:i + 34])
        name = b[i + 46:i + 46 + n].decode("utf-8")
        if "__MACOSX" not in name and not name.endswith("/"):
            out[name] = big
        i += 46 + n + x + c
    return out


def recordings(meta, saved=None):
    """Every recording of a raga we look at: raga, singer, title, folder, voice file (or None)."""
    with open(meta, "rb") as fh:
        if hashlib.md5(fh.read()).hexdigest() != F.META_MD5:
            raise SystemExit("STOP: metadata does not match the MD5 on Zenodo")
    files, out = index(saved), []
    with zipfile.ZipFile(meta) as z:
        for n in z.namelist():
            if not n.endswith(".json") or "__MACOSX" in n:
                continue
            d = json.loads(z.read(n))
            ragas = [x["name"] for x in d.get("raaga") or []]
            if len(ragas) != 1 or ragas[0] not in SPELLING:
                continue
            singer, folder = n.split("/")[1:3]
            voice = [f for f in files if F.plain(singer) in map(F.plain, f.split("/")) and F.plain(folder) in map(F.plain, f.split("/")) and "vocal" in f.split("/")[-1].lower()]
            out.append(dict(raga=SPELLING[ragas[0]], spelled=ragas[0], singer=singer, title=d["title"], voice=voice[0] if len(voice) == 1 else None, bytes=files[voice[0]] if len(voice) == 1 else ""))
    return sorted(out, key=lambda r: (r["raga"], r["singer"], r["title"]))


def main(meta, saved=None):
    if os.path.exists(OUT):
        raise SystemExit("STOP: %s exists" % OUT)
    R, have = recordings(meta, saved), {(r["raga_label"], r["source_entry"]): r for r in rows_of(os.path.join(BENCH, "manifest_v160_candidate.csv")) if r["source_group"] == "saraga_av"}
    whole = {r["entry"]: r["sha256"] for r in rows_of(os.path.join(F.OUT, "fetched.csv"))}       # of the complete files, as the sizes are
    table = []
    for r in rows_of(os.path.join(BENCH, "manifest_v140.csv")):
        gone = r["source_group"] == "unestablished"
        table.append(dict(clip=r["clip"], raga=r["raga_label"], status="leaves: no licence" if gone else "stays", source=r["source_archive"] or "unknown", source_entry=r["source_entry"],
                          bytes=r["seed_size"], sha256=r["seed_sha256"], licence=r["licence_status"], licence_ready="no" if gone else "open question" if r["source_group"] == "saraga" else "second-hand",
                          what_is_missing="" if gone else "MTG's answer" if r["source_group"] == "saraga" else "check of the Zenodo record by the researcher"))
    for r in R:
        if r["title"] in NOT_USED:
            print("not used: %s, %s" % (r["title"], NOT_USED[r["title"]]))
            continue
        if r["raga"] in OURS:
            m = have.get((r["raga"], r["voice"]))
            table.append(dict(clip=m["clip"] if m else "(new)", raga=r["raga"], status="candidate", source="zenodo 17405610", source_entry=r["voice"] or "", singer=r["singer"], title=r["title"], bytes=r["bytes"],
                              sha256=whole.get(r["voice"], ""), licence="CC BY-NC 4.0 (Zenodo record)", licence_ready="yes", what_is_missing="" if m else "download, Sa, copy check"))
    for g in sorted(OURS):
        new, old = [t for t in table if t["raga"] == g and t["status"] == "candidate"], [t for t in table if t["raga"] == g and t["status"].startswith("leaves")]
        for o in sorted(old, key=lambda t: t["clip"] not in BY_TITLE):
            free = [t for t in new if not t.get("replaces")]
            pick = next((t for t in free if t["title"] == BY_TITLE.get(o["clip"])), None) or next((t for t in free if t["title"] not in BY_TITLE.values()), None)
            if pick:
                pick.update(replaces=o["clip"], status="replacement")
        for t in new:
            if t["status"] == "candidate":
                t["status"] = "addition"
        print("%-17s stays %2d, leaves %d, replaced %d, additions %d -> %d clips" % (g, sum(t["raga"] == g and t["status"] == "stays" for t in table), len(old), sum(t["status"] == "replacement" for t in new),
                                                                                    sum(t["status"] == "addition" for t in new), sum(t["raga"] == g and not t["status"].startswith("leaves") for t in table)))
    by = defaultdict(list)
    for r in R:
        if r["raga"] not in OURS:
            by[r["raga"]].append(r)
    for g, x in sorted(by.items()):
        voice = [r for r in x if r["voice"]]
        singers, songs = len({r["singer"] for r in voice}), len({SAME_SONG.get(r["title"], r["title"]) for r in voice})
        ok = min(singers, songs) >= NEED
        print("%-17s recordings %d, with a voice track %d, singers %d, songs %d -> %s" % (g, len(x), len(voice), singers, songs, "enough" if ok else "too few"))
        if ok:
            held = F.plain(g) in Z.sealed_ragas()                # decided 2027-01-02: a raga of the second sealed set may not join the library
            table += [dict(clip="(new)", raga=g, status="held back: sealed set 2" if held else "new raga", source="zenodo 17405610", source_entry=r["voice"], singer=r["singer"], title=r["title"], bytes=r["bytes"], licence="CC BY-NC 4.0 (Zenodo record)",
                           licence_ready="yes", what_is_missing="download, Sa, copy check, label check") for r in voice]
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, COLUMNS, restval="", lineterminator="\n")
        w.writeheader()
        w.writerows(table)
    print(dict(Counter(t["status"] for t in table)), "written:", OUT)


def score():
    import numpy as np
    import sandbox_outside_ragas as O
    import sandbox_v160_full as W
    import sandbox_better_scores as X
    from build_dataset_v140 import OUT_MANIFEST
    from build_dataset_v160 import CONTRADICTED
    raga, Fe, S = X.dataset()
    stays = np.array([r["source_group"] != "unestablished" for r in rows_of(OUT_MANIFEST)])
    new = [v for c, v in W.both_lengths()["first 6 min"].items() if c not in CONTRADICTED]
    Q = W.external()
    add = (np.array([v[0] for v in new]), [np.array([v[2][i] for v in new]) for i in range(3)], np.array([np.sqrt(v[3]).ravel() for v in new]))
    libs = {"69 clips of v1.4.0": (raga, Fe, S), "44 that stay": (raga[stays], [f[stays] for f in Fe], S[stays])}
    libs["44 + 24 recordings"] = tuple(np.concatenate([a, b]) if not isinstance(a, list) else [np.concatenate(p) for p in zip(a, b)] for a, b in zip(libs["44 that stay"], add))
    for what, (g, f, s) in libs.items():
        names = sorted(set(g.tolist()))
        a = [W.judge(x, su, t, g, f, s, np.ones(len(g), bool), names, O.R) for t, x, su in Q]
        print("%-20s %s  62 outside recordings of our ragas: right raga first v1.5.0 %d, TDMS %d; correct/wrong/no name v1.5.0 %s, TDMS with R %s" % (
            what, dict(Counter(g.tolist())), *[sum(r[k][1] == q[0] for r, q in zip(a, Q)) for k in ("v1.5.0", "TDMS")],
            *["%d/%d/%d" % tuple(sum(r[k][0] == o for r in a) for o in ("correct", "wrong", "unknown")) for k in ("v1.5.0", "TDMS")]))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    score() if sys.argv[1] == "score" else main(*sys.argv[1:])
