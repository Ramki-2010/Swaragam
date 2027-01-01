"""
Fetch the Saraga Audiovisual recordings of our seven ragas, without the whole 63 GB archive.

Source: Zenodo record 17405610, "Saraga Audiovisual", CC BY-NC 4.0 as stated there.  Downloads authorised by the researcher 2027-01-01.
Files go to G:/Swaragam/Datasets/Audio/saraga_audiovisual/ (never into the repository; ADR-022), with a table of source, size, CRC and SHA-256.

    python scripts/fetch_saraga_audiovisual.py --list      what the archive holds for these ragas; downloads nothing but its index
    python scripts/fetch_saraga_audiovisual.py             fetches the voice track and the full mix of each; can be stopped and started again
    python scripts/fetch_saraga_audiovisual.py --heads     first 365 s of each, into first_6_min/ (all that our extractor reads)
"""
import argparse
import concurrent.futures as cf
import csv
import hashlib
import http.client
import io
import json
import os
import re
import struct
import time
import unicodedata
import urllib.request
import zipfile

BASE = "https://zenodo.org/api/records/17405610/files/"
AUDIO, AUDIO_SIZE = BASE + "saraga%20audio.zip/content", 63483045992
META, META_MD5 = BASE + "saraga%20metadata.zip/content", "1f5cd4b1287d07a87e8dd51a178dd0a1"
OUT = r"G:\Swaragam\Datasets\Audio\saraga_audiovisual"
RAGAS = {"Abhogi": "Abhogi", "Bhairavi": "Bhairavi", "Kalyani": "Kalyani", "Mohanam": "Mohanam", "Saveri": "Saveri",
         "Shankarabharanam": "Shankarabharanam", "Thodi": "Thodi"}      # the archive's spelling -> ours
AGENT = {"User-Agent": "python-urllib"}


def fetch(url, first=None, last=None, tries=12):
    """The whole file, or bytes first..last; a dropped connection is continued from where it stopped."""
    got = b""
    for k in range(tries):
        try:
            h = dict(AGENT, **({"Range": "bytes=%d-%d" % (first + len(got), last)} if first is not None else {}))
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
                if first is not None and r.status != 206:
                    raise OSError("the server ignored the range")
                if first is None:
                    return r.read()
                while x := r.read1(1 << 16):
                    got += x
        except (OSError, http.client.HTTPException) as e:
            print("  retry after %r" % e, flush=True)
            time.sleep(min(2 ** k, 30))
        if first is not None and len(got) == last - first + 1:
            return got
    raise SystemExit("STOP: download failed: " + url)


class Remote(io.RawIOBase):
    """The archive as a read-only file, fetched in pieces as zipfile asks for them; reading on, AHEAD pieces at a time."""
    AHEAD = 5

    def __init__(self, piece=8 << 20):
        self.pos, self.piece, self.have, self.pool, self.last = 0, piece, {}, cf.ThreadPoolExecutor(self.AHEAD), -9

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        self.pos = off + (0, self.pos, AUDIO_SIZE)[whence]
        return self.pos

    def readinto(self, b):
        k = self.pos // self.piece
        if self.pos >= AUDIO_SIZE:
            return 0
        ahead = self.AHEAD if k in (self.last, self.last + 1) else 1
        self.last = k
        self.have = {j: self.have.get(j) or self.pool.submit(fetch, AUDIO, j * self.piece, min((j + 1) * self.piece, AUDIO_SIZE) - 1)
                     for j in range(k, k + ahead) if j * self.piece < AUDIO_SIZE}
        part = self.have[k].result()[self.pos - k * self.piece:][:len(b)]
        b[:len(part)] = part
        self.pos += len(part)
        return len(part)


def plain(s):
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", s.lower())


def wanted():
    b = fetch(META)
    if hashlib.md5(b).hexdigest() != META_MD5:
        raise SystemExit("STOP: metadata does not match the MD5 on Zenodo")
    out = []
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        for n in z.namelist():
            if n.endswith(".json") and "__MACOSX" not in n:
                d = json.loads(z.read(n))
                hit = [RAGAS[x["name"]] for x in d.get("raaga") or [] if x["name"] in RAGAS]
                if hit and len(d["raaga"]) == 1:
                    lead = [a["name"] for a in d["artists"] if a.get("lead")]
                    out.append(dict(raga=hit[0], singer=n.split("/")[1], lead="; ".join(lead), title=d["title"], folder=n.split("/")[2],
                                    meta_entry=n, mbid=d.get("mbid", "")))
    return sorted(out, key=lambda r: (r["raga"], r["singer"], r["folder"]))


