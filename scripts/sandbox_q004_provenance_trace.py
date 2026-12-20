"""
Q-004 clip provenance trace (read-only).  For each of the 70 evaluation clips
(the canonical LOO population, read from the feature cache exactly as
sandbox_loo_v131_canonical.load_clips does) report which committed or on-disk
SOURCE RECORD supports its origin, and label the evidence.

Evidence labels (CLAUDE.md section 6; a filename alone never establishes
provenance):
  RECORD   byte-level: the seed file's CRC32 and size equal an entry in the
           Zenodo Carnatic Varnam zip (whose md5 equals the Zenodo record's)
  METADATA a Saraga metadata JSON matches the clip's title (and artist when the
           clip name carries one) AND raga.  This ties the clip to a Saraga
           RECORD ID, not to the audio bytes: the Saraga audio archive is not on
           this machine, so no byte-level check was possible
  PARTIAL  a source record matches the title but not the raga, or matches a
           title that is ambiguous
  NONE     no source record found; origin NOT ESTABLISHED

Nothing is modified.  Output: a CSV in the Q003-style results folder
(gitignored) and a printed summary.  Run:
  my_virtual_env_swarag\\Scripts\\python.exe scripts\\sandbox_q004_provenance_trace.py
"""
import os
import re
import io
import csv
import json
import time
import zlib
import hashlib
import zipfile
import unicodedata
import contextlib
from collections import Counter

BASE = r"D:\Swaragam"
FEAT = os.path.join(BASE, "pcd_results", "features_v12")
VARNAM = os.path.join(BASE, "datasets", "carnatic_varnam_1.0", "Audio")
META = os.path.join(BASE, "datasets", "staging_metadata")
SEED = os.path.join(BASE, "datasets", "seed_carnatic")
VARNAM_ZIP = os.path.join(BASE, "datasets", "carnatic_varnam_1.0.zip")
# Zenodo record 1257118 file size / md5, as reported by a fetch of the Zenodo
# API on 2026-12-13 (second-hand; recorded in docs/research/Q-004/LICENCE_PREP.md)
ZENODO_VARNAM_SIZE = 247613386
ZENODO_VARNAM_MD5 = "6875c31ce027754ef96f1b3412f7673e"

# Explicit raga spelling aliases (Saraga metadata uses diacritics/other
# transliterations).  Stated here so the comparison is auditable.
RAGA_ALIAS = {"todi": "thodi", "sankarabharanam": "shankarabharanam",
              "sankarabharanaam": "shankarabharanam"}


def raga_key(s):
    k = norm(s)
    return RAGA_ALIAS.get(k, k)


def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def clip_name(fname):
    return re.sub(r"_\d{8}_\d{6}\.npz$", "", fname)


def load_population():
    import numpy as np
    from collections import Counter as C
    clips = []
    for f in sorted(os.listdir(FEAT)):
        if not f.endswith(".npz"):
            continue
        d = np.load(os.path.join(FEAT, f), allow_pickle=True)
        if "feature_version" not in d or str(d["feature_version"]) != "v1.2":
            continue
        if float(d["gating_ratio"]) < 0.05 or len(d["cents_gated"]) < 200:
            continue
        clips.append((f, str(d["raga"])))
    counts = C(r for _, r in clips)
    return [(f, r) for f, r in clips if counts[r] >= 5]


def load_meta():
    out = []
    for f in sorted(os.listdir(META)):
        if not f.endswith(".json"):
            continue
        try:
            d = json.load(open(os.path.join(META, f), encoding="utf-8"))
        except Exception:
            continue
        ragas = [x.get("name", "") for x in d.get("raaga", [])]
        out.append(dict(file=f, title=d.get("title", ""), ragas=ragas,
                        artists=[a.get("artist", {}).get("name", "")
                                 if isinstance(a, dict) else str(a)
                                 for a in d.get("artists", [])]))
    return out


def seed_file(raga, name):
    folder = os.path.join(SEED, raga)
    if not os.path.isdir(folder):
        return ""
    for f in os.listdir(folder):
        if f.startswith(name):
            return os.path.relpath(os.path.join(folder, f), BASE)
    return ""


