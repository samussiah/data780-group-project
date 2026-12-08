# Related Work

Previous research in this area for determining streamflow has used several different models and traditionally they have been process-based models. These models are typically based on mathematical formulas that are common in hydrological sciences but there is room for improvement as they are by no means 100% accurate. In one of our reference papers ([Kratzert et al., 2019](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2019WR026065)) it is pointed out that machine learning methods have come a long way and they take into account more than most process based methods can. This is particularly useful for hydrologically diverse catchments where process based models typically need a deeper knowledge of a particular area which can be expensive/time consuming.

In the past Machine Learning models have been used to measure streamflow in ungauged basins even better than conceptual models that were calibrated for each catchment. This is even against gauged basins that are operating on a calibrated process model. While in some papers we researched, this was on an average basis (did not outperform all process/calibrated models), it does provide evidence that data based models are effective (Zhang et al., 2026). This is particularly important for ungauged basins since even if financially hydrologists are able to start gauging the basin it will take 2-3 years to get a reliable data set.

In other research papers Long short-term memory (LSTM) networks were shown to be effective so we will use that as our main focus with hopes of improvement (Kratzert et al., 2019). These were used because they are great for long-term models that look at weather effects that happen over time. They are useful for things like snowfall accumulation and vegetation growth. These happen over long lengths of time so it makes them useful for modeling basin catchment. To improve upon that research we’ll be using a LightGBM model. In addition to the LightGBM, we will have a focus on clustering models that we reviewed from (Nowak et al., 2010) our research. Overall we tried to take into account several methods and incorporate them in our analysis.

## Citations

Zhang, Z., Xiao, Y., Chen, R., Long, K., Deng, H., Zheng, Z., & Liao, J. (2026). Comparative assessment of machine learning models for daily streamflow prediction in a subtropical monsoon watershed. *Scientific Reports, 16*, Article 7341. [https://doi.org/10.1038/s41598-026-38969-8](https://doi.org/10.1038/s41598-026-38969-8)

Kratzert, F., Klotz, D., Herrnegger, M., Sampson, A. K., Hochreiter, S., & Nearing, G. S. (2019). Toward improved predictions in ungauged basins: Exploiting the power of machine learning. *Water Resources Research, 55*(12), 11344–11354. [https://doi.org/10.1029/2019WR026065](https://doi.org/10.1029/2019WR026065)

Nowak, K., Prairie, J., Rajagopalan, B., & Lall, U. (2010). A nonparametric stochastic approach for multisite disaggregation of annual to daily streamflow. *Water Resources Research, 46*(8), Article W08529. [https://doi.org/10.1029/2009WR008530](https://doi.org/10.1029/2009WR008530)

Slater, L. J., Villarini, G., Bradley, A. A., & Vecchi, G. A. (2019). A dynamical statistical framework for seasonal streamflow forecasting in an agricultural watershed. *Climate Dynamics, 53*, 7429–7445. [https://doi.org/10.1007/s00382-017-3794-7](https://doi.org/10.1007/s00382-017-3794-7)
