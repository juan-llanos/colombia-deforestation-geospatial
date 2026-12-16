# Deforestation After the Peace Agreement in Colombia

Where has Colombia lost its forest since 2011, how did that map change after the 2016 peace agreement with the FARC, and how much of the change can be attributed to the post-conflict period in the territories the war had marked? This project answers those questions with satellite data processed from the raw pixels, spatial statistics and a difference-in-differences design.

## Summary

- **Data:** Hansen Global Forest Change v1.13 (30 m satellite rasters, 2001-2025) summarised over the 1,122 municipal units of DANE's geostatistical frame, with the 170 PDET municipalities of Decreto 893 of 2017 as the treatment group.
- **Validation:** the national loss series tracks IDEAM's official deforestation figures (correlation of 0.86 in levels and 0.80 in year-to-year changes), and the rasterised municipal areas match DANE's official areas to within 0.04% nationally.
- **Where:** loss is extremely concentrated. 28 municipalities account for half of all forest lost in 2011-2025. PDET municipalities cover 34% of the land and held 40% of the forest standing in 2011, but lost 68% of the total.
- **When:** after the agreement, new deforestation hotspots appeared along the Amazon frontier (Meta, Guaviare, Caquetá). 20 of the 47 new hotspots are PDET municipalities; only 1 of the 28 that stopped being a hotspot is.
- **Causal estimate:** averaged over 2017-2025, the loss rate in PDET municipalities was 0.15 points a year higher than the comparison group implies (p = 0.006 with errors clustered by department), while the effect on hectares lost, +12%, is not statistically significant (95% CI -2% to +29%). The effect was temporary: it is concentrated in 2017-2022 (+20% in hectares, +0.23 points in the rate) and gone from 2023. It is also concentrated in space: Macarena–Guaviare (+79%) is the only PDET subregion with an effect that survives a correction for multiple testing.

![Deforestation hotspots before and after the 2016 peace agreement](outputs/figures/qgis_hotspot_transitions.png)

