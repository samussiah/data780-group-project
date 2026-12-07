# Conclusion

In this project we evaluated the accuracy of several supervised and unsupervised machine learning methods as measured by NSE and KGE on predicted streamflow. We found that, controlling for spatial autocorrelation, the traditional approach of borrowing information from donor basins only modestly improved upon predicting a water basins average streamflow (median per-basin NSE: 0.058), and that borrowing information from donors defined with k-means clusters performed worse.

However, we progressively improved upon that baseline, first with ridge regression. This approach, which penalizes model coefficients to prevent overfitting and address multicollinearity, roughly doubled the predictive accuracy of k-nearest neighbors (median per-basin NSE: 0.12).

The most accurate approach turned out to be LightGBM, a gradient-boosting framework built with decision trees. Using engineered features including a 3-day precipitation lag, this method substantially improved upon the other methods (median per-basin NSE: 0.358).

![Model Comparison](figures/model-comparison.png){#fig:model-comparison width=100%}

While we did not achieve the level of performance of methods like XGBoost and LSTM [@gauch2021], our research clearly 