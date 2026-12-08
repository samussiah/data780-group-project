# Methods

The dataset will be derived from the Caravan v1.6 CSV release, specifically looking at US basins (camels), Great Britain basins (camelsgb), and Australia basins (camelsaus), totaling 1760 basins. Measurements for all basins will be daily from 1981–2014. Basins will be kept for analysis based on overall quality and completeness.

Basins are kept in accordance with the following criteria:

- At least 15 years with flow
- At most 15% missing days
- No negative flows

The window checked is 1986-10-01 to 2014-09-30, the span whose flow can become a training or test target. Great Britain basins have been excluded from use, with the final selected basin count as 1208 (667 US and 541 Australian).

Static attributes for the kept basins will represent the physical and environmental characteristics of each basin. These attributes will be standardized prior to clustering and model development, with all preprocessing parameters estimated exclusively from the training catchments within each validation fold.

To prevent information leakage, catchment attributes derived directly from observed streamflow or other discharge-related measurements will be excluded from the predictor set. The remaining static catchment attributes will be examined for missing values, inconsistencies, and potential redundancy before model development.

Meteorological predictors will be constructed using fixed time intervals of 7, 30, 90, and 365 days. These intervals will capture short-term and longer-term hydrological and climatic conditions that may influence streamflow behavior, all of which will be applied consistently across all models.

The target variable, daily streamflow, will be log-transformed to reduce the influence of highly skewed flow distributions and improve model stability. Predictions will subsequently be evaluated in both transformed and original flow spaces to assess the implications of the transformation and back-transformation procedure.

Prior to model fitting, basins will be split into training and test sets. All preprocessing operations, including feature scaling and any dimensionality reduction, will be fitted independently within each training fold. This procedure will ensure that information from held-out catchments does not influence model development.

The dataset used for the models includes one row per basin and day from 1986-10-01 to 2014-09-30, labeled train, gap or test. Each row holds streamflow (mm/day), `log_streamflow` $= \log(q + 0.01)$, the 16 ERA5-Land forcing variables for that day, trailing means over 7, 30, 90 and 365 days of precipitation, potential evaporation and temperature (computed from forcing back to 1981, so the first training day has a full window), and day of year as sine and cosine. The windows use weather only, never flow.

The scope of this analysis will involve the usage of several machine learning methods, both supervised and unsupervised. Ridge regression will serve as a baseline supervised method, and it will be run on lagged weather measurements and accuracy of nearest-gauge transfer. Every model is scored on basins it has never seen, in years it has never seen, and no test basin has a training basin within 100 km.

After establishing a baseline ridge regression model, k-means clustering will be applied to the static catchment attributes to identify groups of physically similar river basins. Catchments will be classified into groups based on their similarity across the selected standardized attributes. The number of clusters (k) will be evaluated across three to four candidate values. This will allow the study to examine whether the granularity of catchment groupings influences predictive performance. Once clustering is done, each catchment will be assigned a cluster identifier. This identifier will subsequently serve as an alternative representation of catchment characteristics in the supervised methods.

An important consideration is that cluster membership is derived directly from the underlying catchment attributes. Consequently, cluster identifiers do not introduce additional information beyond the original attributes. Instead, they provide a potentially more parsimonious representation of catchment similarity that may improve predictive performance when the available training sample is small. The hydrological coherence of the resulting clusters will also be examined to determine whether catchments grouped together based on physical characteristics demonstrate meaningful similarities in their observed streamflow behavior.

Light Gradient Boosting Machine (LightGBM) will serve as the primary supervised learning method for streamflow prediction. LightGBM is a gradient-boosted decision tree framework that can accommodate nonlinear relationships and interactions between meteorological and catchment characteristics. For this model, three different configurations will be compared to determine best performance:

- weather: The model will use meteorological forcing variables without static catchment attributes or cluster identifiers.
- cluster: The model will incorporate meteorological forcing variables and the corresponding unsupervised cluster identifier derived from the k-means clustering model.
- static: The model will incorporate meteorological forcing variables and the complete set of selected static catchment attributes prior to log transformation. This includes 179 numeric attributes plus 7 low-cardinality class codes as categorical features.

## Adjustments to Methods

In addition to running the initial LightGBM runs using log-transformed daily streamflow as the target variable, different transformations to the target variable were explored:

- Square-root target. The model predicts $\sqrt{q}$ and the prediction is squared (clipped at zero) to give flow. A square root compresses high flows far less than a log, so floods carry more weight in training. It also needs no smearing correction because it is back-transformed directly.
- Basin weights. Each basin's rows are weighted by $1/(\mathrm{sd} + 0.1)^2$, where sd is the standard deviation of that basin's $\sqrt{q}$ over the training period. This mimics the basin-normalized NSE\* loss used for deep-learning models, so wet, high-variance basins no longer dominate and dry basins count properly.
- Rain lags. Four extra features: rain on each of the previous three days and the 3-day mean. The windowed means of 7 days and longer smooth away the short-term rain-to-flow link that sets the timing and size of a peak.

These different transformations were explored as a response to the NSE metric scores from the initial LightGBM model configurations. The attributes themselves were also adjusted; in addition to the three configurations tried in the initial run, precipitation lags of roughly 1–3 days were also added, and each basin was weighted by the inverse of its flow variance. This weight approximates the NSE loss metric used to measure performance. These weights, $1/(\mathrm{sd} + 0.1)^2$, will also ensure that large rivers do not dominate within the model. The precipitation lags were computed from the complete daily precipitation record of each basin before sampling: precipitation 1, 2 and 3 days earlier, and the trailing 3-day mean. Computing them before sampling matters because lags need consecutive days. They use only weather up to and including the day being predicted (no future information). This is added to complement the existing attributes measuring the average trailing weather windows across 7, 30, 90, and 365 days, which are present in all models. The addition of smaller lag windows along with the 3-day mean will ideally lead to a more balanced approach, which may improve performance.

Four different configurations were created to implement these adjustments, and were compared to the original configurations from before:

- A, `log_streamflow`
- B, $\sqrt{\mathrm{streamflow}}$
- C, $\sqrt{\mathrm{streamflow}}$ + weights
- D, $\sqrt{\mathrm{streamflow}}$ + weights + lags
- E, $\sqrt{\mathrm{streamflow}}$ + lags
