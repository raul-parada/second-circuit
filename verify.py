"""Verify the research copy and its supporting data without overwriting outputs."""
import csv
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "data" / "Second_Circuit_Round2_workbook.xlsx"


def run(*args):
    subprocess.run([sys.executable, "-X", "utf8", *map(str, args)], cwd=ROOT, check=True)


def check_screens():
    screens = ROOT / "screens"
    guide = ROOT / "thesis" / "appendices" / "Second_Circuit_Evaluator_Guide.pdf"
    with (screens / "coordinates.csv").open(encoding="utf-8", newline="") as stream:
        records = list(csv.DictReader(stream))
    assert len(records) == 21
    seen = set()
    with pdf.open(guide) as document:
        for record in records:
            name = record["screen"]
            if record["set"] == "guide":
                seen.add(name)
                page = document[int(record["guide_page"]) - 1]
                image, = page.get_images()
                original = pdf.Pixmap(document, image[0])
                copy = pdf.Pixmap(str(screens / "guide_images" / (name + ".png")))
                assert original.samples == copy.samples, name
                assert sha256(copy.samples).hexdigest() == record["guide_rgb_sha256"], name
                assert (screens / "guide_vectors" / (name + ".svg")).is_file()
            else:
                assert record["set"] == "thesis"
                assert (screens / "thesis_vectors" / (record["name"] + ".svg")).is_file()
                with pdf.open(ROOT / "thesis" / "figures" / record["pdf"]) as frame:
                    page = frame[0]
                    assert len(frame) == 1 and page.get_pixmap().color_topusage()[0] < .95, name
                    assert page.rect.width == int(record["right_pt"]) - int(record["left_pt"])
                    assert page.rect.height == int(record["top_pt"]) - int(record["bottom_pt"])
                    assert all(page.rect.intersects(pdf.Rect(s["bbox"])) for s in page.get_texttrace())
    assert len(seen) == 14
    print("All 14 guide images match. Seven PDF frames passed geometry and content checks.")


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so validation checks are enabled.")
    with TemporaryDirectory() as out:
        work = Path(out)
        run("scripts/extract_workbook.py", BOOK, "--out", work)
        for file in ("issues.csv", "votes.csv"):
            assert (work / file).read_text(encoding="utf-8") == (ROOT / "data" / file).read_text(encoding="utf-8"), file
        run("scripts/analyse_panel.py", "--check")
        run("scripts/verify_tables.py")
        run("scripts/plot_panel.py", "--out", work / "plots")
        run("scripts/check_exports.py", "--pdf", work / "plots")
        run("scripts/check_exports.py")
        run("diagrams/check_diagrams.py", "--workbook", BOOK)
    check_screens()
    with pdf.open(ROOT / "Second_Circuit.pdf") as thesis:
        text = "\n".join(p.get_text() for p in thesis)
        assert all(term not in text for term in ("TODO", "@student.", "??"))
        assert "Research copy" in text and "Raúl Parada Medina" in text
        print(f"Research PDF checked ({len(thesis)} pages).")


if __name__ == "__main__":
    main()
