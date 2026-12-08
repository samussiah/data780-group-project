## Ridge Regression Interpretation

In addition to the two previous donor approaches we wanted to review how well Ridge Regression would predict daily streamflow. For the set up we used a similar 5 fold approach and observed that while the results were overall positive (Approximately 78.6% of the evaluated basins achieved positive NSE scores) it still had its flaws. There were some severe prediction errors that hampered the model overall, particularly in the 3rd spatial fold. It had a drastically high (-22,033.59) overall fold NSE. The model overall performed better in Australia than the US but the issues in fold 3 were mainly from poor predictions in a few water basins in Australia. This means several of the larger Australian basins we looked at the model performed particularly poor on. The median NSE of 0.116 does indicate that overall the model performs better than the observed mean streamflow prediction but it could be improved. Reviewing some of those extreme prediction errors and figuring out how to incorporate them would be the next thing to look forward to for this approach.

When looking at what predictors mattered the most we did see that the `numeric__volumetric_soil_water_layer_3_mean` feature was marked as the most influential. This leads us to believe that since these models have different approaches and still come up with this predictor as the most influential, it has importance in both linear and nonlinear modeling approaches.



