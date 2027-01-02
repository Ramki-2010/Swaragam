"""
Second sealed set: recordings of ragas that no rule of this project has been fitted or scored on.  Rules: docs/research/TONIC/SEALED_SET_2.md.
Reads metadata and the audio archive's table of contents only; opens and downloads no audio and no pitch file.

    python scripts/sealed_set_2.py META.zip END.bin   writes docs/benchmark/sealed_set_2.csv; refuses to overwrite
        META.zip = "saraga metadata.zip" of Zenodo 17405610; END.bin = the last 1 MiB of its "saraga audio.zip"
"""
import csv
import glob
import json
import os
import struct
import sys
import zipfile
from collections import Counter, defaultdict

import fetch_saraga_audiovisual as F
from outside_split import OTHERS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "benchmark", "sealed_set_2.csv")
LOCAL = os.path.join(ROOT, "datasets", "staging_saraga", "saraga1.5_carnatic")
MIN_SECONDS = 60

# Spellings are compared without case, accents, spaces and signs (F.plain).  Another name for one of our seven or of the 34 already opened -> not new.
OURS = {"abhogi", "bhairavi", "kalyani", "mohanam", "saveri", "shankarabharanam", "shankarabharnam", "sankarabharanam", "thodi", "todi"}
SEEN = {F.plain(r) for r in OTHERS} | {"kaanada", "huseni", "khamas", "kharaharapriya", "mayamalavagowla", "nattai", "nattakurinji", "pantuvarali", "kamavardanipantuvarali", "poorvikalyani", "poovikalyani",
                                       "reethigowla", "reetigowla", "shanmukhapriya", "shriraga", "sriraga", "suruti", "surutti", "kedaragaula", "yadukulakambhoji"}
NOT_ONE_RAGA = {"ragamalika": "a garland of ragas", "navaragamalika": "a garland of ragas", "valachivaachi": "a garland of ragas (title and raga swapped)", "adi": "names a tala, not a raga",
                "saraga": "not a raga name", "kannada": "may be Kannada or the opened Kanada"}
SAME = {"janarajani": "janaranjani", "lalitha": "lalita", "poorvi": "purvi", "simmhendramadhyamam": "simhendramadhyamam", "hamsadhvani": "hamsadhwani", "dvijavanti": "dwijavanti", "des": "desh",
        "dhanasri": "dhanashree", "lalitapancamam": "lalitapanchama", "brndavanasaranga": "brindavanasaranga", "cakravakam": "chakravakam", "sowrashtam": "saurastram"}
EXPOSED = {"hindolam", "hamsadhwani"}           # one full-mix recording each in the blind test of 2026-03-11 (BUG-009), with the system of that time; other recordings than these
COLUMNS = "raga,raga_as_labelled,part,singer,title,source,entry,bytes,crc32,seconds_in_metadata,used_before".split(",")


def raga_of(label):
    p = F.plain(label)
    return SAME.get(p, p)


def verdict(labels):
    """None if the recording's raga is new to us, otherwise why not."""
    if len(labels) != 1:
        return "no raga label" if not labels else "more than one raga label"
    p = F.plain(labels[0])
    return "one of our seven" if p in OURS else "among the 34 opened" if p in SEEN else NOT_ONE_RAGA.get(p)


def contents(path):
    """{file in the audio archive: (bytes, crc32)} from the archive's own table of contents."""
    with open(path, "rb") as fh:
        b = fh.read()
    e = b.rfind(b"PK\x06\x06")
    total, _, start = struct.unpack("<QQQ", b[e + 32:e + 56])
    i, out = start - (F.AUDIO_SIZE - len(b)), {}
    for _ in range(total):
        if b[i:i + 4] != b"PK\x01\x02":
            raise SystemExit("STOP: the archive's table of contents could not be read")
        crc, _, big, n, x, c = struct.unpack("<IIIHHH", b[i + 16:i + 34])
        name = b[i + 46:i + 46 + n].decode("utf-8")
        if "__MACOSX" not in name and not name.endswith("/"):
            out[name] = (big, "%08x" % crc)
        i += 46 + n + x + c
    return out


def main(meta, end):
    if os.path.exists(OUT):
        raise SystemExit("STOP: %s exists; the set is fixed once" % OUT)
    import hashlib
    with open(meta, "rb") as fh:
        if hashlib.md5(fh.read()).hexdigest() != F.META_MD5:
            raise SystemExit("STOP: metadata does not match the MD5 on Zenodo")
    files, rows, left = contents(end), [], defaultdict(list)
    with zipfile.ZipFile(meta) as z:
        for n in sorted(z.namelist()):
            if not n.endswith(".json") or "__MACOSX" in n:
                continue
            d, (singer, folder) = json.loads(z.read(n)), n.split("/")[1:3]
            labels = [x["name"] for x in d.get("raaga") or []]
            why = verdict(labels)
            voice = [f for f in files if F.plain(singer) in map(F.plain, f.split("/")) and F.plain(folder) in map(F.plain, f.split("/")) and "vocal" in f.split("/")[-1].lower()]
            sec = d.get("length")
            if not why and len(voice) != 1:
                why = "no single voice track"
            if not why and sec and sec < MIN_SECONDS:
                why = "under %d s" % MIN_SECONDS
            if why:
                left[why].append("%s (%s)" % (d["title"], "+".join(labels)))
                continue
            rows.append(dict(raga=raga_of(labels[0]), raga_as_labelled=labels[0], part="test", singer=singer, title=d["title"], source="zenodo 17405610", entry=voice[0], bytes=files[voice[0]][0], crc32=files[voice[0]][1],
                             seconds_in_metadata=round(sec) if sec else "", used_before="raga only, 2026-03-11" if raga_of(labels[0]) in EXPOSED else ""))
    for p in sorted(glob.glob(os.path.join(LOCAL, "**", "*.json"), recursive=True)):
        with open(p, encoding="utf-8") as fh:
            d = json.load(fh)
        labels = [x.get("name") or x.get("common_name") for x in d.get("raaga") or []]
        if "raaga" not in d or verdict(labels):
            continue
        lead = "; ".join(a["artist"]["name"] for a in d.get("artists", []) if a.get("lead")) or "; ".join(a["name"] for a in d.get("album_artists", []))
        r = raga_of(labels[0])
        rows.append(dict(raga=r, raga_as_labelled=labels[0], part="reserve", singer=lead, title=d["title"], source="saraga 1.5", entry=os.path.relpath(p, LOCAL).replace("\\", "/"),
                         seconds_in_metadata=round(d.get("length", 0) / 1000), used_before="this recording, 2026-03-11" if r == "hamsadhwani" else ""))
    rows.sort(key=lambda r: (r["part"] != "test", r["raga"], r["singer"], r["title"]))
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, COLUMNS, restval="", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for part in ("test", "reserve"):
        x = [r for r in rows if r["part"] == part]
        print("%s: %d recordings, %d ragas, %d singers: %s" % (part, len(x), len({r["raga"] for r in x}), len({r["singer"] for r in x}), dict(Counter(r["raga"] for r in x).most_common())))
    print("left out of the test:")
    for why, t in left.items():
        print("  %-28s %3d  %s" % (why, len(t), "; ".join(t) if why not in ("one of our seven", "among the 34 opened") else ", ".join(sorted({x[x.rindex("(") + 1:-1] for x in t}))))


def sealed_ragas():
    """Spellings (F.plain) of every raga held back, test and reserve."""
    with open(OUT, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    return {r["raga"] for r in rows} | {F.plain(r["raga_as_labelled"]) for r in rows}


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
