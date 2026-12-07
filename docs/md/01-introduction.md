# Introduction

Accurate streamflow estimation in ungauged water basins is a valuable resource for water managers around the world for flood and drought preparedness. This paper focuses on efforts to predict water flow in ungauged water basins with models built on gauged water basins. The inputs to the models include land, soil and climate attributes of water basins in the Caravan v1.6 US (CAMELS) and Australian (CAMELS-AUS) datasets. An inexpensive, interpretable method that can be easily deployed where we have confidence in its predictive power is therefore a useful tool, and understanding where different approaches fails furthers understanding of hydrologic processes.

Today, hydrologists tune a physical model for each water basin with historical measured water flow. For rivers without sensor data, they borrow information from nearby, similar "donor" rivers, which has proven to be imprecise and prone to failure. Deep learning models trained on hundreds of rivers now do better [@kratzert2019], but they're computationally intensive and lack interpretability.

Our approach tests whether the assumption underlying standard practice, that similar rivers behave alike [@oudin2008], improves with supervised and unsupervised water basin clustering and predictive models accounting for spatial proximity, weather patterns, and ecological attributes. We compare models with minimal inputs, a basin's k-means cluster, and its full attributes to identify the most accurate approach. Additionally, we evaluate the most predictive characteristics, including whether k-means clustering is an informative input, with the following methods:
 
- k-nearest neighbors
- ridge regression
- LightGBM

To assess the predictive accuracy of each approach, we employ the following metrics:

- Nash-Sutcliffe Efficiency [@nash1970], a measure of how well a model's predictions match observed data

$$
\mathrm{NSE} = 1 - \frac{\sum_{t} \left(Q_{\mathrm{obs},t} - Q_{\mathrm{pred},t}\right)^2}{\sum_{t} \left(Q_{\mathrm{obs},t} - \bar{Q}_{\mathrm{obs}}\right)^2}
$$

- Kling-Gupta Efficiency [@gupta2009], a alternative measure of predictive accuracy that aggregates timing, variability, and overall bias

$$
\mathrm{KGE} = 1 - \sqrt{(r - 1)^2 + (\alpha - 1)^2 + (\beta - 1)^2}
$$

As a foundation for each model, we apply a set of cross-validation strategies [@roberts2017] to avoid spatial autocorrelation and prevent leakage:

- 300km spatial blocks of water basins across 5 folds
- a 100km spatial buffer around test basins
- climate indices recomputed on training data
- scalers, PCA, and k-means clustering fit inside each fold

K-means clustering did not meaningfully improve results, and in fact performed worse in the k-nearest neighbors setting drawing donors from a test basin's assigned cluster. However, median NSE improved from 0.058 with k-nearest neighbors (`k=20`, spatial donors, inverse weighting) to 0.12 with ridge regression to 0.358 with LightGBM (square-root NSE with engineered rain lag features).