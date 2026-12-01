# Data dictionary

The variables used in the project, grouped by type. These are the groups in
[`feature_groups.json`](../data/processed/features/feature_groups.json), plus the daily time-series table
and the split files. Everything comes from [Caravan](https://doi.org/10.1038/s41597-023-01975-w) (CAMELS-US
and CAMELS-AUS subsets), which provides HydroATLAS attributes and ERA5-Land forcing. The preprocessing
is done in [`01_preprocessing.ipynb`](../notebooks/01_preprocessing.ipynb).

**Files**

| File | Grain | Contents |
|---|---|---|
| `data/processed/features/static_attributes.parquet` | one row per basin (1,208) | metadata, numeric and categorical static features |
| `data/features/daily_<subset>.parquet` (git-ignored) | one row per basin-day | target, daily forcing, weather windows, season encoding |
| `data/processed/splits/basins.csv` | one row per basin | region, spatial block, fold, valid-year counts |
| `data/processed/splits/fold_roles.csv` | one row per (fold, basin) | train/test role and distance to the test set |
| `data/processed/splits/config.json` | — | periods, thresholds, windows, seed |

**Naming convention for HydroATLAS columns.** Names follow `<variable>_<unit>_<s><aggregation>`. The
`s` means the value is aggregated over the whole upstream catchment; Caravan also uses `p` for the
value at the pour point and `u` for the upstream total. The aggregation codes are:

- `av`: average
- `se`: spatial extent (%)
- `su`: sum
- `mn` / `mx`: minimum / maximum
- `yr`: annual
- `01`–`12`: month
- `lt`: long-term maximum
- `mj`: majority class

Some HydroATLAS values are stored as scaled integers, and Caravan keeps the original scaling. Where a
unit below says something like "°C × 10", divide by that factor to get the physical value.

---

## 1. Target

In the daily table.

| Variable | Label | Units |
|---|---|---|
| `streamflow` | Observed daily streamflow, normalised by catchment area | mm/day |
| `log_streamflow` | Model target: log(`streamflow` + ε), where ε = `log_eps` in `config.json` (0.01) | log mm/day |

## 2. Metadata (identifiers, not features)

Location and identity are not used as features. They would let a model memorise where a basin is,
which would bring back the neighbour information that the spatial blocks are meant to remove.

| Variable | Label | Units |
|---|---|---|
| `gauge_id` | Caravan basin ID, `<subset>_<native id>` | — |
| `gauge_name` | Gauge station name | — |
| `region` | Country: `US` or `AUS` | — |
| `subset` | Caravan source dataset: `camels` or `camelsaus` | — |
| `lat`, `lon` | Gauge latitude and longitude | decimal degrees |
| `area` | Catchment area. Used to scale the nearest-gauge baseline; enters the features as `log_area` | km² |
| `date` | Calendar day (daily table) | — |
| `period` | `train` (1986-10 to 2003-09), `gap` (2003-10 to 2004-09) or `test` (2004-10 to 2014-09) | — |

## 3. Numeric static features

One value per basin.

### 3a. Derived in preprocessing

The climate indices are recomputed from **training-period** forcing only. The Caravan versions are
excluded (see §6).

| Variable | Label | Units |
|---|---|---|
| `log_area` | log₁₀ of catchment area | log₁₀ km² |
| `p_mean_train` | Mean daily precipitation | mm/day |
| `pet_mean_train` | Mean daily potential evaporation (ERA5-Land) | mm/day |
| `aridity_train` | Aridity index, `pet_mean_train / p_mean_train` | — |
| `frac_snow_train` | Share of precipitation that falls on days with mean temperature < 0 °C | fraction |
| `high_prec_freq_train` | Frequency of high-precipitation days (≥ 5 × `p_mean_train`) | days/yr |
| `high_prec_dur_train` | Mean length of high-precipitation spells | days |
| `low_prec_freq_train` | Frequency of dry days (< 1 mm) | days/yr |
| `low_prec_dur_train` | Mean length of dry spells | days |

### 3b. HydroATLAS: hydrology and climate

Suffix `s01`–`s12` is the monthly value (Jan–Dec), `syr` is annual, and `smn` / `smx` are the
minimum / maximum across months.

