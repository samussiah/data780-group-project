# Presentation TODO

Open items to settle before the talk. Details for each slide are in [speaker-notes.md](speaker-notes.md).

## Everyone

- [ ] **Agree on the handoff plan.** Option A, recommended: Ryan 1–3, Spencer 4–9, Ryan 10–11, Jay 12–14. Option B: Spencer 1–9, Ryan 10–11, Jay 12–14. Both are described in `speaker-notes.md`.
- [ ] **Put your slides into your own words.** The rubric bars AI-written *Interpretation & Discussion* and *Conclusion* sections in the report. The conclusion slide and the notes draw on the team's text in `docs/md/08-*.md`, so each speaker should still revise their part before presenting.
- [ ] **Add last names.** The title slide and slide 15 list only "Ryan" and "Jay". Edit the `author:` line and the credits in `slides.md`, then re-render.
- [ ] **Rehearse against the clock.** The budget is 9:20 for 8–10 minutes, plus 2 minutes of Q&A.

## Ryan (ridge regression)

- [ ] **Be ready to explain the pooled NSE.** The per-fold NSE in `notebooks/06_ridge_regression.ipynb` is hugely negative (fold 3 is −3,659), because exponentiating log predictions blows up for a handful of basins (worst basin NSE ≈ −88,745). The per-basin **median of 0.12** is the number that compares with the other methods.
- [ ] **State the caveats.** λ is fixed at 1000, not tuned by block-wise CV, and there's no bias correction on the back-transform. Consider tuning λ before the talk if time allows.
- [ ] **Write up the ridge sections of the paper.** `docs/md/07-experiments-results-2-ridge-regression.md` and `08-interpretation-discussion-2-ridge-regression.md` are still placeholders. The new figures `figures/ridge-nse-by-region.png` and `figures/ridge-top-coefficients.png` can be reused there.

## Jay (LightGBM)

- [ ] **Reconcile the cluster-arm number.** The paper (`07-experiments-results-3-lightgbm.md`) says the best cluster model scored a median NSE of 0.200. The committed `data/results/lightgbm_scores.csv` gives **0.205** at k = 4 (0.196–0.205 across k = 3–8). The slide uses the CSV values, so update the paper or the CSV so they agree.

## Rebuilding the deck

After editing `slides.md` or `speaker-notes.md`:

```
python src/make_presentation_figures.py   # only if results in data/ change
python src/render_slides.py
```
