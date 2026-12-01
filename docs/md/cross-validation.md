# Cross-validation

In order to avoid inflating the performance of each model by influencing their predictions with water basins in close proximity to a water basin of interest, we applied a configurable, 300km diameter to divide the basins across the US and Australia into blocks. We then divided these blocks into 5 folds for k-fold validation. B

To avoid the influence of proximity problem we implemented a configurable geographical buffer into our model training approach. 