| Variable | Label | Units |
|---|---|---|
| `aet_mm_s01`–`s12`, `aet_mm_syr` | Actual evapotranspiration | mm |
| `pet_mm_s01`–`s12`, `pet_mm_syr` | Potential evapotranspiration | mm |
| `pre_mm_s01`–`s12`, `pre_mm_syr` | Precipitation | mm |
| `tmp_dc_s01`–`s12`, `tmp_dc_syr`, `tmp_dc_smn`, `tmp_dc_smx` | Air temperature | °C × 10 |
| `cmi_ix_s01`–`s12`, `cmi_ix_syr` | Climate moisture index (−100 = arid, +100 = wet) | index × 100 |
| `ari_ix_sav` | Global aridity index | index × 100 |
| `snw_pc_s01`–`s12`, `snw_pc_syr`, `snw_pc_smx` | Snow cover extent | % of area |
| `swc_pc_s01`–`s12`, `swc_pc_syr` | Soil water content | % of max |
| `gwt_cm_sav` | Depth to groundwater table | cm |
| `inu_pc_smn` | Inundation extent, annual minimum | % of area |
| `inu_pc_smx` | Inundation extent, annual maximum | % of area |
| `inu_pc_slt` | Inundation extent, long-term maximum | % of area |
| `lka_pc_sse` | Limnicity (share of area covered by lakes) | % × 10 |
| `lkv_mc_usu` | Lake volume, upstream total | million m³ |
| `rev_mc_usu` | Reservoir volume, upstream total | million m³ |
| `gla_pc_sse` | Glacier extent | % of area |
| `prm_pc_sse` | Permafrost extent | % of area |

### 3c. HydroATLAS: physiography, soils and geology

| Variable | Label | Units |
|---|---|---|
| `ele_mt_sav` | Mean elevation | m |
| `ele_mt_smn` | Minimum elevation | m |
| `ele_mt_smx` | Maximum elevation | m |
| `slp_dg_sav` | Terrain slope | degrees × 10 |
| `sgr_dk_sav` | Stream gradient | dm/km |
| `cly_pc_sav` | Clay fraction in soil | % |
| `slt_pc_sav` | Silt fraction in soil | % |
| `snd_pc_sav` | Sand fraction in soil | % |
| `soc_th_sav` | Organic carbon content in soil | t/ha |
| `ero_kh_sav` | Soil erosion | kg/ha/yr |
| `kar_pc_sse` | Karst area extent | % of area |

### 3d. HydroATLAS: land cover and vegetation

| Variable | Label | Units |
|---|---|---|
| `for_pc_sse` | Forest cover extent | % of area |
| `crp_pc_sse` | Cropland extent | % of area |
| `pst_pc_sse` | Pasture extent | % of area |
| `ire_pc_sse` | Irrigated area extent | % of area |
| `urb_pc_sse` | Urban extent | % of area |
| `pac_pc_sse` | Protected area extent | % of area |

**Land cover class shares: `glc_pc_sNN`** (GLC2000; % of area per class)

| Variable | Class |
|---|---|
| `glc_pc_s01` | Tree cover, broadleaved, evergreen |
| `glc_pc_s02` | Tree cover, broadleaved, deciduous, closed |
| `glc_pc_s03` | Tree cover, broadleaved, deciduous, open |
| `glc_pc_s04` | Tree cover, needle-leaved, evergreen |
| `glc_pc_s06` | Tree cover, mixed leaf type |
| `glc_pc_s08` | Tree cover, regularly flooded, saline water |
| `glc_pc_s09` | Mosaic: tree cover / other natural vegetation |
| `glc_pc_s11` | Shrub cover, closed-open, evergreen |
| `glc_pc_s12` | Shrub cover, closed-open, deciduous |
| `glc_pc_s13` | Herbaceous cover, closed-open |
| `glc_pc_s14` | Sparse herbaceous or sparse shrub cover |
| `glc_pc_s15` | Regularly flooded shrub and/or herbaceous cover |
| `glc_pc_s16` | Cultivated and managed areas |
| `glc_pc_s18` | Mosaic: cropland / shrub and/or grass cover |
| `glc_pc_s19` | Bare areas |
| `glc_pc_s20` | Water bodies |
| `glc_pc_s21` | Snow and ice |
| `glc_pc_s22` | Artificial surfaces |

