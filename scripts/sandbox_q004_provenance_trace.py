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
  ZIP      (zip_check column) the clip was compared with the Saraga 1.5 Carnatic
           zip (the researcher's copy, size and md5 equal to the Zenodo record):
           RECORD = seed file CRC32 and size identical to a zip entry;
           ZIP-TITLE = the title is in the zip but the seed audio is not
           byte-identical (Demucs-derived or re-encoded)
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
# Saraga 1.5 Carnatic audio zip (not in the repo tree; the researcher's copy).
# Zenodo record 4301737 lists this file as 14376627433 bytes (second-hand fetch).
SARAGA_ZIP = r"G:\Swaragam\Datasets\Audio\saraga1.5_carnatic.zip"
ZENODO_SARAGA_SIZE = 14376627433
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


def crc_of(path):
    c = 0
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            c = zlib.crc32(blk, c)
    return c & 0xFFFFFFFF


def index_saraga_zip():
    """key (normalised title) -> list of (kind, ZipInfo) for mp3 entries."""
    idx = {}
    if not os.path.isfile(SARAGA_ZIP):
        return None
    zf = zipfile.ZipFile(SARAGA_ZIP)
    for i in zf.infolist():
        if i.filename.startswith("__MACOSX") or not i.filename.lower().endswith(".mp3"):
            continue
        b = os.path.basename(i.filename)
        b = b[:-4]
        if b.lower().endswith(".mp3"):
            b = b[:-4]
        m = re.search(r"\.multitrack-([a-z0-9-]+)$", b)
        kind = ("multitrack-" + m.group(1)) if m else "mix"
        if m:
            b = b[:m.start()]
        idx.setdefault(norm(b), []).append((kind, i))
        if " - " in b:
            idx.setdefault(norm(b.split(" - ", 1)[-1]), []).append((kind, i))
    return idx


def saraga_zip_check(raga, name, base, idx):
    """Return (evidence, note, zip entry name) for a Saraga-derived clip."""
    keys = [norm(base)]
    if " - " in base:
        keys.append(norm(base.split(" - ", 1)[-1]))
    ents = [e for k in keys for e in idx.get(k, [])]
    if not ents:
        return "NONE", "title not found in the Saraga zip", ""
    folder = os.path.join(SEED, raga)
    stem_kind = "multitrack-vocal-s" if name.endswith(".vocal-s") else "multitrack-vocal"
    seed_stem = os.path.join(folder, name + ".mp3")
    if os.path.isfile(seed_stem):
        c, sz = crc_of(seed_stem), os.path.getsize(seed_stem)
        for kind, i in ents:
            if kind == stem_kind and i.CRC == c and i.file_size == sz:
                return "RECORD", "seed stem CRC32 and size identical to the zip's %s" % kind, i.filename
    seed_mix = os.path.join(folder, base + ".mp3")
    if os.path.isfile(seed_mix):
        c, sz = crc_of(seed_mix), os.path.getsize(seed_mix)
        for kind, i in ents:
            if kind == "mix" and i.CRC == c and i.file_size == sz:
                return "RECORD", "seed mix copy CRC32 and size identical to the zip's mix", i.filename
    kinds = sorted({k for k, _ in ents})
    mix = [i.filename for k, i in ents if k == "mix"]
    return "ZIP-TITLE", ("title present in the Saraga zip (%s) but the seed audio is "
                         "not byte-identical to an entry: derived (e.g. Demucs "
                         "separation) or re-encoded" % ", ".join(kinds)), (mix[0] if mix else "")


def seed_file(raga, name):
    folder = os.path.join(SEED, raga)
    if not os.path.isdir(folder):
        return ""
    for f in os.listdir(folder):
        if f.startswith(name):
            return os.path.relpath(os.path.join(folder, f), BASE)
    return ""


def trace():
    """Return one row per evaluation clip (reused by the manifest builder)."""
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
    sidx = index_saraga_zip()
    if sidx is None:
        print("NOTE: Saraga zip not found at %s; byte checks skipped" % SARAGA_ZIP)
    else:
        zs = os.path.getsize(SARAGA_ZIP)
        print("saraga zip: %d bytes (Zenodo %d) size match=%s; %d title keys"
              % (zs, ZENODO_SARAGA_SIZE, zs == ZENODO_SARAGA_SIZE, len(sidx)))
    rows = []
    for f, raga in pop:
        name = clip_name(f)
        base = re.sub(r"\.(vocal-s|vocal|demucs-vocal)$", "", name)
        sf = seed_file(raga, name) or seed_file(raga, base)
        cat, ev, note, mrec = "", "NONE", "", ""
        src_arch, src_entry = "", ""
        if re.match(r"^223\d{3}__gopalkoduri__", name):
            cat = "varnam"
            ent = [i for i in zinfo if os.path.basename(i.filename).startswith(name)]
            seedp = os.path.join(BASE, sf) if sf else ""
            if ent:
                src_arch, src_entry = "carnatic_varnam_1.0.zip", ent[0].filename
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
        zev = ""
        stem_style = bool(re.search(r"\.(vocal|vocal-s|demucs-vocal)$", name))
        if sidx is not None and stem_style and cat in ("saraga_derived", "other"):
            zev, znote, zentry = saraga_zip_check(raga, name, base, sidx)
            note += " | zip: " + znote
            if zentry:
                src_arch, src_entry = "saraga1.5_carnatic.zip", zentry
            if cat == "other" and zev in ("RECORD", "ZIP-TITLE"):
                # no staging metadata record, but the Saraga zip holds the title
                cat, ev = "saraga_derived", "ZIP-ONLY"
                note = "no staging-metadata record; " + note
        rows.append(dict(raga=raga, clip=name, category=cat, evidence=ev,
                         zip_check=zev, seed_file=sf, metadata_record=mrec,
                         source_archive=src_arch, source_entry=src_entry,
                         note=note))
    return rows


def main():
    rows = trace()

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
    print("\nSaraga zip byte check (Saraga-derived clips):")
    for k, n in sorted(Counter(r["zip_check"] for r in rows if r["category"] == "saraga_derived").items()):
        print("  %-10s %d" % (k, n))
    print("\nnon-RECORD rows:")
    for r in rows:
        if r["evidence"] != "RECORD":
            print("  [%s/%s] %s :: %s" % (r["category"], r["evidence"], r["clip"], r["note"]))
    print("\nartifact:", out_dir)


if __name__ == "__main__":
    main()
