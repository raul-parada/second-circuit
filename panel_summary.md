# Second Circuit | Synthetic panel results

**17 of 21 candidates** reached the three-of-five confirmation threshold. Their median severity scores ranged from 1 to 2.

The 105 decisions comprised 81 confirmations, 19 rejections and 5 unsure votes. Only confirmations carry a severity score (1–4).

| Decision group | Count | Issue IDs |
|---|---:|---|
| 5 confirmations | 10 | I02, I05, I08, I10, I11, I12, I14, I16, I17, I21 |
| 4 confirmations | 4 | I01, I09, I15, I20 |
| 3 confirmations | 3 | I03, I04, I13 |
| No consensus | 1 | I06 |
| Rejected (majority) | 3 | I07, I18, I19 |

| Platform | Confirm | Reject | Unsure |
|---|---:|---:|---:|
| ChatGPT | 11 | 9 | 1 |
| Claude | 16 | 4 | 1 |
| DeepSeek | 19 | 2 | 0 |
| Gemini | 19 | 2 | 0 |
| Mistral | 16 | 2 | 3 |

## Agreement and sensitivity

| Measure | Estimate |
|---|---:|
| Krippendorff’s α, nominal decisions | 0.20 |
| Krippendorff’s α, nominal decisions without Mistral | 0.24 |
| Krippendorff’s α, ordinal severity among confirmations | 0.42 |
| Spearman’s ρ, reporting platforms in Round 1 versus confirmations in Round 2 | 0.65 |
| Two-sided asymptotic *p* | 0.001 |

Mistral had limited image access in Round 2. Requiring three of the other four platforms to agree leaves 15 confirmed candidates, 2 majority rejections and 4 unresolved candidates.

| Changed issue | Full panel | Without Mistral |
|---|---|---|
| I03 | Consensus | No consensus |
| I04 | Consensus | No consensus |
| I19 | Rejected (majority) | No consensus |

## Interpretation

The panel prioritised candidate issues in predefined fictional screens. After Round 1, Qwen’s lack of image access led to a change from four of six confirmations to three of five. Round 2 disclosed initial support, so the correlation is descriptive. Agreement between models cannot establish how people would respond or whether an architectural change improves quality. There was no human baseline.

The analysis uses [issue records](../data/issues.csv) and [votes](../data/votes.csv). The first-round counts and study context come from the research records. Only the second-round totals, classifications and summary statistics are recalculated here.
