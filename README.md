# data780-group-project
## Data

`data/processed/` holds the Caravan subset used in this project (US `camels`, Great Britain `camelsgb`, Australia `camelsaus`; daily 1981-2014). `src/build_subset.py` extracts it from the Caravan v1.6 CSV release **unfiltered**: all 1903 gauges in the three sub-datasets. The streamflow quality filter is applied in `notebooks/01_preprocessing.ipynb`, which keeps 1828 of them (667 US, 541 AUS, 620 GB).

- `attributes.parquet`: static attributes for every extracted gauge (index `gauge_id`, column `subset`)
- `timeseries/<subset>/part-N.parquet`: daily forcing + streamflow for every extracted gauge, sharded by gauge so each file stays under GitHub's 100 MB limit
- `quality_report.csv`, `basin_list.csv`: written by `notebooks/01_preprocessing.ipynb`: which basins pass the quality filter and why others were dropped. **Filter on `basin_list.csv` when reading the time series or attributes directly.**

Load a whole region with:

```python
import sys; sys.path.insert(0, "src")
from combine_shards import load_timeseries
us = load_timeseries("camels")  # sorted by (gauge_id, date)
```

or run `python src/combine_shards.py` to write one parquet per region to `data/combined/` (git-ignored). In code, `combine_shards.ensure_combined(subsets)` rebuilds those files only when they are missing or older than the shards, so a stale cache is never read after pulling new data.

To change the quality filter (thresholds or window), edit the parameters at the top of `notebooks/01_preprocessing.ipynb` and rerun it; the committed data does not change. To re-extract from Caravan (other columns, dates or sub-datasets), run `python src/build_subset.py --archive PATH/TO/Caravan-csv.tar.gz`, or without `--archive` to stream it from Zenodo.

## Regenerating the analysis

To re-run every notebook in order (`01_preprocessing` through the last one), each in a fresh kernel, run this from the repository root:

```
python src/run_notebooks.py               # everything
python src/run_notebooks.py --from 03     # 03 onwards, if 01-02 are already up to date
python src/run_notebooks.py --only 02 04  # just these
python src/run_notebooks.py --list        # show what would run
```

Outputs are saved back into the notebooks, and every figure is re-exported to `docs/md/figures/` (see [docs/README.md](docs/README.md)). Later notebooks read files that earlier ones write, so the run stops at the first notebook that fails. That notebook is saved with the traceback in the failing cell. Notebook 01 must have run at least once on your machine before the others, because it builds the git-ignored `data/features/`. To add a notebook to the run, name it `NN_description.ipynb` with the next free number.

## Data overview

The subset has three parts: daily time series (17 variables per basin), static attributes (216 columns per basin), and bookkeeping files. The modelling work uses US and AUS only; GB basins (620 kept) are still in the files but are excluded by the splits in `data/processed/splits/`.

### Daily time series (`timeseries/<subset>/`)

Daily, 1981-01-01 to 2014-12-31. Besides `gauge_id` and `date`, each row has streamflow plus 16 catchment-averaged ERA5-Land weather and land-surface variables:

| Group | Columns |
| --- | --- |
| **Target** | `streamflow` (mm/day, i.e. already normalised by catchment area) |
| Precipitation | `total_precipitation_sum` |
| Temperature | `temperature_2m_min`, `_mean`, `_max`; `dewpoint_temperature_2m_mean` |
| Evaporative demand | `potential_evaporation_sum_ERA5_LAND` |
| Radiation | `surface_net_solar_radiation_mean`, `surface_net_thermal_radiation_mean` |
| Wind and pressure | `u_component_of_wind_10m_mean`, `v_component_of_wind_10m_mean`, `surface_pressure_mean` |
| Land-surface states | `snow_depth_water_equivalent_mean`; `volumetric_soil_water_layer_1` to `_4_mean` (four soil depths) |

The snow and soil-water columns are ERA5-Land model states, not observations. They are legitimate inputs and likely useful for slow snowmelt and groundwater behaviour.

### Static attributes (`attributes.parquet`)

216 columns per basin. A few are metadata (`gauge_name`, `country`, `gauge_lat`, `gauge_lon`, `area`, `area_fraction_used_for_aggregation`, `subset`). The rest come from two sources.

**Caravan climate indices (about 15 columns)**, computed from the ERA5-Land forcing: `p_mean`, `pet_mean_*`, `aridity_*`, `moisture_index_*`, `seasonality_*`, `frac_snow`, `high_prec_freq/dur`, `low_prec_freq/dur`.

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

