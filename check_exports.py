"""Optional regression checks on the final vector PDFs. Requires PyMuPDF."""
import argparse
import csv
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import pymupdf

if not __debug__:
    raise RuntimeError("Run without -O so validation checks are enabled.")

ROOT = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--data", type=Path, default=ROOT / "data")
parser.add_argument("--pdf", type=Path, default=ROOT / "results" / "plots")
args = parser.parse_args()
with (args.data / "issues.csv").open(newline="", encoding="utf-8") as file:
    rows = {r["issue"]: r for r in csv.DictReader(file)}
with (args.data / "votes.csv").open(newline="", encoding="utf-8") as file:
    votes = {(r["issue"], r["platform"]): r for r in csv.DictReader(file)}

platforms = ["ChatGPT", "Claude", "DeepSeek", "Gemini", "Mistral"]
consensus = {k for k, row in rows.items() if row["status"] == "Consensus"}
assert len(consensus) == 17 and len(rows) == 21 and len(votes) == 105
mm = 72 / 25.4


def check_page(number):
    with pymupdf.open(args.pdf / f"fig{number}.pdf") as doc:
        assert len(doc) == 1
        p = doc[0]
        assert abs(p.rect.width/mm - 150) < 0.1
        assert p.rect.height/mm < (155 if number < 4 else 90)
        assert not p.get_images() and p.get_drawings()
        text = p.get_text().splitlines()
        words = p.get_text("words")
        for w in words:
            assert (p.rect + (-.15,-.15,.15,.15)).contains(pymupdf.Rect(*w[:4])), w
        if number in (2, 3):
            assert [i for i in sorted(text) if i in rows] == sorted(rows)
            for key, row in rows.items():
                pos = text.index(key) + 2
                if number == 2:
                    expected = [votes[key, m]["severity"] for m in platforms
                                if votes[key, m]["severity"]]
                    assert text[pos:pos+len(expected)] == expected, key
                else:
                    assert text[pos] == row["confirm"], key
                    assert text[pos+1] == row["status"].split(" (")[0], key
        if number == 4:
            for m in platforms:
                entries = [v for (k, name), v in votes.items() if name == m]
                ds = Counter(v["decision"] for v in entries)
                ss = Counter(v["severity"] for v in entries)
                idx = [j for j, t in enumerate(text) if t == m]
                assert len(idx) == 2
                for pos, cnt, order in [(idx[0], ds, ("CONFIRM", "UNSURE", "REJECT")),
                                        (idx[1], ss, ("1", "2", "3"))]:
                    expected = [str(cnt[k]) for k in order if cnt[k]]
                    assert text[pos-len(expected):pos] == expected, m
        if number in (5, 7):
            # Decode each ID's plotted cell from PDF coordinates, excluding footnotes.
            bottom, nx, ny = (66, 5, 5) if number == 5 else (56, 3, 3)
            seen = []
            for x1, y1, x2, y2, word, *_ in words:
                x, y = (x1+x2)/(2*mm), (y1+y2)/(2*mm)
                if y >= bottom or not re.fullmatch("I[0-9]{2}", word):
                    continue
                seen.append(word)
                i = int((x-15)/134.5*nx)
                j = int((y-1)/(bottom-1)*ny)
                r = rows[word]
                if number == 5:
                    assert (i+1, 5-j) == (int(r["round1_models"]), int(r["confirm"])), word
                else:
                    assert (i+3, 2-j/2) == (int(r["confirm"]), float(r["median_severity"])), word
            assert sorted(seen) == sorted(rows if number == 5 else consensus)
        if number == 6:
            groups = defaultdict(list)
            for key in consensus:
                groups[rows[key]["theme"]].append(float(rows[key]["median_severity"]))
            for name, vals in groups.items():
                pos = text.index(name)
                assert text[pos+1:pos+3] == [str(len(vals)), f"{mean(vals):.2f}"], name
        print(f"fig{number}.pdf passed ({p.rect.width/mm:.0f} × {p.rect.height/mm:.0f} mm).")


for n in range(2, 8):
    check_page(n)