**[Open the interactive map](https://juan-llanos.github.io/colombia-deforestation-geospatial/outputs/maps/deforestation_map.html)**: loss by municipality, change in the loss rate after 2017 and hotspot transitions, with the PDET boundary.

## The questions

1. Where is Colombia losing its forest, and is the loss spatially clustered?
2. Did the geography of deforestation change after the 2016 peace agreement?
3. How much of the post-agreement change in PDET municipalities can be read as an effect of the post-conflict period, and how robust is that reading?

## Data

| Source | What it provides | How it was obtained |
|---|---|---|
| Hansen et al. / University of Maryland, Global Forest Change v1.13 | Tree cover in 2000 and year of forest loss, 2001-2025, at 0.00025° (about 28 m) | Six 10° × 10° tiles per layer, located and downloaded by code (2.4 GB) |
| DANE, Marco Geoestadístico Nacional 2025 | Municipal boundaries and DIVIPOLA codes | Downloaded by hand from the DANE geoportal |
| Decreto 893 of 2017, as reproduced in Annex 3 of a 2017 Colciencias call | The 170 PDET municipalities in 16 subregions | PDF parsed with `pdfplumber` and matched to DIVIPOLA codes |
| IDEAM, Sistema de Monitoreo de Bosques y Carbono | Official national deforestation, 2013-2025 | Typed from published reports, with the source of each year |

Forest means at least 30% canopy cover in 2000, close to the Global Forest Watch default (which is strictly above 30%; the difference is only the pixels at exactly 30%); every result is also computed at 50%. Loss is counted only inside pixels that were forest in 2000. The analysis starts in 2011, the first year Hansen processed with its updated loss model; earlier years are not directly comparable.

## Approach

| Notebook | What it does |
|---|---|
| [`01_data_acquisition`](notebooks/01_data_acquisition.ipynb) | Checks the DANE boundaries, parses the PDET list and matches each municipality to its code, works out which Hansen tiles cover Colombia and downloads them |
| [`02_raster_processing`](notebooks/02_raster_processing.ipynb) | Rasterises the municipalities over the Hansen grid, computes geodesic pixel areas and adds up forest and loss by municipality and year; validates against DANE and IDEAM |
| [`03_spatial_patterns`](notebooks/03_spatial_patterns.ipynb) | Maps forest, loss and loss rates, measures concentration, and tests for spatial autocorrelation with Moran's I and LISA |
| [`04_spatiotemporal_dynamics`](notebooks/04_spatiotemporal_dynamics.ipynb) | Compares PDET and non-PDET before and after 2017, tracks how hotspots moved, tests municipal trends with Mann-Kendall and builds the interactive map |
| [`05_causal_did`](notebooks/05_causal_did.ipynb) | Event study and difference-in-differences with municipality and year fixed effects, robustness checks, a placebo and heterogeneity by subregion |

A few decisions shaped the results:

- **Raw pixels, official boundaries.** Instead of using pre-aggregated statistics on international boundaries, I processed the 30 m rasters over DANE's municipalities. The pixel area is computed on the WGS84 ellipsoid row by row: a nominal 30 × 30 m pixel would have inflated every area by 17-18%.
- **Rates need a denominator.** Loss rates are computed only for the 1,083 municipalities with at least 1,000 ha of forest. Of the 39 units left out, 37 have less forest than that (together 0.02% of the national loss, none of them PDET) and the other two are the islands of San Andrés and Providencia, which have no neighbours for the spatial tests.
- **Multiple testing.** LISA runs one test per municipality, so the cluster maps use a false discovery rate correction. It cut the number of municipalities labelled as clustered from 425 to 272.
- **Python for the analysis, QGIS for the cartography.** Every number comes from the notebooks. Notebook 04 exports the results as a GeoPackage, and the main map was composed in QGIS (`outputs/qgis/hotspot_map.qgz`) with a legend, scale bar, north arrow and source note.
- **A failed pre-trend test, taken seriously.** On 2011-2025 the PDET and non-PDET groups were not moving in parallel before the agreement (p < 0.001). The divergence sits in 2011-2012, when Landsat 7, with its scan-line fault, was the only input and 2012 had the fewest images of the whole series; under-detection is most likely then, and in cloudy PDET regions. Landsat 8 enters the product in 2013, according to UMD's usage notes. The main analysis uses 2013-2025, where the pre-trend test passes (p = 0.85 for hectares, p = 0.12 for rates). This choice was made after seeing the data, so both windows are reported.

## Results

### Validation against IDEAM

![Hansen national loss against IDEAM official deforestation](outputs/figures/02_national_loss_vs_ideam.png)

The two series rise in 2016, peak in 2017 and reach their lowest point in 2023. Hansen records 1.1 to 2.5 times what IDEAM reports, because it counts any loss of tree canopy (plantation harvests, fires, degradation) and not only the conversion of natural forest.

### Where the forest is lost

![Forest cover, loss in hectares and loss rate](outputs/figures/03_forest_loss_maps.png)

In hectares, the loss is dominated by the large Amazon and Orinoco municipalities. In rates, the fastest losses relative to the forest left are in the Caribbean lowlands and the middle Magdalena valley, where part of the signal is probably tree-cover turnover rather than deforestation in IDEAM's sense. Loss rates are strongly clustered in space (Moran's I = 0.71 on the log of the rate and 0.58 on the raw rate, with 145 hotspot and 127 coldspot municipalities after the FDR correction), and the hotspots overlap only partly with the PDET group: 41% of them are PDET.

### What changed after the agreement

The average annual loss rate in PDET municipalities went from 0.41% in 2011-2016 to 0.65% in 2017-2025, and from 0.15% to 0.18% elsewhere. The shift was broad: 69% of PDET municipalities lost forest faster after the agreement, against 37% of the rest.

