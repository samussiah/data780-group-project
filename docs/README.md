# Writing the paper

The paper is written in Markdown, one file per section, under `docs/md/`. A script converts each file to a LaTeX fragment in `docs/tex/`, and `docs/tex/main.tex` stitches those fragments together using the NeurIPS 2018 template.

```
docs/
├── md/                  ← edit these: one .md file per section
│   └── figures/         ← images referenced by the .md files
├── tex/
│   ├── main.tex         ← edit by hand: title, authors, section order
│   ├── references.bib   ← edit by hand: bibliography
│   ├── nips_2018.sty    ← template style (don't edit)
│   ├── <section>.tex    ← generated from md/, so don't edit
│   └── figures/         ← generated (copied from md/figures/)
├── publications/        ← PDFs of cited papers
└── tex.zip              ← generated upload for Overleaf (git-ignored)
```

**Rule of thumb:** edit `md/*.md`, `tex/main.tex` and `tex/references.bib`. Everything else in `tex/` is overwritten by the converter.

## Converting Markdown to LaTeX

You need [Pandoc](https://pandoc.org/installing.html) on your `PATH` (on Windows: `winget install JohnMacFarlane.Pandoc`). From the repository root, run:

```
python src/convert_markdown_to_tex.py
```

This does three things:

1. It converts every `docs/md/**/*.md` to `docs/tex/<same name>.tex`, overwriting any existing file.
2. It copies `docs/md/figures/` to `docs/tex/figures/`.
3. It zips `docs/tex/` into `docs/tex.zip`.

To build the PDF, upload `tex.zip` to Overleaf as a new project, or replace the files in your existing project, and compile `main.tex`. Commit both the `.md` sources and the regenerated `.tex` files.

## Adding a section

1. **Create `docs/md/<section-name>.md`.** Use a short, lowercase, hyphenated name, such as `cross-validation.md`. Start the file with a level-one heading:

   ```markdown
   # Cross-Validation

   Body text...

   ## A subsection
   ```

   `#` becomes `\section{...}`, `##` becomes `\subsection{...}`, and so on. Pandoc also adds `\label{cross-validation}` (taken from the heading text), so you can refer to the section elsewhere with `\ref{cross-validation}`.

2. **Run the converter.** It writes `docs/tex/<section-name>.tex`.

3. **Add the section to `docs/tex/main.tex`.** Place an `\input` line where the section belongs. Use the file name without `.tex`:

   ```latex
   \input{introduction}
   \input{related-work}
   \input{methods}
   \input{cross-validation}   % new
   \input{preliminary-results}
   ```

   A section that isn't `\input` in `main.tex` won't appear in the PDF, even though it has been converted.

## Citing publications

References live in `docs/tex/references.bib`, which is maintained by hand. It is not generated.

1. **Save the PDF** to `docs/publications/` as `YYYY-firstauthor-short-title.pdf`, for example `2019-kratzert-toward-improved-predictions-in-ungauged-basins.pdf`.

2. **Add a BibTeX entry** to `references.bib`. Use the key format `firstauthorYYYY` (lowercase), adding `a`/`b` if the key already exists. Copy the entry from the publisher's "Cite" link, or paste the DOI into [doi2bib.org](https://www.doi2bib.org), rather than typing it from memory:

   ```bibtex
   @article{zhang2026,
     author  = {Zhang, Zhi and Xiao, Yusha and ...},
     title   = {Comparative assessment of machine learning models for daily streamflow prediction in a subtropical monsoon watershed},
     journal = {Scientific Reports},
     year    = {2026},
     volume  = {16},
     pages   = {7341},
     doi     = {10.1038/s41598-026-38969-8},
   }
   ```

3. **Cite the paper in Markdown** using Pandoc's citation syntax. The converter runs with `--natbib`, so:

   | Markdown | LaTeX | Renders as |
   | --- | --- | --- |
   | `[@kratzert2019]` | `\citep{kratzert2019}` | (Kratzert et al., 2019) |
   | `@kratzert2019` | `\citet{kratzert2019}` | Kratzert et al. (2019) |
   | `[@oudin2008; @kratzert2019]` | `\citep{oudin2008, kratzert2019}` | (Oudin et al., 2008; Kratzert et al., 2019) |

   Don't type citations as plain text, as in "(Kratzert et al., 2019)". They won't link to the bibliography or appear in the reference list.

## Adding figures

1. **Put the image in `docs/md/figures/`.** Use PNG (at least 200 dpi) or PDF. Avoid SVG: `pdflatex` can't include it without extra packages.

2. **Reference it in Markdown** with a caption, a label and a width:

   ```markdown
   ![Median NSE by number of donors, k.](figures/knn-nse-by-k.png){#fig:knn-nse-by-k width=100%}
   ```

   - The text in `[...]` becomes the caption.
   - `#fig:knn-nse-by-k` becomes `\label{fig:knn-nse-by-k}`. Use the file name as the label.
   - `width=` accepts percentages of the text width.
   - The path stays relative to `docs/md/`, so the image also shows in a Markdown preview.

3. **Refer to it in the text** with raw LaTeX, which Pandoc passes through unchanged:

   ```markdown
   Skill peaks at k = 5 (Figure \ref{fig:knn-nse-by-k}).
   ```

4. **Run the converter.** It copies the image to `docs/tex/figures/`. `main.tex` loads the `float` package with `[H]` placement, so each figure stays where it appears in the text.

### Figures made in notebooks

Don't export notebook plots by hand. End the plotting cell with `save_figure(...)` from `src/figures.py` instead of `plt.show()`:

```python
from figures import save_figure        # already imported in notebooks 01–05 and 07
save_figure("04-knn-median-score-by-k")
```

This writes `docs/md/figures/04-knn-median-score-by-k.png` at 300 dpi, then displays the figure as usual. Re-running the notebook replaces the file, so the paper always shows the current result. To refresh every figure at once, run `python src/run_notebooks.py` and then the converter.

A cell can show a figure without calling `plt.show()`, because Jupyter draws any open figure at the end of the cell. Those figures still need a `save_figure(...)` call, or they won't reach the paper.

**Naming is how the paper links back to the code.** A figure name must start with the two-digit number of the notebook that makes it, followed by lowercase words joined by hyphens. `save_figure` rejects any other name. Use the same name as the label:

```markdown
![Median skill falls as donors are added.](figures/04-knn-median-score-by-k.png){#fig:04-knn-median-score-by-k width=100%}
```

To find the code behind any figure in the paper, search the notebooks for its name. The PNG also records the source notebook and git commit in its metadata. `-dirty` after the commit means the notebook had uncommitted changes when it ran.

```python
from PIL import Image
Image.open("docs/md/figures/04-knn-median-score-by-k.png").text
# {'Title': '04-knn-median-score-by-k', 'Source': 'notebooks/04_knn_donors.ipynb', 'Commit': 'ef4dc8b', ...}
```

Figures without a number prefix, such as `basin-map.png` or `fold-buffer-schematic.png`, were made outside the notebooks. `fold-buffer-schematic.png` is rendered from the `.svg` beside it, so edit the SVG and re-export the PNG if it needs changing.
