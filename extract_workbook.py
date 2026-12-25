"""Export the plotted records from the original Round 2 workbook.

Read numeric votes from the five paired decision and severity columns.
Cached Excel formula values in the matrix are deliberately ignored.
"""
import argparse
import csv
from collections import Counter
from pathlib import Path
from statistics import median

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
MODELS = ("ChatGPT", "Claude", "DeepSeek", "Gemini", "Mistral")
IDS = [f"I{i:02}" for i in range(1, 22)]
DECISIONS = ("CONFIRM", "REJECT", "UNSURE")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def write_csv(path, columns, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(rows)


def issue_rows(workbook, sheet):
    rows = [r for r in workbook[sheet].iter_rows(min_row=2, values_only=True)
            if str(r[0]).startswith("I") and str(r[0])[1:].isdigit()]
    require(sorted(r[0] for r in rows) == IDS, f"{sheet} needs one row per issue I01-I21")
    return {r[0]: r for r in rows}


def status(c, r):
    # The reduced four-model check also needs at least three votes.
    return ("Consensus" if c >= 3 else
            "Rejected (majority)" if r >= 3 else "No consensus")


def export(workbook, out):
    candidates = issue_rows(workbook, "Candidate issues")
    matrix = issue_rows(workbook, "Round 2 matrix")
    results = issue_rows(workbook, "Results")
    headers = next(workbook["Round 2 matrix"].values)
    for i, platform in enumerate(MODELS):
        d, s = headers[2+2*i:4+2*i]
        require(d.startswith(platform+" decision") and s.startswith(platform+" severity"),
                f"Check column order for {platform}")
    runs = list(workbook["Run log"].iter_rows(min_row=2, values_only=True))
    first = Counter(row[2] for row in runs if row[0] == "R1")
    excluded = Counter(row[2] for row in runs if row[0] == "R1" and row[4] == "NO")
    second = Counter(row[2] for row in runs if row[0] == "R2" and row[4] == "Yes")
    require(first == {m:3 for m in (*MODELS, "Qwen")} and excluded == {"Qwen":3},
            "Unexpected Round 1 platform counts or exclusions")
    require(second == {m:1 for m in MODELS}, "Unexpected Round 2 panel")
    issues, votes = [], []
    for key in IDS:
        a, b, r = candidates[key], matrix[key], results[key]
        require(a[1] == b[1] == r[1], f"{key} snapshot mismatch")
        require(1 <= a[3] <= len(MODELS) and a[3] <= a[4] <= 3*a[3],
                f"{key} incompatible model and run counts")
        decisions, scores = b[2:12:2], b[3:12:2]
        for platform, d, s in zip(MODELS, decisions, scores):
            require(d in DECISIONS and
                    (s in (1, 2, 3, 4) if d == "CONFIRM" else s is None),
                    f"{key} {platform} unexpected decision or severity")
            votes.append((key, platform, d, s))
        c, n, u = (decisions.count(d) for d in DECISIONS)
        med = median(s for s in scores if s is not None)
        require((c, n, u, med) == r[3:7], f"{key} vote counts or median differ from Results")
        require(status(c, n) == r[8], f"{key} status differs from Results")
        require(status(decisions[:-1].count("CONFIRM"), decisions[:-1].count("REJECT")) == r[9],
                f"{key} status without Mistral differs from Results")
        issues.append((key, a[1], a[2], a[3], a[4], r[11], *r[3:7], r[8], r[9]))
    out.mkdir(exist_ok=True, parents=True)
    write_csv(out / "issues.csv", ["issue", "snapshot", "candidate", "round1_models",
              "round1_runs", "theme", "confirm", "reject", "unsure", "median_severity",
              "status", "without_mistral"], issues)
    write_csv(out / "votes.csv", ["issue", "platform", "decision", "severity"], votes)
    print(f"Checked {len(issues)} issues and {len(votes)} decisions against Results.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--out", type=Path, default=ROOT / "data")
    args = parser.parse_args()
    book = openpyxl.load_workbook(args.workbook, read_only=True, data_only=True)
    try:
        export(book, args.out)
    finally:
        book.close()