### Causal estimate

![Event study, 2013-2025](outputs/figures/05_event_study.png)

| Specification (2013-2025) | Hectares lost (PPML) | Loss rate (OLS) |
|---|---|---|
| 2017-2025, single coefficient | +12% (95% CI -2% to +29%, p = 0.10) | **+0.15 pp (p < 0.001; p = 0.006 clustered by department)** |
| 2017-2022 | +20% (+4% to +39%, p = 0.01) | +0.23 pp (p < 0.001; p = 0.002 clustered by department) |
| 2023-2025 | -9% (not significant) | -0.01 pp (not significant) |

The 2017-2025 coefficient is the one fixed in advance. The split at 2023 comes from the event study itself, so the two phase rows describe the shape of the effect rather than test it.

In 2016-2017 the loss rate jumps in PDET municipalities while the hectares model shows no gap. Those were the years of a national peak that roughly doubled loss everywhere, and a proportional and an additive model read that shock differently. The data cannot settle which reading is right for those two years.

**Robustness.** The placebo (-3%, p = 0.58) and the 50% canopy definition (+12%) behave as expected. Dropping non-PDET neighbours raises the estimate to +18%, consistent with spillovers into the comparison group. But the effect on hectares disappears when PDET and non-PDET municipalities are compared only within the same department, and when the ten largest losers are excluded.

![Effect by PDET subregion](outputs/figures/05_heterogeneity_subregion.png)

**By subregion,** Macarena–Guaviare stands alone (+79%, 95% CI +47% to +117%), and it is the only one of the 16 subregions that remains significant after a false discovery rate correction. Most subregions sit near zero. Chocó, the Nariño Pacific and Sur de Córdoba have raw p-values below 0.05 but do not survive the correction.

### What I conclude

