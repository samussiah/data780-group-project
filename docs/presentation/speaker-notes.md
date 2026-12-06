# Speaker notes: Predicting Streamflow at Ungauged Basins

The companion to [slides.md](slides.md). Each `## Slide N` section below is also copied into the PowerPoint notes pane when you run `python src/render_slides.py`, so presenter view shows the same notes.

**Format:** 8–10 min talk plus 2 min Q&A, and **every student must present**. The rubric gives 30% to *results and feature interpretation* and 20% to *delivery, timing and participation*, so the method slides stay short and the results slides get the time.

## Handoff plan

### Option A (recommended): balanced, three speakers each present twice or more

| Slides | Speaker | Time | Content |
|---|---|---|---|
| 1–3 | **Ryan** | 1:35 | Title, problem statement, data overview |
| 4–9 | **Spencer** | 3:45 | Preprocessing, cross-validation, k-means clustering, kNN and k-means donors |
| 10–11 | **Ryan** | 1:30 | Ridge regression |
| 12–14 | **Jay** | 2:30 | LightGBM, conclusion |
| 15 | all | (Q&A) | Questions routed by topic, see below |
| | | **≈ 9:20** | |

Why: Spencer's section is the longest because cross-validation underpins every result. Giving Ryan the opening evens out speaking time (about 3 / 3.75 / 2.5 minutes) and spreads participation, which is graded. Jay closes because LightGBM is the best model, so the conclusion follows directly from his results.

### Option B: one block per person (fewest handoffs)

Spencer 1–9 (≈ 5:20), Ryan 10–11 (≈ 1:30), Jay 12–14 (≈ 2:30). There are only two handoffs, but Spencer talks for over half the slot and Ryan for about 1.5 minutes.

### Handoff lines (Option A)

- **Ryan → Spencer (after slide 3):** "With ~1,200 basins and daily weather in hand, the hard part is evaluating honestly. Spencer will walk through how we prepared the data and kept the test fair."
- **Spencer → Ryan (after slide 9):** "Donor methods copy observed flow from other rivers, and neither version worked well. Ryan's ridge model takes a different route: it learns a mapping from weather and basin attributes to flow."
- **Ryan → Jay (after slide 11):** "Ridge gives us a linear baseline at 0.12. It can't model interactions like snowmelt or thresholds like zero flow. Jay tests whether non-linear trees can do better, and whether cluster ID helps them."

### Q&A routing

| Topic | Answers |
|---|---|
| Data, problem framing, why ungauged prediction matters | Ryan |
| Folds, buffer, leakage, why scores look low, kNN, k-means, clustering | Spencer |
| Ridge, coefficients, linear vs non-linear | Ryan |
| LightGBM, target transforms, rain lags, feature importance, future work | Jay |

> **Note on the rubric:** the course bars AI-written *Interpretation & Discussion* and *Conclusion* sections in the **report**. The conclusion slide and these notes draw on the team's own text in `docs/md/08-*.md`, but each speaker should put their slides into their own words before presenting.

---

## Slide 1: Title  ·  Ryan  ·  0:15

- Introduce the team and the one-line question: can we predict daily river flow where there is no gauge, and does grouping similar basins help?
- Name each person's part in one breath: "Spencer built the evaluation and donor methods, I did ridge regression, Jay did LightGBM."

## Slide 2: Problem statement  ·  Ryan  ·  0:45

- Most of the world's rivers are **ungauged**. Flood forecasting, drought allocation and infrastructure design still need flow estimates there.
- Hydrologists usually calibrate a physical model on each gauged river. For an ungauged one, they borrow from "donor" rivers that are nearby or look similar (regionalisation). This is known to be failure-prone.
- LSTMs trained on hundreds of basins are the current best (Kratzert et al., 2019), but they're expensive to train and hard to interpret.
- Our question: can **cheap, interpretable** models (kNN, ridge, gradient-boosted trees) get useful skill, and does **k-means clustering** of basins help, especially when training basins are scarce?
- The map shows the 667 US and 541 Australian gauges we used.
- **Likely Q:** *Why not just use an LSTM?* We wanted methods a water agency can run and explain. LSTMs are the benchmark we'd compare against next.

## Slide 3: Data overview  ·  Ryan  ·  0:35

