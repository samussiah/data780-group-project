## Ridge Regression

As an alternative to donor-based approaches, we evaluated ridge regression to predict daily streamflow. We evaluated ridge regression using the five spatial folds established during preprocessing, maintaining a 100 km spatial buffer between training and testing basins. The model achieved a median Nash–Sutcliffe Efficiency (NSE) of 0.116, a median root mean squared error (RMSE) of 1.617, and a median mean absolute error (MAE) of 0.500. Approximately 78.6% of the evaluated basins achieved positive NSE scores, indicating that the model generally outperformed the observed mean streamflow baseline.

Compared with the kNN donor approach, which achieved a median NSE of 0.058, ridge regression demonstrated an absolute improvement of 0.058 in median NSE. Regional analysis indicated stronger median performance across Australian basins, with a median NSE of 0.127 compared with 0.105 for US basins. Performance varied across spatial folds, with median NSE values ranging from 0.066 to 0.191, suggesting that geographical and hydrological differences influence the model's ability to generalize to ungauged basins.

![Distribution of held-out basin NSE scores for Australia and the United States (Notebook 06)](figures/06-regional-nse.png){#fig:06-regional-nse width=100%}

Looking at the standardized regression coefficients, volumetric soil moisture was the most influential predictor category, followed by precipitation-related variables and snow fraction.

![Top 15 numerical predictors ranked by mean absolute standardized regression coefficient (Notebook 06)](figures/06-feature-coefficients.png){#fig:06-feature-coefficients width=100%}

Despite the improvement in median basin-level performance, the model exhibited substantial prediction errors for a small number of basins, particularly within spatial fold 3. These extreme errors resulted in negative overall NSE values across all five folds, demonstrating limitations in model robustness.
