"""Recompute the Second Circuit panel summary and check the supplied issue totals."""
import argparse
import csv
from collections import Counter
from pathlib import Path
from statistics import median

from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
PLATFORMS = ("ChatGPT", "Claude", "DeepSeek", "Gemini", "Mistral")
DECISIONS = ("CONFIRM", "REJECT", "UNSURE")
CONSENSUS, REJECTED, OPEN = "Consensus", "Rejected (majority)", "No consensus"


def alpha(units, ordinal=False):
    """Krippendorff's alpha. Only units with at least two scores form pairs."""
    pairs = [row for row in units if len(row) >= 2]
    counts = Counter(v for row in pairs for v in row)
    # Ordinal distances use category midranks weighted by pooled frequency.
    ranks = {x: sum(n for y, n in counts.items() if y < x) + counts[x] / 2
             for x in counts}

    def distance(x, y):
        return (ranks[x] - ranks[y]) ** 2 if ordinal else int(x != y)

    observed = sum(sum(distance(x, y) for x in row for y in row) / (len(row) - 1)
                   for row in pairs)
    expected = sum(counts[x] * counts[y] * distance(x, y)
                   for x in counts for y in counts) / (sum(counts.values()) - 1)
    return 1 - observed / expected


def status(row):
    """Both the five-platform and four-platform analyses require three votes."""
    if row.count("CONFIRM") >= 3:
        return CONSENSUS
    if row.count("REJECT") >= 3:
        return REJECTED
    return OPEN


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def summary(data):
    issues = sorted(read_csv(data / "issues.csv"), key=lambda r: r["issue"])
    ids = [r["issue"] for r in issues]
    if ids != [f"I{i:02}" for i in range(1, 22)]:
        raise ValueError("Expected one issue per ID from I01 to I21.")

    votes = {}
    for entry in read_csv(data / "votes.csv"):
        key = entry["issue"], entry["platform"]
        decision, score = entry["decision"], entry["severity"]
        if key in votes or key[0] not in ids or key[1] not in PLATFORMS:
            raise ValueError(f"Unexpected or duplicate vote for {key}")
        valid_scores = ("1", "2", "3", "4") if decision == "CONFIRM" else ("",)
        if decision not in DECISIONS or score not in valid_scores:
            raise ValueError(f"Invalid decision or severity for {key}")
        votes[key] = (decision, score)
    if len(votes) != len(ids) * len(PLATFORMS):
        raise ValueError("Every issue requires one vote from each platform.")

    decisions, sensitivity, scores, support = [], [], [], []
    for issue in issues:
        key = issue["issue"]
        row = [votes[key, p][0] for p in PLATFORMS]
        reduced = [votes[key, p][0] for p in PLATFORMS if p != "Mistral"]
        values = [int(votes[key, p][1]) for p in PLATFORMS if votes[key, p][1]]
        models, runs = int(issue["round1_models"]), int(issue["round1_runs"])
        if not 1 <= models <= 5 or not models <= runs <= 3 * models:
            raise ValueError(f"Invalid Round 1 counts for {key}")
        actual = [row.count(d) for d in DECISIONS]
        if (actual != [int(issue[d.lower()]) for d in DECISIONS]
                or status(row) != issue["status"]
                or status(reduced) != issue["without_mistral"]
                or not values or median(values) != float(issue["median_severity"])):
            raise ValueError(f"Votes disagree with issues.csv for {key}")
        decisions.append(row)
        sensitivity.append(reduced)
        scores.append(values)
        support.append(models)

    main = list(map(status, decisions))
    reduced = list(map(status, sensitivity))
    confirmations = [row.count("CONFIRM") for row in decisions]
    rho, p = spearmanr(support, confirmations)
    totals = Counter(v for row in decisions for v in row)
    medians = [median(v) for v, s in zip(scores, main) if s == CONSENSUS]
    lines = [
        "# Second Circuit | Synthetic panel results", "",
        f"**{main.count(CONSENSUS)} of {len(ids)} candidates** reached the three-of-five confirmation threshold. "
        f"Their median severity scores ranged from {min(medians):g} to {max(medians):g}.", "",
        f"The {len(votes)} decisions comprised {totals['CONFIRM']} confirmations, "
        f"{totals['REJECT']} rejections and {totals['UNSURE']} unsure votes. "
        "Only confirmations carry a severity score (1–4).", "",
        "| Decision group | Count | Issue IDs |", "|---|---:|---|",
    ]
    groups = {}
    for key, count, outcome in zip(ids, confirmations, main):
        label = f"{count} confirmations" if outcome == CONSENSUS else outcome
        groups.setdefault(label, []).append(key)
    for label in ("5 confirmations", "4 confirmations", "3 confirmations", OPEN, REJECTED):
        group = groups.get(label, [])
        lines.append(f"| {label} | {len(group)} | {', '.join(group)} |")
    lines += ["", "| Platform | Confirm | Reject | Unsure |", "|---|---:|---:|---:|"]
    for platform, column in zip(PLATFORMS, zip(*decisions)):
        lines.append(f"| {platform} | " + " | ".join(str(column.count(v)) for v in DECISIONS) + " |")

    lines += [
        "", "## Agreement and sensitivity", "",
        "| Measure | Estimate |", "|---|---:|",
        f"| Krippendorff’s α, nominal decisions | {alpha(decisions):.2f} |",
        f"| Krippendorff’s α, nominal decisions without Mistral | {alpha(sensitivity):.2f} |",
        f"| Krippendorff’s α, ordinal severity among confirmations | {alpha(scores, ordinal=True):.2f} |",
        f"| Spearman’s ρ, reporting platforms in Round 1 versus confirmations in Round 2 | {rho:.2f} |",
        f"| Two-sided asymptotic *p* | {p:.3f} |", "",
        "Mistral had limited image access in Round 2. Requiring three of the other four platforms "
        f"to agree leaves {reduced.count(CONSENSUS)} confirmed candidates, "
        f"{reduced.count(REJECTED)} majority rejections and {reduced.count(OPEN)} unresolved candidates.", "",
        "| Changed issue | Full panel | Without Mistral |", "|---|---|---|",
    ]
    for key, before, after in zip(ids, main, reduced):
        if before != after:
            lines.append(f"| {key} | {before} | {after} |")
    lines += [
        "", "## Interpretation", "",
        "The panel prioritised candidate issues in predefined fictional screens. After Round 1, "
        "Qwen’s lack of image access led to a change from four of six confirmations to three of five. "
        "Round 2 disclosed initial support, so the correlation is descriptive. Agreement between "
        "models cannot establish how people would respond or whether an architectural change improves quality. "
        "There was no human baseline.", "",
        "The analysis uses [issue records](../data/issues.csv) and [votes](../data/votes.csv). "
        "The first-round counts and study context come from the research records. "
        "Only the second-round totals, classifications and summary statistics are recalculated here.",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--output", type=Path, default=ROOT / "results" / "panel_summary.md")
    parser.add_argument("--check", action="store_true", help="Compare without writing any files.")
    args = parser.parse_args()
    report = summary(args.data)
    if args.check:
        if not args.output.is_file() or args.output.read_text(encoding="utf-8") != report:
            parser.error("The saved summary is missing or differs from the computed results.")
        print("Panel summary matches the CSV data.")
    else:
        args.output.parent.mkdir(exist_ok=True, parents=True)
        args.output.write_text(report, encoding="utf-8")
        print(f"Wrote {args.output}")
