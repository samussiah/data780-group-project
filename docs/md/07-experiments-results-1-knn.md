# Experiments & Results

Below we cover our application of and results from the following methods:

- K-Nearest Neighbors
- K-Means Donors
- Ridge Regression
- LightGBM

## k-Nearest Neighbors

As a baseline, we modeled streamflow on the k-nearest same-region training basins, evaluating accuracy on NSE [@nash1970] and KGE [@gupta2009]. This method involves averaging the streamflow of neighboring basins, where "neighbor" is evaluated in three ways:

- spatial: the nearest donor(s) at least 100 km away
- curated attributes: the nearest donor(s) by Euclidean distance calculated with 13 standardized attributes
- PCA: the nearest donor(s) by Euclidean distance calculated with the first 10 principal components of all 179 numeric attributes

We evaluated each definition of neighbor across folds on the following parameter combinations:

- k ∈ {1, 3, 5, 10, 20}
- weights ∈ {uniform, inverse}
  - uniform: each donor contributes equally
  - inverse: each donor contributes in inverse proportion to its distance from the target basin

To understand how basin vicinity influences model accuracy and inflates skill, we also evaluated kNN with `k=1` and `k=5` on three designs:

- blocks plus a 100 km buffer
- blocks without a buffer
- random basin folds

Figure \ref{fig:04-nearest-gauge-by-design} illustrates the effect of donors from random basins and unbuffered blocks on nearest-gauge transfer:

![Nearest-Gauge Transfer by Design (Notebook 04)](figures/04-nearest-gauge-by-design.png){#fig:04-nearest-gauge-by-design width=100%}

Random basin folds resulted in the most basins above `NSE=0`, followed by unbuffered blocks and buffered blocks.

## k-Means Donors

As an alternative to drawing donors by spatial and Euclidean distance, we evaluated drawing donors from the k-means clustering centroid a test basin falls in. To maintain equivalency with the k-nearest neighbors approach, donors were only drawn from same-region training basins within the contributing centroid. Unsurprisingly, k-means donors performed worse than k-nearest neighbors because a test basin near a centroid's boundary has higher similarity to basins in its vicinity than to the centroid at large. In the uncommon scenario where no same-region donors existed in the centroid, we drew donors from same-region basins in the next closest centroid.

In order to evaluate donor sets similar in size to those in the k-nearest neighbors parameter grid, we extended k for the k-means donors analysis, testing both weight settings and two distance spaces:

- k ∈ {3, 4, 8, 10, 20, 40, 60, 80}
- weights ∈ {uniform, inverse}
- spaces ∈ {PCA 90% variance, first 10 principal components}

With `k=80`, a median of 15 donors contributed to a test basin's streamflow prediction, aligning most closely with the `k=20` scenario in the k-nearest neighbors analysis. This setting allowed us to define more granular neighborhoods, but did not improve accuracy substantially.

![k-Means Donors by Number of Clusters (Notebook 05)](figures/05-kmeans-donors-by-n-clusters.png){#fig:05-kmeans-donors-by-n-clusters width=100%}

As expected, coarser clusters with more donors performed poorly relative to smaller clusters, although in Australia performance dropped after `k=40` on NSE.