def head(job):
    """First 365 s of one entry as a valid WAV: the same samples, with the two length fields of the header changed."""
    entry, path = job
    if os.path.exists(path):
        return path
    with zipfile.ZipFile(io.BufferedReader(Remote(4 << 20), 1 << 20)) as z, z.open(entry) as src:
        b = src.read(1 << 16)
        f, d = b.index(b"fmt "), b.index(b"data")
        rate, align = struct.unpack("<I", b[f + 16:f + 20])[0] // 1, struct.unpack("<H", b[f + 20:f + 22])[0]
        size = min(365 * (rate - rate % align), struct.unpack("<I", b[d + 4:d + 8])[0])
        while len(b) < d + 8 + size and (x := src.read(1 << 20)):
            b += x
    b = b[:d + 8 + size]
    b = b[:4] + struct.pack("<I", len(b) - 8) + b[8:d + 4] + struct.pack("<I", len(b) - d - 8) + b[d + 8:]
    with open(path + ".part", "wb") as fh:
        fh.write(b)
    os.replace(path + ".part", path)
    return path


def name_of(r, i):
    return "%s__%s__%s__%s" % (r["raga"], plain(r["singer"]), plain(r["folder"]), re.sub(r"[^\w.-]", "_", os.path.basename(i.filename)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--heads", action="store_true")
    a = ap.parse_args()
    z = zipfile.ZipFile(io.BufferedReader(Remote(), 1 << 20))
    audio = [i for i in z.infolist() if not i.is_dir() and "__MACOSX" not in i.filename]
    rows = wanted()
    for r in rows:
        r["all"] = [i for i in audio if plain(r["singer"]) in map(plain, i.filename.split("/")) and plain(r["folder"]) in map(plain, i.filename.split("/"))]
        r["take"] = [i for i in r["all"] if "vocal" in (b := os.path.basename(i.filename).lower()) or "multitrack" not in b]
    if a.list:
        print("%d entries in the archive; %d recordings of our ragas" % (len(audio), len(rows)))
        for r in rows:
            print(ascii("%-16s %-24s %-28s" % (r["raga"], r["singer"], r["title"])), [(os.path.basename(i.filename), round(i.file_size / 1e6)) for i in r["all"]])
        print("to fetch: %.2f GB" % (sum(i.compress_size for r in rows for i in r["take"]) / 1e9))
        return
    os.makedirs(OUT, exist_ok=True)
    if a.heads:
        folder = os.path.join(OUT, "first_6_min")
        os.makedirs(folder, exist_ok=True)
        jobs = [(r, i, os.path.join(folder, name_of(r, i))) for r in rows for i in r["take"]]
        with cf.ProcessPoolExecutor(6) as ex:
            for k, p in enumerate(ex.map(head, [(i.filename, p) for _, i, p in jobs]), 1):
                print("%d of %d  %s" % (k, len(jobs), ascii(os.path.basename(p))), flush=True)
        with open(os.path.join(folder, "fetched.csv"), "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow("file,raga,singer,title,lead,entry,bytes,sha256,source,licence".split(","))
            for r, i, p in jobs:
                with open(p, "rb") as f:
                    b = f.read()
                w.writerow([os.path.basename(p), r["raga"], r["singer"], r["title"], r["lead"], i.filename, len(b), hashlib.sha256(b).hexdigest(),
                            "zenodo 17405610", "CC BY-NC 4.0"])
        print("DONE heads: %d files" % len(jobs))
        return
    table = os.path.join(OUT, "fetched.csv")
    done = {}
    if os.path.exists(table):
        with open(table, encoding="utf-8", newline="") as fh:
            done = {r["entry"]: r for r in csv.DictReader(fh)}
    for r in rows:
        for i in r["take"]:
            if i.filename in done:
                continue
            name = name_of(r, i)
            path, t, h = os.path.join(OUT, name), time.time(), hashlib.sha256()
            with z.open(i) as src, open(path + ".part", "wb") as dst:         # zipfile checks the CRC at the end
                while b := src.read(1 << 20):
                    dst.write(b)
                    h.update(b)
            os.replace(path + ".part", path)
            done[i.filename] = dict(file=name, raga=r["raga"], singer=r["singer"], title=r["title"], lead=r["lead"], entry=i.filename,
                                    bytes=i.file_size, crc32="%08x" % i.CRC, sha256=h.hexdigest(), meta_entry=r["meta_entry"],
                                    source="zenodo 17405610", licence="CC BY-NC 4.0")
            with open(table + ".new", "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, list(done[i.filename]))
                w.writeheader()
                w.writerows(done.values())
            os.replace(table + ".new", table)
            print("%s  %.0f MB in %.0f s" % (ascii(name), i.file_size / 1e6, time.time() - t), flush=True)
    print("DONE: %d files in %s" % (len(done), OUT))


if __name__ == "__main__":
    main()
