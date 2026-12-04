# Cross-validation

The primary task of this analysis is predicting flow at ungauged basins. A random split by basin introduces basins to the training set highly similar to a given test basin by proximity alone, inflating skill unduly, particularly in nearest-gauge and kNN donor methods [@roberts2017]. Similarity as measured on daily log-flow correlation between basin pairs yielded *r*≈0.9 within about 25km, falling to a median of ~0.5 at 250-400km. Correlation only falls close to 0 beyond 1,500km. With these facts in mind, we opted for spatial cross-validation to divide basins into 300km blocks, to mitigate the correlation driven by vicinity while retaining a sufficent number of blocks to analyze.

Blocks are defined separately in the two regions we evaluated, the United States and Australia, via complete-linkage agglomerative clustering on great-circle distance, with a 300km criterion, meaning no two basins in a block are more than 300km apart. This approach resulted in 91 US blocks and 43 Australian blocks, with a median of six basins per block. With blocking establish, we next assigned each block to one of five folds, resulting in ~240 basins per fold. Each fold contains a basin's entire set of water flow measurements.

![Blocking and Folds by Region](figures\01-spatial-blocks-and-folds.png){#fig:spatial-blocks-and-folds width=100%}

However, blocking alone does not fully ameliorate the vicinity issue, as a basin in one block can still lie in close proximity to a basin in another. Accordingly, within each fold, we designated any training basin within 100km of a test basin as a buffer basin and excluded it in both training and testing. This filter removed ~10% of basins from each fold, reducing the amount of training data, but importantly helped mitigate the influence of proximity on model accuracy.

![Illustration of Spatial Blocking](figures/fold-buffer-schematic.png){#fig:fold-buffer-schematic width=100%}

With spatial cross-validation established, we applied a temporal split of training and test data, a method with borrowed from a recent publication [@zhang2026]. 


From the outset a problem that needed to be addressed was the influence of water basins with sensor data in close vicinity to water basins without sensor data. In order to avoid inflating the performance of each model by influencing their predictions with water basins in close proximity to a water basin of interest, we applied a configurable, 300km diameter to divide the basins across the US and Australia into blocks. In contrast with individual water basins, these blocks became the units used to split training and testing data for each model we evaluated. No water basin within a block  We then divided these blocks into 5 folds for k-fold validation. B

To avoid the influence of proximity problem we implemented a configurable geographical buffer into our model training approach. 