Caveats for the attribute audit:
- `dis_m3_*` and `run_mm_syr` are **modelled flow**; the proposal excludes flow-derived attributes.
- The Caravan climate indices are computed over the **full record, test years included**; recompute them from training-period forcing.
- The `*_cl_*` columns are category codes, not numbers, and the monthly columns are highly redundant with each other.

### Train/test design

`notebooks/01_preprocessing.ipynb` decides which basins train and which test, separately for each of 5 folds. A basin is a test basin in exactly one fold and a train (or buffer) basin in the other four, so after looping over all folds every basin has been tested once.

```mermaid
flowchart LR
    A["1,903 extracted gauges"] -->|"quality filter"| B["1,208 US + AUS basins"]
    B -->|"group basins so no two in a block<br/>are more than 300 km apart"| C["134 spatial blocks<br/>(91 US, 43 AUS)"]
    C -->|"deal whole blocks into folds,<br/>balancing US and AUS"| D["5 folds"]
    D --> E{"for each fold k"}
    E --> F["<b>test</b><br/>basins in fold k"]
    E --> G["<b>buffer</b><br/>other basins within 100 km<br/>of any test basin"]
    E --> H["<b>train</b><br/>all remaining basins"]
```

Within a fold, basins and years are split independently. Models learn from train basins over the training years and are scored on test basins over the test years:

| Basin role in fold k | Train years<br/>1986-10 to 2003-09 | Gap year<br/>2003-10 to 2004-09 | Test years<br/>2004-10 to 2014-09 |
| --- | --- | --- | --- |
| **train** | fit models, scalers, PCA, clusters | not used | not used\* |
| **test** | not used | weather only (feeds the windows) | **scored** |
| **buffer** | not used | not used | not used |

\*Except kNN donor transfer, which borrows donors' observed test-year flow (a gauged neighbour really is running today); state this when comparing donor methods with LightGBM.

The buffer keeps near-neighbours of a test basin out of training. Each test basin gets a 100 km ring, and any non-test basin inside a ring is set aside for that fold:

![One fold: test blocks, 100 km buffer rings around each test basin, buffer basins inside the rings, and train basins outside them](docs/figures/fold-buffer-schematic.svg)

The rings follow test basins, not block edges, so a basin can be `train` in one fold and `buffer` in another. `fold_roles.csv` stores each training basin's distance to the nearest test basin, so a different buffer can be applied by filtering on `dist_to_test_km` without rerunning the notebook.

### Bookkeeping files (`data/processed/`)

- `quality_report.csv`: every extracted gauge, including dropped ones, written by `notebooks/01_preprocessing.ipynb`: valid years and missing fraction over the quality window (1986-10-01 to 2014-09-30, the span that supplies training and test targets), first and last valid dates, negative-flow count, the `keep` flag and a `drop_reason`. A basin is kept with at least 15 valid years, at most 15% missing days in that window, and no negative flows.
- `basin_list.csv`: kept gauge ids.
- `splits/`: the train/test split design written by `notebooks/01_preprocessing.ipynb`:
  - `basins.csv`: spatial block, fold, and valid years in the train and test periods for each basin.
  - `fold_roles.csv`: `test`/`train`/`buffer` per fold and basin, plus each training basin's distance to the nearest test basin.
  - `config.json`: periods and parameters.
- `features/`: static model inputs written by `notebooks/01_preprocessing.ipynb`:
  - `static_attributes.parquet`: one row per US/AUS basin, with flow-derived, constant and full-record climate attributes removed, and climate indices recomputed from training-period forcing (`*_train`).
  - `feature_groups.json`: the metadata, numeric and categorical column lists, plus each excluded attribute and the reason.

### Daily model table (`data/features/`, git-ignored)

`daily_<subset>.parquet` (about 700 MB in total) holds one row per basin and day from 1986-10-01 to 2014-09-30. Columns: `period` (`train`/`gap`/`test`), `streamflow`, `log_streamflow`, the 16 forcings, trailing 7/30/90/365-day means of precipitation, PET and temperature, and day-of-year sin/cos. It is too large to commit; run `notebooks/01_preprocessing.ipynb` (about 2 minutes) to build it.

`data/combined/` (one parquet per region) and `data/raw/` are git-ignored caches.
