# data780-group-project

This project contains a series of [computational notebooks](https://github.com/samussiah/data780-group-project/tree/main/notebooks) evaluating several machine learning models on streamflow prediction as well as the [components](https://github.com/samussiah/data780-group-project/tree/main/docs/md) of a corresponding [research paper](https://github.com/samussiah/data780-group-project/tree/main/docs/data780-group-project.pdf) developed as a group deliverable in DATA780: Machine Learning.

## Reproducing the analysis

All of the data the analysis needs is committed, so nothing has to be downloaded. Reproducing the results takes four steps: clone, install, run the notebooks, compare.

### 1. Clone the repository

```
git clone --recurse-submodules https://github.com/samussiah/data780-group-project.git
cd data780-group-project
```

The repository is about 0.5 GB, mostly the daily Caravan time series in `data/processed/timeseries/`. The `external/Caravan` submodule is the upstream Caravan code, kept for reference only. Nothing in the analysis imports it, so `--recurse-submodules` can be skipped.

### 2. Set up Python

The committed results were produced with Python 3.13 and the versions pinned in `requirements.txt`:

```
python -m venv .venv
.venv/bin/activate              # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m ipykernel install --user --name python3
```

To rebuild the paper you also need [Pandoc](https://pandoc.org/installing.html) on your `PATH` (step 5).

### 3. Run the notebooks

Run every command from the repository root. To rerun all eight notebooks in order, each in a fresh kernel:

```
python src/run_notebooks.py               # everything, 01 to 08
python src/run_notebooks.py --list        # show what would run
python src/run_notebooks.py --from 03     # 03 onwards, if 01-02 are already up to date
python src/run_notebooks.py --only 04 05  # just these
```

Outputs are saved back into the notebooks, and every figure and table the paper uses is re-exported to `docs/md/figures/` and `docs/md/tables/`. Later notebooks read files that earlier ones write, so the run stops at the first notebook that fails and saves it with the traceback in the failing cell. The notebooks can also be opened in Jupyter and run top to bottom with `notebooks/` as the working directory.

**Notebook 01 must run first on a new machine.** It builds the daily model table in `data/features/` (about 700 MB, git-ignored), which notebooks 04 to 08 read.

| Notebook | What it does | Writes | Run time |
|---|---|---|---|
| `01_preprocessing` | Quality filter, spatial blocks and folds, buffer, leakage audit of static attributes, daily model table | `data/processed/quality_report.csv`, `basin_list.csv`, `splits/`, `features/`; `data/features/` | ~2 min |
| `02_caravan_eda` | Exploratory plots of the kept basins | figures only | short |
| `03_kmeans_clustering` | k-means on standardized, PCA-reduced static attributes, fit per fold, k ∈ {3, 4, 6, 8} | `data/processed/clusters/` | short |
| `04_knn_donors` | kNN donor transfer (spatial, curated-attribute and PCA distance); random and unbuffered designs for comparison | `data/results/knn_donor_scores.csv` | minutes |
| `05_kmeans_donors` | Donors drawn from a test basin's k-means cluster | `data/results/kmeans_donor_scores.csv` | minutes |
| `06_ridge_regression` | Ridge regression on log flow, fixed α = 1000, 300,000 training basin-days per fold | `data/ridge_results/` | minutes |
| `07_lightgbm_small_training` | LightGBM weather, cluster and static arms on 20% of training basins (5 draws per fold), then on all training basins (variant A) | `data/results/lightgbm_small_*.csv`, `lightgbm_scores.csv` | ~22 min |
| `08_lightgbm_adjusted` | LightGBM variants B to E: square-root target, basin weights, rain lags | `data/results/lightgbm_adjusted_*.csv` | ~45 min |

Run times are approximate and machine-dependent. The full run takes a bit over an hour, mostly notebooks 07 and 08.

### 4. Check the results

Each method is scored on test basins over the test years, and the paper reports the median NSE across basins. These are the headline numbers. Each one can be recomputed from the CSVs in `data/results/` and `data/ridge_results/`.

| Method | Best setting | Median NSE | Source |
|---|---|---|---|
| kNN donors | spatial, inverse-distance weights, k = 20 | 0.058 | `knn_donor_scores.csv` |
| Ridge regression | — | 0.12 | `ridge_results/basin_metrics.csv` |
| LightGBM, variant A (log target) | static arm | 0.213 | `lightgbm_scores.csv` |
| LightGBM, variant E (√ target + rain lags) | cluster arm, k = 4 | 0.358 | `lightgbm_adjusted_scores.csv` |

Every random step uses a fixed seed (`seed: 780` in `data/processed/splits/config.json`), so a rerun should reproduce these values. LightGBM results can differ in the last decimal place across machines and thread counts.

### 5. Rebuild the paper and slides

```
python src/sync_tables.py                 # copy notebook tables into the paper's Markdown
python src/convert_markdown_to_tex.py     # docs/md/*.md -> docs/tex/*.tex and docs/tex.zip (needs Pandoc)
python src/make_presentation_figures.py   # slide figures, computed from data/results/
python src/render_slides.py               # docs/presentation/slides.md -> slides.pptx
```

Compile `docs/tex/main.tex` (NeurIPS template) in Overleaf or a local LaTeX install. [docs/README.md](docs/README.md) describes the paper workflow, and [docs/presentation/README.md](docs/presentation/README.md) describes the slides.

### Optional: re-extract the data from Caravan

`data/processed/` was extracted from the Caravan v1.6 CSV release by `src/build_subset.py`. Reviewers don't need to repeat this. To check the extraction, or to pull other columns, dates or sub-datasets:

```
python src/build_subset.py                                   # stream the ~29 GB archive from Zenodo
python src/build_subset.py --archive PATH/TO/Caravan-csv.tar.gz
```

The script streams the archive once without writing it to disk. The quality filter is not applied here; notebook 01 applies it, so its thresholds can change without touching the committed data.

## Repository layout

```
data/
├── processed/        committed inputs: Caravan subset, quality report, splits, static features, clusters
├── results/          committed scores from notebooks 04, 05, 07, 08
├── ridge_results/    committed ridge metrics, coefficients, predictions and fitted models (notebook 06)
└── features/         daily model table (git-ignored; built by notebook 01)
notebooks/            the analysis, 01 to 08
src/                  scripts: data extraction, notebook runner, paper and slide builders, figure/table helpers
docs/
├── md/               the paper, one Markdown file per section, with figures/ and tables/
├── tex/              generated LaTeX, main.tex and references.bib
└── presentation/     slides.md, speaker notes and the rendered deck
external/Caravan/     upstream Caravan code (git submodule, reference only)
```

## Data

`data/processed/` holds the Caravan subset used in this project: US (`camels`), Great Britain (`camelsgb`) and Australia (`camelsaus`), daily from 1981 to 2014. `src/build_subset.py` extracts all 1,903 gauges in these three sub-datasets **unfiltered**. Notebook 01 applies the streamflow quality filter, which keeps 1,828 of them (667 US, 541 AUS, 620 GB). The modelling uses the 1,208 US and AUS basins only. GB basins remain in the files but the splits in `data/processed/splits/` leave them out.

- `attributes.parquet`: static attributes for every extracted gauge (index `gauge_id`, column `subset`).
- `timeseries/<subset>/part-N.parquet`: daily forcing and streamflow for every extracted gauge, sharded by gauge so each file stays under GitHub's 100 MB limit.
- `quality_report.csv`, `basin_list.csv`: which basins pass the quality filter and why the others were dropped. **Filter on `basin_list.csv` when reading the time series or attributes directly.**

Load a whole region with:

```python
import sys; sys.path.insert(0, "src")
from combine_shards import load_timeseries
us = load_timeseries("camels")  # sorted by (gauge_id, date)
```

Or run `python src/combine_shards.py` to write one parquet file per region to `data/combined/` (git-ignored). In code, `combine_shards.ensure_combined(subsets)` rebuilds those files only when they are missing or older than the shards, so a stale cache is never read after pulling new data.

To change the quality filter (thresholds or window), edit the parameters at the top of `notebooks/01_preprocessing.ipynb` and rerun it. The committed data doesn't change.

### Daily time series (`timeseries/<subset>/`)

Daily, 1981-01-01 to 2014-12-31. Besides `gauge_id` and `date`, each row has streamflow plus 16 catchment-averaged ERA5-Land weather and land-surface variables:

| Group | Columns |
| --- | --- |
| **Target** | `streamflow` (mm/day, i.e. already normalized by catchment area) |
| Precipitation | `total_precipitation_sum` |
| Temperature | `temperature_2m_min`, `_mean`, `_max`; `dewpoint_temperature_2m_mean` |
| Evaporative demand | `potential_evaporation_sum_ERA5_LAND` |
| Radiation | `surface_net_solar_radiation_mean`, `surface_net_thermal_radiation_mean` |
| Wind and pressure | `u_component_of_wind_10m_mean`, `v_component_of_wind_10m_mean`, `surface_pressure_mean` |
| Land-surface states | `snow_depth_water_equivalent_mean`; `volumetric_soil_water_layer_1` to `_4_mean` (four soil depths) |

The snow and soil-water columns are ERA5-Land model states, not observations. No observed streamflow goes into them, so they are legitimate inputs, but they already summarize how wet a catchment is.

### Static attributes (`attributes.parquet`)

216 columns per basin. A few are metadata (`gauge_name`, `country`, `gauge_lat`, `gauge_lon`, `area`, `area_fraction_used_for_aggregation`, `subset`). The rest come from two sources.

**Caravan climate indices (14 columns)**, computed from the ERA5-Land forcing: `p_mean`, `pet_mean_*`, `aridity_*`, `moisture_index_*`, `seasonality_*`, `frac_snow`, `high_prec_freq/dur`, `low_prec_freq/dur`.

**HydroATLAS attributes (about 195 columns).** Names follow `variable_unit_stat`. In the stat suffix, `s` is the whole catchment, `u` upstream and `p` the pour point; `av`/`mn`/`mx`/`yr` are mean, min, max and annual; `01` to `12` are months; `se` is percent of area; `mj` is the majority class.

| Category | Examples |
| --- | --- |
| Climate | `pre_mm` (precip), `tmp_dc` (temp), `pet_mm`, `aet_mm`, `cmi_ix` (moisture index), `ari_ix` (aridity), `snw_pc` (snow cover); most as 12 monthly columns plus an annual one |
| Physiography | `ele_mt` (elevation), `slp_dg` (slope), `sgr_dk` (stream gradient) |
| Hydrology | `dis_m3` (discharge), `run_mm` (runoff), `gwt_cm` (groundwater depth), `inu_pc` (inundation), `lka_pc`/`lkv_mc` (lakes), `rev_mc`/`dor_pc` (reservoirs, degree of regulation), `ria_ha`/`riv_tc` (river area and volume), `gla_pc` (glaciers), `prm_pc` (permafrost), `wet_pc` (wetlands) |
| Soils and geology | `cly`/`slt`/`snd_pc` (clay, silt, sand), `soc_th` (organic carbon), `swc_pc` (soil water, monthly), `kar_pc` (karst), `ero_kh` (erosion), `lit_cl` (lithology) |
| Land cover | `glc_pc_s01` to `s22` (22 land-cover classes), `pnv_pc` (potential vegetation), `for_pc`, `crp_pc`, `pst_pc`, `ire_pc` (irrigated), `urb_pc`, `pac_pc` (protected) |
| Classifications | `clz_cl` (climate zone), `cls_cl`, `tbi_cl` (biome), `tec_cl`, `fmh_cl`, `fec_cl` (eco-regions) |
| Human influence | `hft_ix` (human footprint), `nli_ix` (night lights), `pop_ct`, `ppd_pk` (population), `rdd_mk` (roads), `gdp_ud`, `hdi_ix` |

**Leakage audit.** Notebook 01 writes the model features to `data/processed/features/static_attributes.parquet` (179 numeric and 10 categorical columns). `feature_groups.json` lists every excluded column with the reason:

- **Flow-derived, excluded:** `dis_m3_pmn/pmx/pyr` and `run_mm_syr` (modelled discharge and runoff), plus `ria_ha_usu`, `riv_tc_usu` and `dor_pc_pva`, which HydroATLAS derives from modelled discharge.
- **Computed over test years, replaced:** the 14 Caravan climate indices cover the full record, test years included. They are recomputed from training-period forcing only (suffix `_train`).
- **Constant across US and AUS, dropped:** 8 land-cover and wetland columns.
- **Location, not a feature:** latitude and longitude are kept as metadata for blocking and spatial kNN only.

The `*_cl_*` columns are category codes, not numbers, and the monthly columns are highly redundant with each other. PCA handles the redundancy before clustering.

### Train/test design

Notebook 01 decides which basins train and which test, separately for each of 5 folds. A basin is a test basin in exactly one fold and a train (or buffer) basin in the other four, so after looping over all folds every basin has been tested once.

```mermaid
flowchart LR
    A["1,903 extracted gauges"] -->|"quality filter"| B["1,828 kept<br/>(667 US, 541 AUS, 620 GB)"]
    B -->|"drop GB"| B2["1,208 US + AUS basins"]
    B2 -->|"group basins so no two in a block<br/>are more than 300 km apart"| C["134 spatial blocks<br/>(91 US, 43 AUS)"]
    C -->|"deal whole blocks into folds,<br/>balancing US and AUS"| D["5 folds"]
    D --> E{"for each fold k"}
    E --> F["<b>test</b><br/>basins in fold k"]
    E --> G["<b>buffer</b><br/>other basins within 100 km<br/>of any test basin"]
    E --> H["<b>train</b><br/>all remaining basins"]
```

Within a fold, basins and years are split independently. Models learn from train basins over the training years and are scored on test basins over the test years:

| Basin role in fold k | Warm-up<br/>1985-10 to 1986-09 | Train years<br/>1986-10 to 2003-09 | Gap year<br/>2003-10 to 2004-09 | Test years<br/>2004-10 to 2014-09 |
| --- | --- | --- | --- | --- |
| **train** | weather only (feeds the windows) | fit models, scalers, PCA, clusters | not used | not used\* |
| **test** | not used | not used | weather only (feeds the windows) | **scored** |
| **buffer** | not used | not used | not used | not used |

\*Except kNN and k-means donor transfer, which borrow donors' observed test-year flow (a gauged neighbor really is running today). State this when comparing donor methods with the supervised models.

The warm-up and gap years exist because the longest weather window is 365 days: the first target day of each period needs a full year of forcing before it. The gap year's flow is never a target, so autocorrelated flow can't carry over from training into testing. Weather windows are in fact computed from forcing back to 1981.

The buffer keeps near neighbors of a test basin out of training. Each test basin gets a 100 km ring, and any non-test basin of the same region inside a ring is set aside for that fold:

![One fold: test blocks, 100 km buffer rings around each test basin, buffer basins inside the rings, and train basins outside them](docs/md/figures/fold-buffer-schematic.svg)

The rings follow test basins, not block edges, so a basin can be `train` in one fold and `buffer` in another. `fold_roles.csv` stores each training basin's distance to the nearest test basin, so a different buffer can be applied by filtering on `dist_to_test_km` without rerunning the notebook.

### Bookkeeping files (`data/processed/`)

- `quality_report.csv`: every extracted gauge, including dropped ones: valid years and missing fraction over the quality window (1986-10-01 to 2014-09-30, the span that supplies training and test targets), first and last valid dates, negative-flow count, the `keep` flag and a `drop_reason`. A basin is kept with at least 15 valid years, at most 15% missing days in that window, and no negative flows.
- `basin_list.csv`: kept gauge ids.
- `splits/`: the train/test split design.
  - `basins.csv`: spatial block, fold, and valid years in the train and test periods for each basin. A basin must have at least 10 valid training years and 5 valid test years to be used.
  - `fold_roles.csv`: `test`/`train`/`buffer` per fold and basin, plus each training basin's distance to the nearest test basin.
  - `config.json`: periods, thresholds, windows and the random seed.
- `features/`: static model inputs.
  - `static_attributes.parquet`: one row per US/AUS basin, after the leakage audit above.
  - `feature_groups.json`: the metadata, numeric and categorical column lists, plus each excluded attribute and the reason.
- `clusters/`: k-means cluster assignments for every fold, k and basin, with the clustering settings in `config.json` (notebook 03).

### Daily model table (`data/features/`, git-ignored)

`daily_<subset>.parquet` (about 700 MB in total) holds one row per basin and day from 1986-10-01 to 2014-09-30. Columns: `period` (`train`/`gap`/`test`), `streamflow`, `log_streamflow` (log(q + 0.01)), the 16 forcings, trailing 7/30/90/365-day means of precipitation, PET and temperature, and day-of-year sin/cos. It is too large to commit; run notebook 01 (about 2 minutes) to build it. [docs/data-dictionary.md](docs/data-dictionary.md) describes every column.

`data/combined/` (one parquet per region) and `data/raw/` are git-ignored caches.