The agreement was followed by a burst of deforestation in a specific part of the former FARC territory, the Macarena–Guaviare frontier, which lasted about six years and faded from 2023. It was not a PDET-wide effect, and a design that compares PDET with non-PDET municipalities cannot separate the PDET designation from the frontier departments that contain it, or say which part of the post-conflict bundle (the FARC's withdrawal, the groups that filled the vacuum, land grabbing, cattle ranching) drove it.

## Limitations

- **Selection into treatment.** PDET municipalities were chosen for reasons tied to the outcome. Fixed effects and the pre-trend test address the obvious version of this, not a shock that hit only PDET territory after 2017 for unrelated reasons.
- **The window and the phases were chosen after looking.** The move to 2013-2025 rests on a documented sensor problem, but both windows are reported so the reader can judge. The 2017-2022 / 2023-2025 split also comes from the event study, which is why the summary leads with the 2017-2025 coefficient.
- **Tree-cover loss is not deforestation.** Hansen's gap with IDEAM widened after 2016; year fixed effects absorb the national part of that change, not a part concentrated in PDET territory.
- **Map-based areas.** The hectares are added-up pixel areas, and UMD advises against using pixel counts for definitive area estimates (sample-based estimation is the standard for that). They are fit for comparing places and periods, as this project does, not as official figures.
- **Spatial dependence.** Municipalities are spatially correlated. Clustering by department widens the intervals: the hectares estimate goes to p = 0.28, while the rate estimate holds (p = 0.006). With 32 department clusters, a wild cluster bootstrap would be the stricter test.
- **No monotonic trends at the municipal level.** After the FDR correction, the Mann-Kendall test finds no municipality with a significant trend over 2011-2025, partly because the typical series rises and then falls.

## Project structure

```
├── .github/workflows/
│   └── tests.yml         # runs the unit tests on every push
├── data/
│   ├── raw/              # Hansen tiles, DANE boundaries, PDET annex, IDEAM figures (not versioned)
│   ├── processed/        # municipal tables, panel and checkpoints (not versioned)
│   └── README.md         # sources, licences and how to regenerate the data
├── notebooks/
│   ├── 01_data_acquisition.ipynb
│   ├── 02_raster_processing.ipynb
│   ├── 03_spatial_patterns.ipynb
│   ├── 04_spatiotemporal_dynamics.ipynb
│   └── 05_causal_did.ipynb
├── outputs/
│   ├── figures/          # all figures from the notebooks, plus the QGIS map
│   ├── maps/             # interactive Folium map (HTML)
│   ├── qgis/             # QGIS project for the cartographic map
│   └── tables/           # difference-in-differences, robustness and event-study results
├── src/deforestation/    # functions used by the notebooks
│   ├── geo.py            # name normalisation, Hansen tile names, geodesic pixel area
│   ├── pdet.py           # PDET list parsing, department rules, DIVIPOLA matching
│   ├── zonal.py          # zonal sums of forest and loss over a strip of pixels
│   └── panel.py          # municipality-year panel and period loss rates
├── tests/                # unit tests for src/ (pytest)
├── .gitignore
├── LICENSE
├── README.md
├── pyproject.toml        # pytest configuration
├── requirements.txt      # full environment used for the notebooks
├── requirements-ci.txt   # minimal dependencies for the tests
└── run_pipeline.py       # runs the tests and the five notebooks in order
```

## Tests and pipeline

The logic that every result depends on lives in `src/deforestation/` and is imported by the notebooks, so it can be tested on its own. The 37 tests in `tests/` check it against cases whose answer is known in advance: accents and repeated municipality names (Manaure exists in both Cesar and La Guajira), the PDET table rows that the PDF reader skips, the forest and loss sums of a small strip of pixels computed by hand, and pixel areas that must add up to the geodesic area of the cell that contains them.

```bash
pytest                      # unit tests, a few seconds
python run_pipeline.py      # tests, then notebooks 01 to 05 executed in order
```

`run_pipeline.py` executes the notebooks with the same Python interpreter that runs it, so run it with the project environment active (or call that environment's `python` directly). It does not depend on how Jupyter kernels are registered on the machine; `--kernel <name>` uses a registered kernel instead.

GitHub Actions runs the tests on every push (`.github/workflows/tests.yml`). It installs only `requirements-ci.txt`, because the full `requirements.txt` was generated on Windows and includes packages that do not exist on Linux.

## How to reproduce

```bash
conda create -n geo_env python=3.12 -y
conda activate geo_env
pip install -r requirements.txt
```

1. Download the municipal layer of the MGN 2025 from the [DANE geoportal](https://geoportal.dane.gov.co) (group "Marco Geoestadístico Nacional - MGN Versión 2025 (WGS84)", document "Versión MGN2025-Nivel Municipio", Geopackage format) and unzip it into `data/raw/mgn/`.
2. Run `python run_pipeline.py`, or the notebooks one by one in order from the `notebooks/` folder. Notebook 01 downloads 2.4 GB of rasters; notebook 02 processes them in about two and a half minutes and saves a checkpoint per tile. The other notebooks take a few minutes at most.
3. To edit the cartographic map, open `outputs/qgis/hotspot_map.qgz` in QGIS 3. It reads `data/processed/qgis_layers.gpkg`, which notebook 04 creates.

If the figures in `outputs/figures` come out with a black background, VS Code is applying its editor theme to matplotlib. Open the settings (`Ctrl + ,`), search for `jupyter.themeMatplotlibPlots`, turn it off and restart the kernel.

## License

Code under the MIT License (see `LICENSE`). The Hansen Global Forest Change data are published under CC BY 4.0 (Hansen, M. C. et al. 2013, *Science* 342: 850-853; University of Maryland). The municipal boundaries are DANE's Marco Geoestadístico Nacional. Neither is redistributed here: `data/README.md` explains how to obtain them.

## Author

**Juan Llanos** · [GitHub](https://github.com/juan-llanos)
