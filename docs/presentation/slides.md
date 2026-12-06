---
title: Predicting Streamflow at Ungauged Basins
subtitle: Does clustering basins help? kNN, k-means, Ridge and LightGBM on Caravan
author: Spencer Childress · Ryan · Jay
date: DATA 780 · Final spotlight presentation
---

<!--
Source of truth for the deck. Render with:  python src/render_slides.py
Format: "## Title" starts a slide; "- " lines are bullets; "![](path)" lines are figures.
Speaker notes live in speaker-notes.md and are copied into the .pptx notes pane.
-->

## Problem statement

- Most river basins have **no stream gauge**, but managers need flow estimates for flood and drought planning
- Standard practice borrows flow from **nearby or similar "donor" basins**, which is often unreliable
- Deep learning (LSTMs) is more accurate but **costly and opaque**
- **Our question:** can simple, interpretable models predict flow, and does **k-means clustering** of basins help?

![](../md/figures/02-gauge-locations.png)

## Data overview

- **Caravan v1.6**: US (CAMELS) and Australia (CAMELS-AUS)
- **1,208 basins**: 667 US, 541 AUS
- **Daily** streamflow (mm/day), 1986–2014
- **16 ERA5-Land weather forcings** per day
- **179 static attributes**: soil, land cover, terrain, climate
- Scored with **NSE** and **KGE** (1 = perfect, 0 = predicts the mean)

![](../md/figures/02-example-basin.png)

## Preprocessing

- **Quality filter:** ≥ 15 years of flow, ≤ 15% missing days, no negative flows; Great Britain excluded
- **Target:** log(q + 0.01), later √q
- **Weather windows:** trailing 7 / 30 / 90 / 365-day means of rain, PET and temperature
- **Leakage guards:** climate indices recomputed on training years only; no lat/lon; scalers, PCA and k-means fit inside each fold

![](../md/figures/01-example-basin-windows.png)

## Cross-validation: spatial blocks + buffer

- Flow correlation is **r ≈ 0.9 within 25 km**, so a random split would leak information from neighbouring basins
- **300 km spatial blocks** in **5 folds**, plus a **100 km buffer** around test basins
- **Temporal split:** train 1986–2003, one-year gap, test 2004–2014

![](../md/figures/01-flow-correlation-vs-distance.png)
![](../md/figures/fold-buffer-schematic.png)

## Why the strict design matters

- Same nearest-gauge method under three designs
- **Random folds:** median NSE 0.44
- **Blocks + buffer:** median NSE −0.14
- Most of the apparent skill comes from **having a gauge within ~30 km**
- Every result that follows is scored on **unseen basins in unseen years**

![](../md/figures/04-nearest-gauge-by-design.png)

## k-means clustering of basins

- Standardised static attributes → PCA → k-means, **fit on each fold's training basins only**
- Cluster ID is used two ways: as a **donor pool** and as a **LightGBM feature**

![](../md/figures/03-kmeans-elbow-silhouette.png)
![](../md/figures/03-cluster-profiles.png)

## k-nearest-neighbour donors

- Predict flow as the **average of the k nearest training basins' flow**
- Distance spaces: **spatial**, **PCA (10 components)**, **13 curated attributes**
- k ∈ {1, 3, 5, 10, 20}; uniform vs inverse-distance weights
- Best: **spatial, k = 20, inverse**, median NSE **0.058**
- Curated attributes do worst (NSE −0.12)

![](../md/figures/04-knn-median-score-by-k.png)

## k-means donors vs kNN donors

- Donors are **all training basins in the test basin's cluster**
- Swept 3–80 clusters and matched donor counts to kNN
- **Worse than kNN on 60–82% of basins**; best median NSE 0.018
- The cluster isn't centred on the test basin, so basins near a cluster's edge get dissimilar donors

![](../md/figures/05-kmeans-donors-by-n-clusters.png)

## Ridge regression: a linear baseline

- Same daily table as LightGBM: weather windows + static attributes → log flow
- Standardised per fold; 300k sampled training rows per fold
- **Median basin NSE 0.12** (US 0.10, AUS 0.12)
- Double the best donor method, but many basins still fall below 0

![](figures/ridge-nse-by-region.png)

## Ridge: what drives the prediction

- **Deep soil moisture (28–100 cm)** is the strongest predictor
- Snow fraction and long-window rainfall follow
- Opposite signs on correlated rain features reflect collinearity: **coefficients are not causal**
- A linear model can't capture snowmelt or zero-flow thresholds

![](figures/ridge-top-coefficients.png)

## LightGBM: does cluster ID help?

- Gradient-boosted trees on daily weather + basin information
- Three arms: **weather only**, **+ cluster ID** (k = 3–8), **+ static attributes**
- Median NSE: static **0.213**, weather 0.209, cluster 0.196–0.205
- **Cluster ID adds nothing** beyond weather alone

![](../md/figures/07-lightgbm-scores-by-arm.png)

## LightGBM: target and feature changes

- **√q target** weights floods more: NSE 0.21 → 0.30
- **+ 1–3 day rain lags** capture peak timing: **0.36** (variant E)
- Basin weights hurt; deep soil moisture and rain windows dominate importance

![](figures/lightgbm-variants.png)
![](../md/figures/08-lightgbm-e-variant-important-features.png)

## Conclusion

- **Learned models beat donors:** LightGBM E 0.36 > Ridge 0.12 > kNN 0.06
- **Clustering did not help**, either as a donor pool or as a feature
- **Honest CV matters:** random folds would lift nearest-gauge NSE from −0.14 to 0.44
- **Next:** more regions and basins, neighbour features, tuning λ, comparison to an LSTM

![](figures/model-comparison.png)

## Thank you: questions?

- Code and paper: `github.com/samussiah/data780-group-project`
- **Ryan:** problem, data, ridge regression
- **Spencer:** preprocessing, cross-validation, k-means, kNN and k-means donors
- **Jay:** LightGBM and conclusion
