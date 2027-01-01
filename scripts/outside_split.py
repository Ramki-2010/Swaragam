"""
Split of the 34 other Carnatic ragas of Zenodo 7278506 into 17 development and 17 sealed ragas.
Rule: docs/research/TONIC/OUTSIDE_RAGAS_DRAFT.md section 3.  Uses raga names and textbook scales only; opens no pitch file.

    python scripts/outside_split.py        writes docs/benchmark/outside_ragas_split.csv; refuses to overwrite
"""
import csv
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "benchmark", "outside_ragas_split.csv")
L = "en.wikipedia.org/wiki/List_of_Janya_ragas"
S = "ragasurabhi.com/carnatic-music/raga/"

# Every note printed in the ascent or descent.  Foreign notes the source lists only beside them are left out.  Read 2027-01-02.
OURS = {"Abhogi": "R2 G2 M1 D2", "Bhairavi": "R2 G2 M1 P D1 D2 N2", "Kalyani": "R2 G3 M2 P D2 N3", "Mohanam": "R2 G3 P D2",
        "Saveri": "R1 G3 M1 P D1 N3", "Shankarabharanam": "R2 G3 M1 P D2 N3", "Thodi": "R1 G2 M1 P D1 N2"}
OTHERS = {                          # name in the data set: (notes, source)
    "Ṣanmukhapriya": ("R2 G2 M2 P D1 N2", L), "Behāg": ("R2 G3 M1 P D2 N3", L + " (row under mela 29)"), "Madhyamāvati": ("R2 M1 P N2", L),
    "Suraṭi": ("R2 G3 M1 P D2 N2", L), "Mukhāri": ("R2 G2 M1 P D1 D2 N2", L), "Kāmavardani": ("R1 G3 M2 P D1 N3", L), "Varāḷi": ("R1 G1 M2 P D1 N3", L),
    "Ānandabhairavi": ("R2 G2 M1 P D2 N2", L), "Sindhubhairavi": ("R1 R2 G2 M1 P D1 N2", L), "Kamās": ("R2 G3 M1 P D2 N2", L), "Bēgaḍa": ("R2 G3 M1 P D2 N3", L),
    "Kānaḍa": ("R2 G2 M1 P D2 N2", L), "Bilahari": ("R2 G3 M1 P D2 N3", L), "Dhanyāsi": ("R1 G2 M1 P D1 N2", L), "Dēvagāndhāri": ("R2 G3 M1 P D2 N3", L),
    "Śrīranjani": ("R2 G2 M1 D2 N2", L), "Pūrvīkaḷyāṇi": ("R1 G3 M2 P D2 N3", S + "raga--poorvikalyani.html"), "Sahānā": ("R2 G3 M1 P D2 N2", L + " (row under mela 28)"),
    "Kāpi": ("R2 G2 M1 P D2 N2 N3", L), "Yadukula kāṁbōji": ("R2 G3 M1 P D2 N2", L), "Nāṭakurinji": ("R2 G3 M1 P D2 N2", L), "Kēdāragauḷa": ("R2 G3 M1 P D2 N2", L),
    "Śrī": ("R2 G2 M1 P D2 N2", L), "Nāṭa": ("R3 G3 M1 P N3", L), "Aṭāna": ("R2 G2 M1 P D2 N2", L), "Māyāmāḷavagauḷa": ("R1 G3 M1 P D1 N3", L),
    "Harikāmbhōji": ("R2 G3 M1 P D2 N2", L), "Karaharapriya": ("R2 G2 M1 P D2 N2", L), "Gauḷa": ("R1 G3 M1 P N3", L), "Kāṁbhōji": ("R2 G3 M1 P D2 N2 N3", L),
    "Hussēnī": ("R2 G2 M1 P D1 D2 N2", L + " (first row)"), "Rītigauḷa": ("R2 G2 M1 P D2 N2", L), "Sāma": ("R2 G3 M1 P D2", S + "raga--sama.html"),
    "Sencuruṭṭi": ("R2 G3 M1 P D2 N2", L)}


def nearest(notes):
    """(ragas of ours whose notes differ least, by how many notes)."""
    gap = {g: len(set(notes.split()) ^ set(x.split())) for g, x in OURS.items()}
    low = min(gap.values())
    return [g for g, v in gap.items() if v == low], low


def split():
    """Rows; a raga is a close relative if its notes differ by at most one note from one of our seven."""
    rows = [dict(raga=r, notes=n, nearest_of_ours=" ".join(nearest(n)[0]), notes_apart=nearest(n)[1], relative=int(nearest(n)[1] <= 1), source=s)
            for r, (n, s) in sorted(OTHERS.items())]
    rng, half = random.Random(0), {}
    near, far = [[r["raga"] for r in rows if r["relative"] == k] for k in (1, 0)]
    rng.shuffle(near)
    rng.shuffle(far)
    order = near + far                          # alternating, so the relatives are halved and then the rest
    for i, r in enumerate(order):
        half[r] = "development" if i % 2 == 0 else "sealed"
    return [dict(r, half=half[r["raga"]]) for r in rows]


if __name__ == "__main__":
    if os.path.exists(OUT):
        raise SystemExit("STOP: %s exists; the draw is made once" % OUT)
    got = split()
    if len(got) != 34 or sum(r["half"] == "sealed" for r in got) != 17:
        raise SystemExit("STOP: expected 34 ragas in two halves of 17")
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(got[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(got)
    for h in ("development", "sealed"):
        print(h, "relatives:", [r["raga"] for r in got if r["half"] == h and r["relative"]], "others:", [r["raga"] for r in got if r["half"] == h and not r["relative"]])