**Potential natural vegetation shares: `pnv_pc_sNN`** (% of area per class)

| Variable | Class |
|---|---|
| `pnv_pc_s01` | Tropical evergreen broadleaf forest |
| `pnv_pc_s03` | Temperate broadleaf evergreen forest |
| `pnv_pc_s04` | Temperate needleleaf evergreen forest |
| `pnv_pc_s05` | Temperate deciduous forest |
| `pnv_pc_s06` | Boreal evergreen forest |
| `pnv_pc_s07` | Boreal deciduous forest |
| `pnv_pc_s08` | Evergreen/deciduous mixed forest |
| `pnv_pc_s09` | Savanna |
| `pnv_pc_s10` | Grassland/steppe |
| `pnv_pc_s11` | Dense shrubland |
| `pnv_pc_s12` | Open shrubland |
| `pnv_pc_s13` | Tundra |
| `pnv_pc_s14` | Desert |

**Wetland shares: `wet_pc_sNN`** (GLWD; % of area per class)

| Variable | Class |
|---|---|
| `wet_pc_s01` | Lake |
| `wet_pc_s02` | Reservoir |
| `wet_pc_s03` | River |
| `wet_pc_s04` | Freshwater marsh, floodplain |
| `wet_pc_s06` | Coastal wetland |
| `wet_pc_s07` | Pan, brackish/saline wetland |
| `wet_pc_s09` | Intermittent wetland/lake |
| `wet_pc_sg1` | Wetland extent, grouping 1: all wetland classes |
| `wet_pc_sg2` | Wetland extent, grouping 2: excludes open water (lakes, reservoirs, rivers) |

### 3e. HydroATLAS: human influence

| Variable | Label | Units |
|---|---|---|
| `pop_ct_usu` | Population, upstream total | thousands |
| `ppd_pk_sav` | Population density | people/km² |
| `rdd_mk_sav` | Road density | m/km² |
| `nli_ix_sav` | Night-time lights | index × 100 |
| `hft_ix_s93` | Human footprint, 1993 | index × 10 |
| `hft_ix_s09` | Human footprint, 2009 | index × 10 |
| `gdp_ud_sav` | GDP per capita | USD |
| `gdp_ud_ssu` | Gross domestic product, total | USD |
| `hdi_ix_sav` | Human development index | index × 1000 |

## 4. Categorical static features

Each is the **majority class** over the catchment (`_cl_smj`), stored as an integer code. The codes
are labels, not quantities, so encode them (one-hot or target encoding) rather than using them as
numbers.

| Variable | Label | Classes |
|---|---|---|
| `clz_cl_smj` | Climate zone (Global Environmental Stratification) | 18 |
| `cls_cl_smj` | Climate strata (Global Environmental Stratification) | 125 |
| `glc_cl_smj` | Land cover class (GLC2000; codes as in §3d) | 22 |
| `pnv_cl_smj` | Potential natural vegetation class (codes as in §3d) | 15 |
| `wet_cl_smj` | Wetland class (GLWD; codes as in §3d, 13 = no wetland) | 12 + none |
| `lit_cl_smj` | Lithological class (GLiM) | 16 |
| `tbi_cl_smj` | Terrestrial biome | 14 |
| `tec_cl_smj` | Terrestrial ecoregion | 846 |
| `fmh_cl_smj` | Freshwater major habitat type | 13 |
| `fec_cl_smj` | Freshwater ecoregion | 426 |

## 5. Daily (dynamic) features

In `daily_<subset>.parquet`. ERA5-Land forcing is aggregated to the catchment, one value per day.

### 5a. Daily forcing

