# Second Circuit mockup

The [evaluator guide](../thesis/appendices/Second_Circuit_Evaluator_Guide.pdf) contains the 14 images below. The PNG files preserve the pixels shown to reviewers. Open a row’s SVG for a vector conversion of the corresponding artwork.

| Case | Screen | Original guide image | Vector paths |
|---|---|---|---|
| A | Introduction | [A01](guide_images/A01.png) | [A01.svg](guide_vectors/A01.svg) |
| A | Device selection | [A02](guide_images/A02.png) | [A02.svg](guide_vectors/A02.svg) |
| A | Condition questions | [A03](guide_images/A03.png) | [A03.svg](guide_vectors/A03.svg) |
| A | Pathway comparison | [A04](guide_images/A04.png) | [A04.svg](guide_vectors/A04.svg) |
| A | Suggested next step | [A05](guide_images/A05.png) | [A05.svg](guide_vectors/A05.svg) |
| A | Decision details | [A06](guide_images/A06.png) | [A06.svg](guide_vectors/A06.svg) |
| A | Environmental context | [A07](guide_images/A07.png) | [A07.svg](guide_vectors/A07.svg) |
| A | Fictional service | [A08](guide_images/A08.png) | [A08.svg](guide_vectors/A08.svg) |
| A | Main summary | [A09](guide_images/A09.png) | [A09.svg](guide_vectors/A09.svg) |
| B | Unknown safety: outcome | [B01](guide_images/B01.png) | [B01.svg](guide_vectors/B01.svg) |
| B | Unknown safety: decision details | [B02](guide_images/B02.png) | [B02.svg](guide_vectors/B02.svg) |
| C | Reported concern: outcome | [C01](guide_images/C01.png) | [C01.svg](guide_vectors/C01.svg) |
| C | Reported concern: decision details | [C02](guide_images/C02.png) | [C02.svg](guide_vectors/C02.svg) |
| C | Reported concern: summary | [C03](guide_images/C03.png) | [C03.svg](guide_vectors/C03.svg) |

The [seven thesis illustrations](../thesis/figures/) use the original thesis frame sizes, which can differ from the guide. The last frame describes the researcher's rule. The [SVG sources](thesis_vectors/) contain outlines, including glyphs, and can be edited in Inkscape. Use a copy when editing. These conversions cannot recover the native Figma components, prototype links or version history.

[Coordinates](coordinates.csv) record the historical PDF filename and bounds on the source board in points, along with guide pages and SHA-256 values of decoded RGB pixels. The board is excluded because its original PDF crops contained out-of-frame artwork. The print PDFs were exported with Poppler's pdftocairo PDF output, restricted to each visible page. Redundant page groups were removed after checking the rendering. The SVGs were exported separately with pdftocairo. Some SVG-to-PDF converters lose the masks in these files. Use the supplied frame PDFs when compiling the thesis.

Run `python scripts/verify.py` from the repository root to compare the PNGs against the guide and check the seven PDF frames.