- **Caravan v1.6** standardises dozens of national datasets into one format. We used **CAMELS (US)** and **CAMELS-AUS**. Great Britain was dropped after quality filtering, for scope.
- **Per day:** streamflow in mm/day, plus 16 ERA5-Land forcings (precipitation, temperature, PET, soil moisture layers, snow, radiation…).
- **Per basin:** 179 numeric static attributes from HydroATLAS (soil, land cover, terrain, climate), plus 7 low-cardinality class codes.
- The figure shows one Maine basin: a flashy daily hydrograph, a spring snowmelt peak, and a steep flow-duration curve. This is why flow is so skewed and why we transform the target.
- **Metrics:** NSE = 1 − (squared error ÷ variance of observed flow). 1 is perfect, 0 is no better than predicting the basin's own mean. KGE combines correlation, variability ratio and bias.
- **Key numbers:** 1,208 basins · 667 US · 541 AUS · 16 forcings · 179 attributes.

## Slide 4: Preprocessing  ·  Spencer  ·  0:40

- **Quality filter**, over the 1986-10 to 2014-09 window: at least 15 years with flow, at most 15% missing days, no negative flows.
- **Target:** log(q + 0.01) to tame the skew. LightGBM later switched to √q, covered on slide 13.
- **Weather windows:** trailing 7 / 30 / 90 / 365-day means of precipitation, PET and temperature, computed from forcing data back to 1981 so the first training day has a full window. These stand in for storage processes such as soil moisture, groundwater and snowpack. The figure shows how longer windows smooth the rain signal against log flow.
- **Leakage guards:**
  - Caravan's packaged climate indices are computed over all years, test years included, so we recomputed them on training years only.
  - We dropped latitude and longitude so models can't simply memorise location.
  - We excluded attributes derived from modelled discharge.
  - Scalers, PCA and k-means are refit inside each fold.
- **Likely Q:** *Why exclude lat/lon?* With a spatial holdout, coordinates let the model interpolate between neighbours, which is exactly the shortcut we're trying to measure honestly.

## Slide 5: Cross-validation: spatial blocks + buffer  ·  Spencer  ·  0:50

- **Left figure:** correlation of daily log-flow anomalies between gauge pairs against distance. It is about 0.9 within 25 km, about 0.5 at 250–400 km, and only near 0 beyond about 1,500 km. A random split would put near-duplicates of each test basin in training (Roberts et al., 2017).
- **Blocks:** complete-linkage clustering on great-circle distance with a 300 km cut gives 91 US blocks and 43 AUS blocks, a median of 6 basins per block. Blocks are dealt into **5 folds** of about 240 test basins each.
- **Buffer, right figure:** any training basin within 100 km of a test basin is dropped for that fold. That removes about 10% of training basins but closes the "gauge just across the block line" loophole.
- **Temporal split:** train on water years 1986–2003 and test on 2004–2014, with a one-year gap and a one-year forcing warm-up. Every score is for **unseen basins in unseen years**.
- **Tuning rule:** hyperparameters are chosen by leaving out one *block* of training basins at a time, never on test basins.
- **Key numbers:** 300 km blocks · 100 km buffer · 5 folds · 91 + 43 blocks.

## Slide 6: Why the strict design matters  ·  Spencer  ·  0:35

- This is the same naive method, copying the nearest gauge's flow, evaluated under three designs.
  - **Random basin folds:** median NSE **0.44**, with the nearest donor typically 29 km away.
  - **Blocks without a buffer:** 0.04.
  - **Blocks + buffer:** **−0.14**, with the nearest donor 162 km away.
- So most of the "skill" in a random split is simply **having a gauge nearby**. Our scores look low because they are honest. The real-world use case is an ungauged river with no close neighbour.
- **Likely Q:** *Aren't your numbers just bad?* They are low by design. The same method gets 0.44 under random folds. Our comparison between methods is fair because every method uses identical folds.

## Slide 7: k-means clustering of basins  ·  Spencer  ·  0:30

- Inputs: static attributes, standardised, then PCA. Two variants were used: the first 10 components, and enough components to explain 90% of variance. Everything is fit on training basins only, per fold.
- **Top figure:** inertia and silhouette for k = 2–12. There is no sharp elbow, and silhouette peaks around k = 4–6 at only about 0.29, so the basins don't form crisp natural groups.
- **Bottom figure, cluster profiles at k = 4:** clusters do separate meaningfully, for example a snowy, steep, high-elevation US cluster (c3) and an all-Australian cluster (c2). A lot of the split is **region and climate**.
- Cluster ID then feeds into two experiments: k-means **donors** (slide 9) and a LightGBM **feature** (slide 12).

