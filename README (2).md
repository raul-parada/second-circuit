# Panel data

The [Round 2 workbook](Second_Circuit_Round2_workbook.xlsx) is the source for the [issue records](issues.csv) and [votes](votes.csv). Join the two tables on `issue`. The identifiers I01–I21 refer to the same candidates throughout the workbook, the thesis and the analysis.

| Field | Meaning |
|---|---|
| issue, snapshot, candidate | Candidate identifier, screen reference and consolidated description |
| round1_models, round1_runs | Number of retained platforms and individual outputs that raised the issue, respectively |
| theme | Recorded grouping for the theme plot |
| confirm, reject, unsure | Round 2 counts, with exactly five decisions per issue |
| median_severity | Median of scores on confirmations only. A blank indicates no such score. |
| status | At least three confirmations give consensus. At least three rejections give a majority rejection. Other cases remain unresolved. |
| without_mistral | Same rule applied to the four other platforms, retaining a threshold of three |
| platform, decision | One of five platforms and its CONFIRM, REJECT or UNSURE vote |
| severity | Score from 1 to 4 for CONFIRM. Blanks for other decisions are excluded from severity analysis. |

## How to interpret the counts

Each of six chat assistants produced three first-round outputs. Qwen could not see the images, leaving 15 usable outputs across five platforms. The threshold changed after Round 1 from four of six to three of five. One researcher consolidated the issues. Round 2 presented the candidates with earlier support counts and severity ranges. The correlation across rounds is descriptive because these counts could influence subsequent votes.

Round 2 has 105 platform–issue pairs. The workbook also records seven additional suggestions that received no full-panel vote. These suggestions are excluded from the denominator of 21. They appear alongside the run log in the [appendix source](../thesis/appendices/panel.tex).

[Recalculate the statistics](../scripts/analyse_panel.py) from the CSVs or [inspect the summary](../results/panel_summary.md). The checks reproduce the analysis of the recorded decisions. They cannot reconstruct missing chat settings, repeat the initial consolidation independently or establish a human baseline.
