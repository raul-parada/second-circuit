# Second Circuit

**How can a recommendation, its explanation and its summary stay consistent after someone changes an answer?**

[Read the thesis](Second_Circuit.pdf) · [Inspect the mockup](screens/README.md) · [Check the results](results/panel_summary.md) · [Edit the diagrams](diagrams/README.md)

Raúl Parada Medina · MSc in Software Engineering · Blekinge Institute of Technology

*Evaluating Architectural Tactics for AI-Enabled Mobile E-Waste Decision Support — A Scenario-Based Investigation of Quality Trade-Offs*

## A correction that changes the recommendation

In this fictional mobile mockup, a person considering repair answers two condition questions. Compare the [conditional repair assessment](screens/guide_images/A05.png) with the [outcome when safety is uncertain](screens/guide_images/B01.png). If an answer changes, what stops the summary from displaying an earlier recommendation?

The thesis compares independent derivation in three components (D0) with a shared, versioned decision record (D1). In D1, a correction invalidates the previous record. A result can be published only if its input revision is still current. This gives the three views a common source for the outcome, reasons and unknowns. It also introduces coordination work when the contract changes.

![D1 uses one decision record for three views. D0 lets each component derive its own result.](diagrams/architecture.svg)

[Correction sequence](diagrams/correction.pdf) · [Information contract](thesis/chapters/contract.tex) · [Researcher rule specification](thesis/figures/rules_researcher.pdf)

The architecture is a proposal. The screens illustrate predetermined cases. They cannot establish how the software derives a decision or how either design performs in operation.

## What the panel found

Five LLM platforms reviewed 21 candidate issues in 14 mockup screens. **17 issues received at least three confirmations**, including ten confirmed by all five. Agreement on decisions was low (Krippendorff’s α = 0.20). The results help prioritise questions for further review. No completed human review was available, and the exercise provides no measurement of architectural quality effects.

[Study flow](diagrams/study_flow.pdf) · [Decisions](results/plots/fig2.pdf) · [Confirmation counts](results/plots/fig3.pdf) · [Platform profiles](results/plots/fig4.pdf) · [Round comparison](results/plots/fig5.pdf) · [Themes](results/plots/fig6.pdf) · [Priority matrix](results/plots/fig7.pdf)

## Reproduce the analysis

Use Python 3.12 in a virtual environment. From the repository root, run the following commands with the environment activated.

~~~sh
python -m pip install -r requirements.txt
python scripts/verify.py
~~~

The check reads the [workbook](data/Second_Circuit_Round2_workbook.xlsx), compares both CSVs and the thesis tables, recalculates the statistics, regenerates six plots in a temporary directory, and checks the diagrams, guide images and research PDF. It leaves the tracked files unchanged. See the [data dictionary](data/README.md) for the voting rules and limits of reproduction.

To replace the derived CSVs, summary and plots with fresh outputs, run these commands in order.

~~~sh
python scripts/extract_workbook.py data/Second_Circuit_Round2_workbook.xlsx
python scripts/analyse_panel.py
python scripts/plot_panel.py
python scripts/verify.py
~~~

The plots use Liberation Sans where available. To specify a font directory, pass `--fonts` to the plotting script with the directory containing LiberationSans-Regular.ttf and LiberationSans-Bold.ttf. Otherwise the script can fall back to Helvetica. The [draw.io sources](diagrams/) and [screen assets](screens/) have separate editing notes.

## Build the thesis

The [LaTeX source](thesis/research.tex), BTH class, [bibliography](thesis/referencesPP.bib) and all figures are included. Use a full TeX Live installation with pdfLaTeX and BibTeX. The prebuilt figures let you compile without Python or Inkscape. Start at the repository root.

~~~sh
cd thesis
pdflatex -halt-on-error research.tex
bibtex research
pdflatex -halt-on-error research.tex
pdflatex -halt-on-error research.tex
pdflatex -halt-on-error research.tex
~~~

Open `thesis/research.pdf` to inspect the new build. The [research copy](Second_Circuit.pdf) at the root remains unchanged until replaced explicitly.

## Scope and provenance

This edition omits personal contact details, administrative submission records and private review correspondence. The [guide](thesis/appendices/Second_Circuit_Evaluator_Guide.pdf), [blank worksheet](thesis/appendices/Second_Circuit_Response_Response.pdf) and prompts for [Round 1](thesis/appendices/prompt1.tex) and [Round 2](thesis/appendices/prompt2.tex) document the review. The thesis describes the use of AI. AI assistance also supported the editing, reconstruction of diagrams, scripting and preparation of this repository. The original design project and raw chat transcripts are outside this release.

No repository-wide reuse licence has been granted. The BTH template, institutional mark and third-party material remain subject to their respective terms.
