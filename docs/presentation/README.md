# Presentation

The final spotlight talk: 8–10 min plus 2 min Q&A.

| File | What it is |
|---|---|
| `slides.md` | **The deck source. Edit this.** `## Title` starts a slide, `- ` lines are bullets, `![](path)` lines are figures. |
| `speaker-notes.md` | Per-slide talking points, timings, handoff plan and Q&A routing. Each `## Slide N` section is copied into the .pptx notes pane. |
| `slides.pptx` | Generated. Don't edit by hand, because it is overwritten on every render. |
| `figures/` | Presentation-only figures (ridge, model comparison), generated from `data/`. |

Most figures are referenced from `../md/figures/`, so the paper and the deck share one copy.

## Rebuilding

From the repository root:

```
python src/make_presentation_figures.py   # only needed if results in data/ change
python src/render_slides.py               # slides.md + speaker-notes.md -> slides.pptx
```

`render_slides.py` uses python-pptx, not Pandoc. Pandoc's built-in pptx writer shrank the figures and split slides that had both figures and bullets. The renderer instead tries text-beside-figure and figure-above-text layouts for each slide, and keeps whichever shows the figure largest while the text still fits.
