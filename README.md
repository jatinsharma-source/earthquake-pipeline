# 🌍 Earthquake Prediction Pipeline

[![Python](https://img.shields.io/badge/Python-3.10+-blue)](https://python.org)
[![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-orange)](https://jupyter.org)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.3+-orange)](https://scikit-learn.org)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

End-to-end ML pipeline for predicting major earthquakes (M≥5.0) using USGS seismic data.

---

## 📊 Quick Stats

| Metric | Value |
|--------|-------|
| **Data Source** | USGS Earthquake Catalog API |
| **Date Range** | Jan 2022 – Nov 2026 |
| **Total Records** | 130,378 (cleaned) |
| **Major Quakes (M≥5.0)** | 8,723 (6.69%) |
| **Best Model** | RandomForest (F1: 0.6699) |

---

## 🏗️ Pipeline

```
USGS API → Data Acquisition → Cleaning & Validation → EDA → Feature Engineering → Model Training
(01)           (02)                    (03)              (04)           (04)
```

---

## 📓 Notebooks

| # | Notebook | Purpose |
|---|----------|---------|
| 01 | `01_data_acquisition.ipynb` | Fetch monthly chunks from USGS API → `earthquakes_raw.csv` + SQLite |
| 02 | `02_cleaning_validation.ipynb` | Deduplicate, validate ranges, convert timestamps → `earthquakes_cleaned.csv` |
| 03 | `03_eda.ipynb` | Statistical summaries, geographic maps, temporal trends |
| 04 | `04_feature_engineering.ipynb` | Create features, train models (RF, GB, LR) → `earthquakes_features.csv` + `pipeline_RandomForest.joblib` |

---

## 🚀 Quick Start

### Google Colab (Recommended)
1. Upload `EarthquakeProject` folder to Google Drive
2. Open notebooks in Colab
3. Run first cell to mount Drive, then execute all

### Local
```bash
git clone https://github.com/jatinsharma-source/earthquake-pipeline.git
cd earthquake-pipeline
pip install -r requirements.txt
jupyter notebook
```

---

## 🔬 Key Features Engineered

- **Target**: `is_major` (mag ≥ 5.0)
- **Temporal**: year, month, day, hour, dayofweek
- **Spatial**: region (from place), latitude, longitude
- **Physical**: depth_log = log(1 + depth_km)
- **Context**: `quakes_last_7d` = rolling 7-day count

---

## 📈 Model Results

| Model | Accuracy | Precision | Recall | F1 |
|-------|----------|-----------|--------|-----|
| **RandomForest** | **0.9501** | **0.6015** | **0.7559** | **0.6699** |
| GradientBoosting | 0.9147 | 0.4326 | 0.8808 | 0.5802 |
| LogisticRegression | 0.8868 | 0.3601 | 0.8894 | 0.5126 |

**Top Features**: nst (24.9%), gap (14.5%), latitude (8.7%), longitude (7.4%)

---

## 📁 Project Structure

```
earthquake-pipeline/
├── README.md
├── requirements.txt
├── src/fetch_data.py
├── notebooks/ (01-04)
├── data/processed/ (raw, cleaned, features CSVs)
├── models/pipeline_RandomForest.joblib
└── plots/ (HTML + PNG visualizations)
```

---

## 📊 Visualizations

- Magnitude distribution histogram
- Global earthquake map (20K sample)
- Yearly/monthly trend charts
- Correlation heatmap
- Depth vs Magnitude scatter

---

## 📄 License

MIT License - see [LICENSE](LICENSE)

---

**Built for BCA AI & Data Science Capstone** | [Jatin Sharma](https://github.com/jatinsharma-source)