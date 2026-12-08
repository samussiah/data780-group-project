# Interpretation & Discussion

Below we cover our findings from application of the following methods:

- K-Nearest Neighbors
- K-Means Donors
- Ridge Regression
- LightGBM

## K-Nearest Neighbors {#k-nearest-neighbors-discussion}

With k-nearest neighbors, we aimed to establish a baseline model against which to compare performance and improve upon. The approach helped level-set expectations and reproduce previous research [@oudin2008]. Indeed, we found that spatial proximity introduced the most skill into the model because water basin donors in close proximity to a test basin of interest behave similarly. Additionally, we confirmed that randomly drawn donors irrespective of blocking and buffering contributed the most information to model accuracy [@roberts2017].

Going into the analysis, we anticipated k-nearest neighbors would not be very accurate, because physically similar basins and catchments are not necessarily hydrologically similar [@oudin2010]. We applied a conservative approach to arrive at a fair assessment of the method by blocking water basins into 300 km groups and adding a 100 km buffer around test basins to mitigate the spatial proximity skill inflation problem. The curated list of attributes performed worst while PCA-based and spatial donors performed best, although only modestly; NSE topped out at 0.058, not much better than predicting the average streamflow of a test basin, and regionally median Australian NSE was negative, worse than predicting the average. Inverse donor weighting generally beat out uniform weighting, because more similar donors contributed more than less similar donors.

K-nearest neighbors is an intuitive but demonstrably ineffective method. However, additional training basins from a wider set of regions and catchments may improve efficacy. The data exist, but time constraints and computational considerations prevented their evaluation for this project.

## K-Means Donors {#k-means-donors-discussion}

As a follow-up to the k-nearest neighbors approach, we evaluated k-means clustering-derived donors. Instead of predicting a test basin's streamflow with its nearest neighbors as defined with standardized attributes, principal components, and spatially, we predicted its streamflow with contributions from donors in the centroid in which it fell. This approach yielded lower predictive accuracy than k-nearest neighbors, which can be chalked up to centered versus uncentered donor pools.

In k-nearest neighbors, donors are drawn by proximity to a given test basin, centering donors around the test basin. In k-means donors, donors are drawn from the centroid in which the test basin falls, and test basins farther from the centroid's midpoint fare poorly relative to those closer to the midpoint. However, increasing the number of clusters improved accuracy by decreasing the number of donors, subsetting contributions of training basins with greater similarity.

K-means donors is an informative application of k-means clustering, but it is not in itself an effective approach to streamflow prediction. As with k-nearest neighbors, accuracy may improve with a larger set of training data, but we doubt the method would ever exceed results applying k-nearest neighbors.