## Slide 8: k-nearest-neighbour donors  ·  Spencer  ·  0:40

- This is the classic regionalisation baseline (Oudin et al., 2008). A test basin's daily flow is the average of its k nearest same-region training basins' **observed** flow over the test years.
- Three definitions of "near":
  - spatial, at least 100 km away because of the buffer;
  - Euclidean distance on 13 curated attributes;
  - Euclidean distance on the first 10 PCA components of all 179.
- Grid: k ∈ {1, 3, 5, 10, 20} × uniform or inverse-distance weights.
- **Result:** the best is spatial with k = 20 and inverse weights, at median NSE **0.058**, barely better than the mean. Curated attributes are worst (−0.12). The US does better than Australia, where median NSE is negative.
- Larger k helps: averaging many donors smooths out individual mismatches. Inverse weighting beats uniform.
- **Interpretation:** physically similar does not mean hydrologically similar (Oudin et al., 2010).
- **Likely Q:** *Is it fair to compare donor methods with models?* Donor methods use donors' **concurrent** test-year flow, which the learned models never see. If anything, that favours donors.

## Slide 9: k-means donors vs kNN donors  ·  Spencer  ·  0:30  →  hand off to Ryan

- Same transfer rule, a different donor group: **every same-region training basin in the test basin's cluster**. If a cluster has no same-region donors, fall back to the next-nearest cluster.
- Swept n_clusters ∈ {3, 4, 6, 8, 10, 20, 40, 60, 80}. At 80 clusters, the median donor count is about 15, comparable to kNN with k = 20.
- **Result:** k-means donors are worse than matched kNN on **60–82% of basins** for every setting. The best median NSE is 0.018. More clusters means smaller, more similar pools, which helps up to a point.
- **Why:** kNN's donor pool is **centred on the test basin**. A cluster is a fixed partition, so a basin near a cluster boundary is closer to basins in the *next* cluster than to its own centroid.
- **Takeaway for the core question:** cluster membership alone does not pick better donors.
- **Handoff:** *"Donor methods copy observed flow from other rivers, and neither version worked well. Ryan's ridge model takes a different route…"*

## Slide 10: Ridge regression: a linear baseline  ·  Ryan  ·  0:45

- **Why ridge:** it is the simplest supervised model on the same inputs as LightGBM. It is a linear baseline, so if trees can't beat it, that is a finding in itself.
- **Setup:**
  - Daily rows: forcings, 7/30/90/365-day windows, day-of-year sine and cosine, and static attributes with categorical codes one-hot encoded. The target is log(q + 0.01).
  - Median imputation and standardisation are fit per fold on training basins and years.
  - 300,000 training rows are sampled per fold, and λ is fixed at 1000.
  - Predictions are exponentiated back to mm/day.
- **Result:** median per-basin NSE **0.12** (US 0.10, AUS 0.12), about **2× the best donor method**. About 21% of basins are still below 0.
- Unlike the donor methods, Australia does as well as the US. A model that learns from weather doesn't depend on having a similar donor nearby.
- **Be ready for:** *the pooled per-fold NSE is hugely negative in the notebook (e.g. −3,659 in fold 3).* Exponentiating log predictions blows up for a handful of basins, with one basin at NSE ≈ −88,000. Median per-basin NSE is the metric every method reports, and it's robust to those outliers.
- **Caveats to state:** λ was fixed, not tuned by block-wise CV yet, and there was no bias correction on the back-transform.

## Slide 11: Ridge: what drives the prediction  ·  Ryan  ·  0:45  →  hand off to Jay