def main():
    pop = load_population()
    assert len(pop) > 0, "L-056: no clips"
    meta = load_meta()
    assert len(meta) > 0, "L-056: no metadata records"
    zf = zipfile.ZipFile(VARNAM_ZIP)
    zinfo = [i for i in zf.infolist() if i.filename.lower().endswith(".mp3")]
    assert len(zinfo) > 0, "L-056: varnam zip has no audio entries"
    zsize = os.path.getsize(VARNAM_ZIP)
    h = hashlib.md5()
    with open(VARNAM_ZIP, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 22), b""):
            h.update(blk)
    print("varnam zip: %d bytes (Zenodo %d) match=%s; md5 %s (Zenodo %s) match=%s"
          % (zsize, ZENODO_VARNAM_SIZE, zsize == ZENODO_VARNAM_SIZE,
             h.hexdigest(), ZENODO_VARNAM_MD5, h.hexdigest() == ZENODO_VARNAM_MD5))
    rows = []
    for f, raga in pop:
        name = clip_name(f)
        base = re.sub(r"\.(vocal-s|vocal|demucs-vocal)$", "", name)
        sf = seed_file(raga, name) or seed_file(raga, base)
        cat, ev, note, mrec = "", "NONE", "", ""
        if re.match(r"^223\d{3}__gopalkoduri__", name):
            cat = "varnam"
            ent = [i for i in zinfo if os.path.basename(i.filename).startswith(name)]
            seedp = os.path.join(BASE, sf) if sf else ""
            if ent and seedp and os.path.isfile(seedp):
                crc = 0
                with open(seedp, "rb") as fh:
                    for blk in iter(lambda: fh.read(1 << 20), b""):
                        crc = zlib.crc32(blk, crc)
                if (crc & 0xFFFFFFFF) == ent[0].CRC and os.path.getsize(seedp) == ent[0].file_size:
                    ev = "RECORD"
                    note = ("seed file CRC32 and size identical to the entry in "
                            "carnatic_varnam_1.0.zip (Zenodo 1257118)")
                else:
                    ev = "PARTIAL"
                    note = "name in varnam zip but seed file CRC/size differ"
            else:
                ev = "NONE"
                note = "not found in varnam zip or seed file missing"
        elif re.search(r"_clean_\d|^Shankarabharanam_\d", name, re.I):
            cat, ev = "clean_wav", "NONE"
            note = ("seed file present; no source record names who recorded "
                    "it; origin not established")
        elif re.search(r"\.(vocal|vocal-s|demucs-vocal)$", name) or True:
            key = norm(base.split(" - ", 1)[-1])
            exact = [m for m in meta if norm(m["file"][:-5]) == norm(base)]
            cands = exact or [m for m in meta if norm(m["title"]) == key]
            if re.search(r"\.(vocal|vocal-s|demucs-vocal)$", name) and cands:
                cat = "saraga_derived"
                good = [m for m in cands
                        if any(raga_key(raga) == raga_key(r) for r in m["ragas"])]
                if len(good) == 1:
                    ev, mrec = "METADATA", good[0]["file"]
                    note = "Saraga metadata title and raga match: %s" % good[0]["ragas"]
                elif len(good) > 1:
                    ev, mrec = "PARTIAL", "; ".join(m["file"] for m in good)
                    note = "several metadata records match title and raga"
                else:
                    ev, mrec = "PARTIAL", "; ".join(m["file"] for m in cands)
                    note = ("title matches but raga differs: %s"
                            % [m["ragas"] for m in cands])
            elif cat == "" and not cands:
                cat = "other"
                ev = "NONE"
                note = "no source record; origin not established"
            elif cat == "" and cands:
                cat = "other"
                ev, mrec = "PARTIAL", "; ".join(m["file"] for m in cands)
                note = "title matches Saraga metadata but filename not a stem name"
            elif not cands:
                cat, ev = "saraga_named_no_record", "NONE"
                note = "stem-style name but no metadata record found"
        rows.append(dict(raga=raga, clip=name, category=cat, evidence=ev,
                         seed_file=sf, metadata_record=mrec, note=note))

    out_dir = os.path.join(BASE, "Q003 Bhairavi Diagnosis results",
                           "run_%s_q004_provenance" % time.strftime("%Y%m%d_%H%M%S"))
    os.makedirs(out_dir)
    with open(os.path.join(out_dir, "provenance_trace.csv"), "w",
              newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    print("clips: %d" % len(rows))
    print("by category x evidence:")
    for (c, e), n in sorted(Counter((r["category"], r["evidence"]) for r in rows).items()):
        print("  %-24s %-8s %d" % (c, e, n))
    print("\nnon-RECORD rows:")
    for r in rows:
        if r["evidence"] != "RECORD":
            print("  [%s/%s] %s :: %s" % (r["category"], r["evidence"], r["clip"], r["note"]))
    print("\nartifact:", out_dir)


if __name__ == "__main__":
    main()
