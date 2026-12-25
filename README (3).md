# Editable thesis diagrams

Open the **.drawio** documents in diagrams.net or draw.io Desktop. Each is a single uncompressed mxGraph page with editable text, shapes and connectors. The PDF files are for LaTeX. The SVG files provide a second vector editing format.

| File stem | Thesis label | Source of content | PDF size |
| --- | --- | --- | --- |
| architecture | fig:architecture-alternatives | Supplied diagram.webp and the architectural comparison in the thesis. D1 has a shared DecisionRecord. D0 delegates each derivation to its component. | 150 × 98.7 mm |
| correction | fig:decision-invalidation | Supplied UML.webp and the proposed correction scenario. The diagram retains the 14 messages, self-calls, two branches and obsolete-revision guard. | 150 × 157.2 mm |
| study_flow | fig:flow | The synthetic panel report, study instruments, Round 2 workbook and the six stages of the supplied thesis flow. | 150 × 71.1 mm |

These are AI-assisted reconstructions of the supplied material. Python wrote native draw.io XML, read that geometry into SVG and invoked Inkscape for the PDFs. The files document the drawing process and the content used. No original editable diagram project or evidence of manual authorship was available. The draw.io application was not run during export.

## Editing and reproduction

1. Edit the .drawio file in diagrams.net. Double-click labels to edit wording. Some labels are separate from lines or frames to keep the printed text clear. Select them with the adjacent shapes when moving a whole block. The boxes above and below the sequence are separate objects.
2. For ordinary editing, use the editor's PDF or SVG export and preserve the page aspect ratio. Check the two alternative guards and the small step labels. Font substitutions or alternative routing may change spacing.
3. To reproduce the supplied print files from the original .drawio documents, run the commands below from this directory. The first command processes all three drawings. The second shows how to export one drawing.

~~~sh
python3 render_drawio.py
python3 render_drawio.py correction.drawio
~~~

Python 3.9 or later and the Inkscape command-line executable are required. The local build used Python 3.12.16 and Inkscape 1.4. Set INKSCAPE to the executable path if it is outside the search path. The drawings request Arial with Liberation Sans as a compatible substitute. The PDFs embed Liberation Sans. Fonts and versions can affect text metrics and PDF metadata.

The exporter supports the simple shapes, plain text, ports and manual polylines in these specific files. Complex stencils, compressed XML, rich text, automatic routing and groups require export from diagrams.net. For the supplied files the exporter reads the saved XML directly. It does not need the original images.

To recreate all three original XML files, run the following command **in a separate copy**. It overwrites all three .drawio files and restores the baseline wording and layout.

~~~sh
python3 make_diagrams.py
~~~

## Checks and evidence

~~~sh
python3 check_diagrams.py
python3 check_diagrams.py --workbook "/path/to/Second_Circuit_Round2_workbook.xlsx"
~~~

The first check requires PyMuPDF. The optional workbook check also needs openpyxl. The tested versions were 1.26.6 and 3.1.5 respectively. Use the actual path and filename of the study workbook.

The checks compare the XML and SVG labels, compare extracted PDF words against the source, test page dimensions and font embedding, check for raster images, inspect connector endpoints and count the 14 messages. Rendered PDF pages were also visually reviewed. The custom exporter and checks do not test the diagrams.net interface.

The study flow is a description of a procedure. Its wording and layout are in the study_flow function of make_diagrams.py. The optional workbook check reads the Run log, Candidate issues, Round 2 matrix and Results worksheets. It checks 18 first-round outputs, the three excluded Qwen outputs, 15 retained outputs, five second-round reviewers, 21 candidates, 105 decisions, severity coding and 17 issues with at least three confirmations. The earlier threshold of four out of six and the timing of the change come from the panel report's deviation paragraph. The report and instruments supply the 14 snapshots, guide 1.0, mockup v3 and worksheet 1.1. The workbook alone cannot establish the history of the protocol.
