"""
Build docs/benchmark/manifest.csv for ADR-022 (Option C: a manifest, not data).

One row per evaluation clip (the 70 canonical LOO clips).  Reads the clip
provenance from scripts/sandbox_q004_provenance_trace.py (which compares the
seed files with the researcher's own source archives) and adds the seed file's
SHA-256 so an independent holder of the same files can check them.

NOTHING third-party is copied.  The manifest holds names, hashes, source
archive entry names and a licence-status string only.  Evidence and licence
statements are not legal advice; see docs/research/Q-004/LICENCE_PREP.md.

Run (needs the researcher's source archives; read-only):
  my_virtual_env_swarag\\Scripts\\python.exe scripts\\build_benchmark_manifest.py
"""
import os
import csv
import hashlib

import sandbox_q004_provenance_trace as prov

REPO = prov.BASE
SEED = prov.SEED
OUT = os.path.join(REPO, "docs", "benchmark", "manifest.csv")

LICENCE = {
    "varnam": "CC BY-NC-ND 4.0 (Zenodo 1257118 record; second-hand)",
    "saraga": ("CC BY-NC 4.0 per Saraga repo/site; CC BY-NC-SA 4.0 per Zenodo "
               "4301737 v1.5; conflict unresolved (LICENCE_PREP s.9)"),
    "unestablished": "not established; no licence statement covers this clip",
}
# Findings of scripts/sandbox_q004_extraction_reproducibility.py (docs/research/Q-004/
# LICENCE_PREP.md s.12); recorded here so they appear in the manifest.
UNGATED_THODI = {
    "05-Koluvamaregada-MalladiBros", "19b_FILLER_gajavadana_thodi_krithi-ssi-c09",
    "MS Subbulakshmi-Dasharathi Ni Runamu-Adi-Todi-Thyagaraja", "kamalambike",
    "nI-vantidaivamu-HydBros"}
UNGATED_NOTE = ("stored features made by extract_new_thodi.py with no stability gate "
                "(BUG-019); pitch track reproduces from this seed file, gated cents do not")
NANNU = "Nannu Brova Neeku.vocal"
NANNU_NOTE = ("stored features reproduce byte-for-byte from the archive's "
              "multitrack-vocal stem, NOT from this seed file (a different audio)")
FIELDS = ["clip", "raga_label", "source_group", "evidence", "source_archive",
          "source_entry", "seed_file", "seed_size", "seed_sha256",
          "licence_status", "label_note"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 22), b""):
            h.update(blk)
    return h.hexdigest()


def seed_path(raga, clip):
    """Return (path, how).  how = "" for a direct name match, else a note: the
    feature file name and the seed file name differ and the link is by title."""
    folder = os.path.join(SEED, raga)
    exact = [f for f in os.listdir(folder) if os.path.splitext(f)[0] == clip]
    if len(exact) != 1:
        pre = [f for f in os.listdir(folder) if f.startswith(clip)]
        exact = pre if len(pre) == 1 else []
    if exact:
        return os.path.join(folder, exact[0]), ""
    base = clip.rsplit(".", 1)[0]
    byt = [f for f in os.listdir(folder) if f.startswith(base + ".")
           and os.path.splitext(f)[0] != base]
    if len(byt) == 1:
        return (os.path.join(folder, byt[0]),
                "feature name differs from seed file name; link is by title "
                "only (inference, not established)")
    return "", ""


def main():
    rows = prov.trace()
    assert len(rows) == 70, "L-056: expected 70 clips, got %d" % len(rows)
    out = []
    for r in rows:
        sp, how = seed_path(r["raga"], r["clip"])
        assert sp and os.path.isfile(sp), "no unique seed file for %s" % r["clip"]
        if r["category"] == "varnam" and r["evidence"] == "RECORD":
            group, ev = "varnam", "byte-identical to source-archive entry"
        elif r["category"] == "saraga_derived" and r["zip_check"] == "RECORD":
            group, ev = "saraga", "byte-identical to source-archive entry"
        elif r["category"] == "saraga_derived" and r["zip_check"] == "ZIP-TITLE":
            group, ev = "saraga", ("source recording present in archive; seed audio "
                                   "is derived, not byte-comparable")
        else:
            group, ev = "unestablished", "not established"
        note = ""
        if r["clip"].startswith("Brochevarevarura"):
            note = ("DISPUTED LABEL: byte-identical to a Saraga stem whose Saraga "
                    "raga is Kamas; Wikipedia and karnatik.com also place the kriti "
                    "in Khamas (Mysore Vasudevachar); labelled Mohanam here; kept "
                    "flagged in the frozen baseline and to be excluded in the next "
                    "dataset version (researcher decision 2026-12-20)")
        if how:
            note = (note + "; " if note else "") + how
        if r["clip"] in UNGATED_THODI:
            note = (note + "; " if note else "") + UNGATED_NOTE
        entry = r["source_entry"]
        if r["clip"] == NANNU:
            sidx = prov.index_saraga_zip()
            stem = [i.filename for k, i in sidx[prov.norm("Nannu Brova Neeku")]
                    if k == "multitrack-vocal"]
            assert len(stem) == 1, "expected one multitrack-vocal entry"
            entry = stem[0]
            ev = "stored features byte-reproduce from archive stem entry"
            note = (note + "; " if note else "") + NANNU_NOTE
        out.append(dict(
            clip=r["clip"], raga_label=r["raga"], source_group=group, evidence=ev,
            source_archive=r["source_archive"] if group != "unestablished" else "",
            source_entry=entry if group != "unestablished" else "",
            seed_file=os.path.relpath(sp, SEED).replace("\\", "/"),
            seed_size=os.path.getsize(sp), seed_sha256=sha256(sp),
            licence_status=LICENCE[group], label_note=note))
    out.sort(key=lambda d: (d["raga_label"], d["clip"]))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    from collections import Counter
    print("\nmanifest rows: %d -> %s" % (len(out), OUT))
    print(Counter((d["source_group"], d["evidence"][:30]) for d in out))


if __name__ == "__main__":
    main()
