# Experiments/Results

The LightGBM models were trained on 20% of the training set, and then evaluated through the entirity of the test set, and scored through median NSE, KGE, as well as log NSE. In each fold, 20% of the training basins are drawn at random (about 175 basins) using a seed built from the fold and draw number, so every arm sees the same basins. The draw is then repeated five times, giving five independent small training sets per fold. Test basins and the test period remain unchanged. After running models on 20% of the training set, the models were also trained on the full training set to compare results and gain a complete picture on overall model performance across the entirity of the training and test sets.

![Median NSE by LightGBM arm, test basins](figures/05-lightgbm-scores-by-arm.png){#fig:05-lightgbm-scores-by-arm width=100%}


![NSE scores of cluster id minus static attributes](figures/05-cluster-minus-static.png){#fig:05-cluster-minus-static width=100%}

Overall, the best performing model configuration, measured through median NSE, were those that implemented static attributes only. The cluster_id, as derived from the initial k-means clustering, provided no major change or improvement in scoring, and the static configuration performed best across all fold, regardless of the number of k-folds. The best performing raw static attribute model, trained on the full training set, acheived a median NSE score of 0.213. Similarly, the best performing cluster model, with 4 k-folds, achieved a median NSE of 0.200, and the best performing weather model achieved a median NSE of 0.209. Thus, catchment groupings through initial clustering did not improve performance as expected, despite introducing an attribute measuring similarity between basins as an influence of predictive streamflow.

Adjustments to the LightGBM model configurations were also explored, including adjusting the target variable from log transformations to square root, and adding new attributes such as precipitation lags and weights (varients B, C, D, and E). These models were compared to the best performing model configurations from before (A), and varients B-E are built using the same folds, testing basins, testing scores, and specifications as varient A. Varients B-E only use the k=4 clustering configuration, as that seemed to be the ideal number of folds found in the LightGBM runs for varient A.

![Median NSE by LightGBM varients, test basins](figures/07-lightgbm-nse-graph.png){#fig:07-lightgbm-nse-graph width=100%}

![NSE table by LightGBM varients, test basins](figures/07-lightgbm-adjusted-nse-table.png){#fig:07-lightgbm-adjusted-nse-table width=100%}

These adjustments result in a significant change in median NSE across varients B-E compared to the original configurations in varient A. Similar to what was found previously, clustering through catchment groupings did little to improve model performance compared to the weather-only and static attribute configurations. However, the square root transformation of the target varialbe streamflow resulted in a big jump in median NSE from around 0.20 to 0.30. Additionally, adding precipitation lags improved the score further to around 0.35. The addition of basin weights through inverse variance hurt performance for varients C and D compared to the other varients. 

Overall the best performing varient and configuration was varient E with k=4 fold clustering, which produced a median NSE of 0.358. Varient E also produced the best performing models across all three configurations (weather, cluster, and static), with NSE scores all above 0.30. Varient E includes the square root of streamflow as the target, as well as implementing the 1-3 day mean precipitation lag as an attribute. 