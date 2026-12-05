# Cross-validation

The primary task of this analysis is predicting flow at ungauged basins. A random split by basin introduces basins to the training set highly similar to a given test basin by proximity alone, inflating skill unduly, particularly in nearest-gauge and kNN donor methods [@roberts2017]. Similarity as measured on daily log-flow correlation between basin pairs yielded *r*≈0.9 within about 25km, falling to a median of ~0.5 at 250-400km. Correlation only falls close to 0 beyond 1,500km. With these facts in mind, we opted for spatial cross-validation to divide basins into 300km blocks, to mitigate the correlation driven by vicinity while retaining a sufficent number of blocks to analyze.

Blocks are defined separately in the two regions we evaluated, the United States and Australia, via complete-linkage agglomerative clustering on great-circle distance, with a 300km criterion, meaning no two basins in a block are more than 300km apart. This approach resulted in 91 US blocks and 43 Australian blocks, with a median of six basins per block. With blocking establish, we next assigned each block to one of five folds, resulting in ~240 basins per fold. Each fold contains a basin's entire set of water flow measurements.

![Blocking and Folds by Region (Notebook 01)](figures/01-spatial-blocks-and-folds.png){#fig:01-spatial-blocks-and-folds width=100%}

However, blocking alone does not fully ameliorate the vicinity issue, as a basin in one block can still lie in close proximity to a basin in another. Accordingly, within each fold, we designated any training basin within 100km of a test basin as a buffer basin and excluded it in both training and testing. This filter removed ~10% of basins from each fold, reducing the amount of training data, but importantly helped mitigate the influence of proximity on model accuracy.

![Illustration of Spatial Blocking](figures/fold-buffer-schematic.png){#fig:fold-buffer-schematic width=100%}

With spatial cross-validation established, we applied a temporal split of training and test data, a method with borrowed from a recent publication evaluating water flow prediction [@zhang2026]. The training period spanned data from October 1986 through September 2003, and the test period October 2004 through September 2014. We also included a warm-up period, to establish a lag of one year's worth of the forcing variable data, and a gap between training in test to remove correlation between successive years. We also required basins have data across the full train and test periods.

Climate indices in the Caravan database are computed across the full timespan, including test years, so we replaced the packaged derviations with derivations limited to the training period, to prevent leakage. Additionally, we excluded latitude and longitude as features to avoid introducing knowledge around basin vicinity. Scalers, PCA, and k-means are fit on a fold's training basins only.

With spatial cross-validation and leakage addressed, the foundation is set for an honest evaluation of water flow prediction.