- Bars show the mean standardised coefficient across the 5 folds, which is the change in predicted log flow per one standard deviation of the feature.
- **Deep soil water (layer 3, 28–100 cm)** dominates. Wetter subsoil means more baseflow, which is physically sensible. **LightGBM also ranks it #1** (slide 13), so two very different models agree.
- Next come snow fraction, 365-day and 7-day rainfall, and the precipitation climatology (pre_mm_*).
- Some signs look odd: **p_mean_train is negative while p_mean_365d is positive**. Those features are highly correlated, so ridge splits the effect between them. Coefficients show association **within this model**, not causal effects.
- **Limits:** a linear model can't represent temperature × snowpack (snowmelt) or "no flow below a threshold". Where ridge fails, non-linearity should help.
- **Handoff:** *"Ridge gives us a linear baseline at 0.12… Jay tests whether non-linear trees can do better, and whether cluster ID helps them."*

## Slide 12: LightGBM: does cluster ID help?  ·  Jay  ·  0:50

- LightGBM is gradient-boosted decision trees. It handles non-linearity and interactions, is fast on millions of rows, and gives feature importances.
- **Three arms**, all with the same weather features:
  1. **weather only**;
  2. **+ k-means cluster ID**, with k ∈ {3, 4, 6, 8} and clustering refit per fold;
  3. **+ all static attributes**: 179 numeric attributes plus 7 categorical codes.
- First trained on small 20% subsamples of training basins, 5 draws per fold, to test the "scarce data" hypothesis. Then trained on the full training set.
- **Result, full training set:** static **0.213**, weather 0.209, cluster 0.196–0.205 across k = 3–8, best at k = 4. **Cluster ID gave no gain** and slightly hurt in some settings. The lower panel shows cluster minus static per basin, centred near 0.
- Interpretation: cluster ID is a compressed version of the attributes, so it adds no new information, and trees can already split on the raw attributes.

## Slide 13: LightGBM: target and feature changes  ·  Jay  ·  0:50

- Left figure: median NSE for each variant and arm, with the best arm's value labelled. Variant A was the log target. We tried four changes, each holding everything else fixed (k = 4 for the cluster arm):
  - **B, √q target:** log compresses floods, while √ keeps their weight. NSE **0.21 → 0.30**. No smearing correction is needed.
  - **C, √q + basin weights** 1/(sd + 0.1)²: mimics the NSE* loss used for LSTMs. It **hurt**, giving 0.25–0.27.
  - **D, C + rain lags:** 0.30–0.32.
  - **E, √q + 1/2/3-day rain lags + 3-day mean:** **0.34–0.36**, the best. The longer windows had smoothed away the rain-to-peak timing.
- **Best overall:** variant E with the cluster arm, at median NSE **0.358**. All three arms of E exceed 0.33, so the gain comes from the target and the lags, not from clustering.
- **Feature importance, right figure, weather-only E:** **deep soil water (layer 3)** is #1, then the 365-, 7-, 30- and 90-day rain windows, the new 3-day rain mean, and 365-day temperature. That matches the physics: storage plus recent rain.
- **Likely Q:** *0.36 still seems low?* It means the model explains 36% more variance than predicting each unseen basin's mean, under a strict spatial and temporal holdout with no nearby gauges. Published LSTMs on random or regional splits report much higher scores, but those splits aren't comparable to ours.

## Slide 14: Conclusion  ·  Jay  ·  0:50

- **Ranking**, best median NSE on the same folds: LightGBM E **0.36** > LightGBM A 0.21 > Ridge 0.12 > kNN donors 0.06 > k-means donors 0.02.
- **Clustering did not help.** As a donor pool it was worse than kNN, and as a LightGBM feature it added nothing over weather alone. Our hypothesis that clusters help when basins are scarce was not supported.
- **What did help:** a target transform that respects floods, short rain lags, and basin storage (soil water).
- **For water managers:** a light, interpretable model gives some skill at ungauged sites, but it is not yet reliable enough to replace gauges. Many basins remain below NSE 0, especially in arid Australia, so treat these estimates with caution.
- **Evaluation lesson:** random splits would have reported nearest-gauge NSE 0.44 instead of −0.14. How you validate matters as much as the model.
- **Future work:**
  - more regions and basins in training (Caravan has thousands);
  - neighbour-flow features from training-period donors;
  - block-wise tuning of λ and LightGBM hyperparameters;
  - an LSTM benchmark on the same folds.
- *(Rubric reminder: deliver this in your own words.)*

## Slide 15: Questions  ·  all  ·  2:00

- Use the Q&A routing table above. If a question spans topics, the person who was asked answers first and the owner of the topic adds detail.
- Have the repository open in a tab in case someone asks to see the folds or the code.