| Variable | Label | Units |
|---|---|---|
| `total_precipitation_sum` | Total precipitation | mm/day |
| `potential_evaporation_sum_ERA5_LAND` | Potential evaporation (ERA5-Land) | mm/day |
| `temperature_2m_mean` | Mean air temperature at 2 m | °C |
| `temperature_2m_min` | Minimum air temperature at 2 m | °C |
| `temperature_2m_max` | Maximum air temperature at 2 m | °C |
| `dewpoint_temperature_2m_mean` | Mean dew-point temperature at 2 m | °C |
| `snow_depth_water_equivalent_mean` | Snow water equivalent | mm |
| `surface_net_solar_radiation_mean` | Net shortwave (solar) radiation at the surface | W/m² |
| `surface_net_thermal_radiation_mean` | Net longwave (thermal) radiation at the surface | W/m² |
| `surface_pressure_mean` | Surface air pressure | kPa |
| `u_component_of_wind_10m_mean` | Eastward wind at 10 m | m/s |
| `v_component_of_wind_10m_mean` | Northward wind at 10 m | m/s |
| `volumetric_soil_water_layer_1_mean` | Soil water, 0–7 cm | m³/m³ |
| `volumetric_soil_water_layer_2_mean` | Soil water, 7–28 cm | m³/m³ |
| `volumetric_soil_water_layer_3_mean` | Soil water, 28–100 cm | m³/m³ |
| `volumetric_soil_water_layer_4_mean` | Soil water, 100–289 cm | m³/m³ |

### 5b. Trailing weather windows

Each window is the mean over the *w* days ending on the prediction day, with *w* = 7, 30, 90 or 365.
The variables and windows are set by `window_vars` and `windows` in `config.json`. The windows are
computed from forcing back to 1981, so even the first training day has a complete window.

| Variable | Label | Units |
|---|---|---|
| `p_mean_7d`, `_30d`, `_90d`, `_365d` | Trailing mean precipitation | mm/day |
| `pet_mean_7d`, `_30d`, `_90d`, `_365d` | Trailing mean potential evaporation | mm/day |
| `t_mean_7d`, `_30d`, `_90d`, `_365d` | Trailing mean air temperature | °C |

### 5c. Season encoding

| Variable | Label | Units |
|---|---|---|
| `doy_sin`, `doy_cos` | Day of year on the unit circle (sin and cos of 2π · (doy − 1) / 365.25) | — |

## 6. Excluded variables

These are in `data/processed/attributes.parquet` but are **not** model features.

| Variable | Label | Reason excluded |
|---|---|---|
| `dis_m3_pmn`, `dis_m3_pmx`, `dis_m3_pyr` | Modelled discharge (WaterGAP) at the pour point: min monthly, max monthly, annual mean (m³/s) | Simulated discharge leaks target information |
| `run_mm_syr` | Modelled land-surface runoff (mm/yr) | Same |
| `ria_ha_usu` | River area (ha) | Derived from modelled discharge |
| `riv_tc_usu` | River volume (thousand m³) | Derived from modelled discharge |
| `dor_pc_pva` | Degree of regulation: reservoir volume relative to discharge (%) | Derived from modelled discharge |
| `p_mean`, `pet_mean_ERA5_LAND`, `pet_mean_FAO_PM`, `aridity_ERA5_LAND`, `aridity_FAO_PM`, `frac_snow`, `high_prec_freq`, `high_prec_dur`, `low_prec_freq`, `low_prec_dur`, `moisture_index_ERA5_LAND`, `moisture_index_FAO_PM`, `seasonality_ERA5_LAND`, `seasonality_FAO_PM` | Caravan climate indices | Computed over the full record, test years included; replaced by the `_train` versions in §3a |
| `glc_pc_s05`, `glc_pc_s07`, `glc_pc_s10`, `glc_pc_s17`, `pnv_pc_s02`, `pnv_pc_s15`, `wet_pc_s05`, `wet_pc_s08` | Land cover, vegetation and wetland classes that are absent from the study basins | Constant across all US and AUS basins |
| `area_fraction_used_for_aggregation`, `country`, `gauge_lat`, `gauge_lon` | Caravan bookkeeping and raw location fields | Metadata (renamed to `region`, `lat`, `lon`) |

## 7. Split and fold variables

`basins.csv` and `fold_roles.csv`.

| Variable | Label | Units |
|---|---|---|
| `block` | Spatial block ID (300 km blocks), `<region>-<n>` | — |
| `fold` | Cross-validation fold the basin is tested in (0–4) | — |
| `train_valid_years` | Years of valid streamflow in the training period | years |
| `test_valid_years` | Years of valid streamflow in the test period | years |
| `usable_train` | Has ≥ 10 valid training years | bool |
| `usable_test` | Has ≥ 5 valid test years | bool |
| `role` | The basin's role in a given fold: `train`, `test`, or buffer (within 100 km of a test basin, so dropped) | — |
| `dist_to_test_km` | Distance to the nearest test basin in that fold | km |
