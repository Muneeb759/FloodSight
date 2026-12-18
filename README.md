# FloodSight
**An AI-Driven Urban Flood Early Warning and Risk Mapping System for Sindh, Pakistan**

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue)](https://python.org)
[![LightGBM](https://img.shields.io/badge/Model-LightGBM-green)](https://lightgbm.readthedocs.io)
[![Folium](https://img.shields.io/badge/Dashboard-Folium-orange)](https://python-visualization.github.io/folium/)
[![License: MIT](https://img.shields.io/badge/License-MIT-7F5AF0)](LICENSE)

> Final Year Project | Dawood University of Engineering and Technology  
> Department of Computer Science | Supervised by Dr. Asma Sanam Larik

---

## What Is FloodSight?

FloodSight is a geospatial + machine learning system that monitors urban flood risk across 14 major cities in Sindh. It does **not** claim to predict floods deterministically. Instead, it combines satellite rainfall data, terrain features, and a trained ML model to generate **risk escalation levels** that support emergency decision-making.

The system covers 98 urban grid cells at 0.1° (~10km) resolution and is validated against UNOSAT SAR-derived flood extents from the 2022 Pakistan floods.

---

## Key Results

| Metric | Value |
|---|---|
| Best Model | LightGBM |
| Test F1 Score | **82.7%** |
| Test AUC-ROC | **89.2%** |
| Test Accuracy | 80.4% |
| Improvement over best baseline | +16.7% F1 |
| Cities covered | 14 |
| Urban grid cells | 98 |
| Training data | 36,064 rows (2015, 2018, 2020) |
| Test year | 2022 (held out) |

---

## System Components

### 1. Urban Grid Mask
- 98 urban cells across 14 Sindh cities using city-specific circular buffers
- Built on NASA GPM IMERG 0.1° grid

### 2. Feature Engineering
| Feature | Description |
|---|---|
| `peak_mmhr` | Max 30-min rainfall intensity per day |
| `daily_total_mm` | Total daily rainfall |
| `rolling_3day_mm` | 3-day cumulative rainfall |
| `rolling_7day_mm` | 7-day cumulative rainfall (most predictive) |
| `p95_exceedance` | Whether cell exceeded its own P95 threshold |
| `elevation_m` | Mean cell elevation (Copernicus DEM) |
| `elevation_std` | Terrain roughness |
| `slope_deg` | Mean slope |

### 3. ML Model (LightGBM)
- Trained with PyCaret AutoML + SMOTE for class imbalance
- 5-fold stratified cross-validation
- Temporal holdout: 2022 as unseen test year

### 4. Spatial Validation (UNOSAT)
- UNOSAT FL20220808PAK SAR-derived flood shapefile used as independent validation overlay
- Model flagged High-risk districts on Aug 30, 2022 → confirmed by UNOSAT Sentinel-1 analysis

### 5. Interactive Dashboard
- Built with Folium + Chart.js
- Layers: district risk choropleth, flood susceptibility, SAR extents, OSM infrastructure (hospitals, schools, police)
- Demo date: August 30, 2022

---

## Data Sources

| Dataset | Source | Usage |
|---|---|---|
| GPM IMERG V07B (30-min) | NASA GES DISC | Rainfall features |
| Copernicus DEM (30m) | ESA | Terrain features |
| Sentinel-1 SAR GRD | ESA via GEE | Visual flood extent mapping |
| UNOSAT FL20220808PAK | UNOSAT HDX | Spatial validation |
| WorldPop 2020 | University of Southampton | Population exposure |
| OpenStreetMap | Geofabrik Pakistan | Infrastructure exposure |
| GADM v4.1 | GADM | Administrative boundaries |

---

## Project Structure

```
FloodSight/
├── data/
│   ├── Datasets larger than 100gb (skipped)
├── models/
│   └── best_model.pkl                  # Trained LightGBM
├── notebooks/
│   ├── 01_urban_mask.ipynb
│   ├── 02_imerg_analysis.ipynb
│   ├── 03_imerg_features.ipynb
│   ├── 04_dem_analysis_and_features.ipynb
│   ├── 05_sar_analysis.ipynb
│   ├── 06_master_dataset.ipynb
│   ├── 07_model_training.ipynb
│   ├── 08_unosat_validation.ipynb
│   └── 10_dashboard.ipynb
└── outputs/
    └── floodsight_dashboard.html       # Main demo (open in browser)
```

---

## Quickstart

### Requirements
```bash
pip install lightgbm pycaret folium rioxarray earthaccess geopandas pandas numpy matplotlib
```

### Run the Dashboard
The dashboard is self-contained — no server needed.
```bash
# Just open in any browser
open outputs/floodsight_dashboard.html
```

### Reproduce Model Training
```bash
jupyter notebook notebooks/07_model_training.ipynb
```

### Download IMERG Data
IMERG granules require a free NASA Earthdata account.
```bash
# Configure credentials first
earthaccess.login()
# Then run notebook 02
jupyter notebook notebooks/02_imerg_analysis.ipynb
```

---

## Design Decisions & Limitations

**Why IMERG instead of rain gauges?**  
Sindh has no dense rain gauge network. IMERG provides consistent 30-min coverage across all 14 cities, despite known 2–3× underestimation of urban peaks.

**Why not use SAR for ML labels?**  
Sentinel-1 median composites over 2-month windows showed paradoxical positive backscatter change during flood periods (vegetation growth + urban double-bounce effect). SAR is used for visual mapping only.

**Why 5mm/hr flood threshold (not 10mm/hr)?**  
IMERG underestimates by 2–3×. 5mm/hr IMERG ≈ 15mm/hr actual — consistent with Karachi drainage failure thresholds.

**Key limitations to be aware of:**
- 10km resolution cannot predict neighbourhood-level risk
- No hydrodynamic or drainage network modeling
- Dashboard currently uses historical 2022 data, not a live IMERG feed
- SAR revisit (6–12 days) limits real-time flood detection

---

## Team

- **Muhammad Muneeb**
- **Serena Khan**
- **Supervisor:** Dr. Asma Sanam Larik, Assistant Professor, Dawood University

---

## Academic Use

This project is submitted as a Final Year Project (FYP-2) at Dawood University of Engineering and Technology, 2026. If you reference this work, please cite accordingly.

## License

The code is released under the [MIT License](LICENSE).
