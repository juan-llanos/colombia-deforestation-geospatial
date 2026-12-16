# Data

None of the data is included in the repository. The Hansen rasters weigh 2.4 GB, the municipal boundaries alone are 100 MB after processing, and everything can be regenerated from the original sources.

## Sources

| Source | Licence and terms | Obtained by |
|---|---|---|
| Hansen, M. C. et al. (2013), Global Forest Change v1.13, University of Maryland | CC BY 4.0 | Notebook 01, from `storage.googleapis.com/earthenginepartners-hansen/GFC-2025-v1.13/` |
| DANE, Marco Geoestadístico Nacional 2025, municipal level (WGS84) | DANE open data, cite the source | Manual download from the [DANE geoportal](https://geoportal.dane.gov.co) |
| Decreto 893 of 2017, list of PDET municipalities, as reproduced in Annex 3 of a 2017 Colciencias call | Public document | Notebook 01, from minciencias.gov.co |
| IDEAM, Sistema de Monitoreo de Bosques y Carbono | Official figures, cite the source | Typed in notebook 02 from published reports, with the source of each year |

## How to regenerate it

1. From the DANE geoportal, choose the group "Marco Geoestadístico Nacional - MGN Versión 2025 (WGS84)", the document "Versión MGN2025-Nivel Municipio" and the Geopackage format. Unzip it into `data/raw/mgn/`. This is the only manual step, because the portal works through a web form.
2. Run the notebooks in order from the `notebooks/` folder:

| Notebook | Creates | First run |
|---|---|---|
| `01_data_acquisition` | `raw/hansen/`, `raw/pdet/`, `raw/download_log.csv`, `processed/municipalities.gpkg`, `processed/pdet_municipalities.csv` | download time for 2.4 GB (1.5 minutes on my connection) |
| `02_raster_processing` | `raw/ideam/`, `processed/checkpoints/`, `municipal_forest.parquet`, `forest_panel.parquet` | about 2.5 minutes |
| `03_spatial_patterns` | `municipal_spatial.parquet` | a minute or two |
| `04_spatiotemporal_dynamics` | `municipal_dynamics.parquet`, `qgis_layers.gpkg` | a minute or two |

Downloads skip any file that is already complete on disk, and notebook 02 reuses the per-tile checkpoints, so later runs are much faster. UMD publishes a new Hansen version every year; changing `HANSEN_VERSION` in notebooks 01 and 02 moves the project to it, and the numbers will change slightly because UMD reprocesses recent years.

## What ends up in this folder

```
data/
├── raw/
│   ├── mgn/                                   # DANE municipal boundaries (manual download)
│   ├── hansen/                                # 12 GeoTIFFs: lossyear and treecover2000 for 6 tiles
│   ├── pdet/anexo3_lista_municipios_pdet.pdf  # source of the PDET list
│   ├── ideam/ideam_national_deforestation.csv # official national figures 2013-2025, with source document and URL per year
│   └── download_log.csv                       # URL, size, status and save time of every download
└── processed/
    ├── municipalities.gpkg                    # 1,122 units, clean columns, EPSG:4326
    ├── pdet_municipalities.csv                # 170 PDET municipalities with DIVIPOLA code and subregion
    ├── checkpoints/                           # per-tile zonal sums from notebook 02
    ├── municipal_forest.parquet               # land and forest in 2000 per municipality
    ├── forest_panel.parquet                   # municipality × year, 2001-2025
    ├── municipal_spatial.parquet              # period summaries and LISA labels (notebook 03)
    ├── municipal_dynamics.parquet             # pre/post rates, hotspot transitions, trends (notebook 04)
    └── qgis_layers.gpkg                       # results and PDET outline for the QGIS map (notebook 04)
```

## Schema of `forest_panel.parquet`

One row per municipality and year, 28,050 rows (1,122 units × 25 years). Every column exists at two forest thresholds, 30% and 50% canopy cover in 2000 (`_tc30`, `_tc50`).

| Column | Description |
|---|---|
| `mpio_code` | DIVIPOLA code, five characters as text (`05001`) |
| `year` | 2001 to 2025 |
| `loss_ha_tc30` | hectares of 2000 forest lost that year |
| `forest_start_ha_tc30` | hectares of 2000 forest still standing at the start of the year |
| `loss_rate_tc30` | `loss_ha / forest_start_ha`, empty when there is no forest left |

Hansen records no regrowth after 2012, so `forest_start_ha` is the part of the 2000 forest still standing, not the total forest of that year.
