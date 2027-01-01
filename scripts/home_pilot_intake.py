"""
Intake of one singer's pilot recordings: docs/research/TONIC/HOME_PILOT.md.  Local only; names no raga and scores nothing.

    python scripts/home_pilot_intake.py S1 --new     makes pcd_results/home_pilot/S1/ with an empty sheet.csv
    python scripts/home_pilot_intake.py S1           checks the files and the sheet, measures the held notes, writes intake.json

Order matters: the sheet with the raga names must be complete before anything is analysed, and its SHA-256 is stored, so a later change shows.
"""
import argparse
import csv
import glob
import hashlib
import json
import os
import re
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PILOT = os.path.join(HERE, "pcd_results", "home_pilot")
SONGS = ["song1", "song2", "song3", "song4"]
NEEDED = ["sa1", "pa", "sa2", "scale"] + SONGS + ["sa3"]
COLUMNS = ["take", "raga_sung", "title", "shruti_of_the_app", "consent_signed_on"]
MIN_SONG_SECONDS = 60                       # HOME_PILOT.md section 3


def sheet_faults(rows):
    """What is missing from the singer's sheet, as plain sentences."""
    by = {r.get("take", ""): r for r in rows}
    out = ["%s: no %s" % (t, c.replace("_", " ")) for t in ["scale"] + SONGS for c in ("raga_sung", "shruti_of_the_app") if not (by.get(t, {}).get(c) or "").strip()]
    if not any((r.get("consent_signed_on") or "").strip() for r in rows):
        out.append("no date for the signed consent")
    return out


def find(folder, singer):
    """({take: path}, faults): exactly one audio file per take, named S1_sa1.*"""
    got, faults = {}, []
    for t in NEEDED:
        hit = [p for p in glob.glob(os.path.join(glob.escape(folder), "%s_%s.*" % (singer, t)))]
        if len(hit) == 1:
            got[t] = hit[0]
        else:
            faults.append("%s_%s: %s" % (singer, t, "missing" if not hit else "%d files" % len(hit)))
    return got, faults


def seconds(path):
    import librosa
    return float(len(librosa.load(path, sr=8000)[0]) / 8000)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("singer", help="S1, S2 or S3: a code, never a name")
    ap.add_argument("--new", action="store_true")
    a = ap.parse_args()
    if not re.fullmatch(r"S\d+", a.singer):
        ap.error("use a code such as S1, never a name")
    folder = os.path.join(PILOT, a.singer)
    sheet = os.path.join(folder, "sheet.csv")
    if a.new:
        if os.path.exists(folder):
            raise SystemExit("STOP: %s exists already" % folder)
        os.makedirs(folder)
        with open(sheet, "w", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerows([COLUMNS] + [[t, "", "", "", ""] for t in ["scale"] + SONGS])
        print("made %s\nfill in sheet.csv with the singer, then copy the recordings there as %s" % (folder, ", ".join("%s_%s" % (a.singer, t) for t in NEEDED)))
        return
    if not os.path.exists(sheet):
        raise SystemExit("STOP: no sheet.csv for %s; start with --new" % a.singer)
    with open(sheet, "rb") as fh:
        raw = fh.read()
    faults = sheet_faults(list(csv.DictReader(raw.decode("utf-8-sig").splitlines())))
    if faults:
        raise SystemExit("STOP: nothing was analysed, the sheet is not complete:\n  " + "\n  ".join(faults))
    got, faults = find(folder, a.singer)
    if faults:
        raise SystemExit("STOP: recordings are missing or double:\n  " + "\n  ".join(faults))
    from sandbox_sa_twice import compare
    length = {t: round(seconds(p), 1) for t, p in got.items()}
    notes = compare([got[t] for t in ("sa1", "sa2", "sa3")], got["pa"])
    out = dict(singer=a.singer, time=time.strftime("%Y-%m-%d %H:%M"), sheet_sha256=hashlib.sha256(raw).hexdigest(), seconds=length, held_notes=notes,
               short_songs=[t for t in SONGS if length[t] < MIN_SONG_SECONDS], files={t: hashlib.sha256(open(p, "rb").read()).hexdigest() for t, p in got.items()})
    if notes["status"] == "measured":
        from sandbox_sa_twice import apart
        mid = sorted((apart(notes["sa_hz"][0], h), h) for h in notes["sa_hz"])[1][1]
        out["sa_for_the_songs_hz"] = mid
    path = os.path.join(folder, "intake.json")
    if os.path.exists(path):
        raise SystemExit("STOP: %s exists; an intake is made once" % path)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "files"}, indent=1))
    print("written:", path)


if __name__ == "__main__":
    main()
