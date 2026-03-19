## Project Overview

This repository contains the analysis and modelling work for the dissertation:

**Comparative Analysis of Traditional and Hybrid Forecasting Models for University Electricity Consumption: A COVID-19 Structural Break Perspective**

- **Author**: Ouma, Walter A. Oyugi  
- **Institution**: Strathmore University, Nairobi, Kenya  
- **Target variable**: `Active power(+)(kW)` (hourly KPLC smart-meter imports)  
- **Period**: April 2016 – October 2021  

The core work is in the notebook `Thesis_walter_march_2.ipynb`, which implements the full data pipeline, structural-break analysis, model fitting, and evaluation.

---

## Key Analysis Stages (Notebook)

- **Stage 2–4**: Data ingestion and timestamp correction (rebuilds a continuous hourly timeline, flags outages).  
- **Stage 7–9**: Physics-aware missing-value imputation (enforces \( P = V I \cos\phi \), seasonal medians, short-gap interpolation, and final physical clipping).  
- **Stage 6 & EDA figures**: Seasonality analysis (daily/weekly profiles, holidays and academic breaks, ADF stationarity tests).  
- **Stage 12**: Structural break detection (ADF, CUSUM, Chow) with COVID break at **1 March 2020**.  
- **Stage 11, 13–21**: Baseline ARIMAX with Fourier + calendar exogenous regressors and hybrid **LSTM-ARIMA** and **SVM-ARIMA** on residuals; separate Test A (normal) and Test B (COVID disruption) holdouts.  
- **Stage 17**: Expanding-window cross-validation for ARIMAX (pre-COVID only).  
- **Stage 20–21 + Phase 1 plots**: Comparison of ARIMAX vs LSTM-ARIMA vs SVM-ARIMA, RMSE/MAE and Diebold–Mariano tests.  
- **Phase 2 (Strategies 0–3)**: COVID contamination mitigation strategies (No Mitigation, Exclusion, Synthetic Replacement, LSTM Imputation) evaluated on the common recovery-period holdout (July–October 2021).  
- **Ljung–Box diagnostics**: Residual autocorrelation checks for ARIMAX (supports hybrid modelling on residuals).  

COVID disruption is treated as **March 2020 – January 2021**, with **February 2021 onwards** as the recovery period.

---

## Generated Outputs and Figures

These PNGs are the main outputs to use in the dissertation and dashboard:

- **`eda_full_series.png`**  
  - Full-series plot of `Active power(+)(kW)` with key dates (COVID onset, academic breaks) marked.  
  - Use in Chapter 3/6 to visually introduce the data and show the COVID-level shift.

- **`eda_seasonality_profiles.png`**  
  - Daily, weekly, and monthly average profiles.  
  - Use to motivate Fourier + calendar regressors.

- **`eda_missing_values.png`**  
  - Missingness before/after imputation, by variable and over time.  
  - Supports the description of the imputation methodology.

- **`phase1_baseline_results.png`**  
  - Test A (normal) and Test B (COVID disruption) forecast plots for ARIMAX, LSTM-ARIMA, SVM-ARIMA.  
  - Use to discuss degradation under COVID and hybrid improvements.

- **`phase2_mitigation_strategies.png`**  
  - Visual comparison of the four strategies’ training windows and their effect on the recovered period.  
  - Helps explain why No Mitigation remains best.

- **`phase2_forecast_plots.png`**  
  - Recovery-period forecasts for each strategy × model combination.  
  - Use to show that all strategies underperform the No Mitigation baseline.

- **`phase2_performance_bars.png`**  
  - Bar charts of RMSE/MAE across all 12 model–strategy combinations.  
  - Primary figure for the mitigation-strategy discussion (Chapter 5/6).

---

## Summary of Main Findings (for Writing)

- **Baseline comparison (Phase 1)**:  
  - Under normal conditions (Test A), **LSTM-ARIMA** outperforms ARIMAX and SVM-ARIMA (lower RMSE/MAE, supported by Diebold–Mariano tests).  
  - During the COVID disruption (Test B), all models degrade, but LSTM-ARIMA remains the most accurate.

- **Structural break**:  
  - ADF stationarity with significant **CUSUM** and **Chow** test results confirms a structural break at **1 March 2020**.

- **Mitigation strategies (Phase 2)**:  
  - None of the three strategies (Exclusion, Synthetic, LSTM Impute) improves on the **No Mitigation** baseline when evaluated on July–October 2021.  
  - The best overall combination remains **LSTM-ARIMA trained on contaminated data**, suggesting the COVID shock was transient and the system largely reverted by the recovery period.

Use this section as a checklist when drafting Chapters 3, 5, and 6.

---

## Suggested Folder Structure for the Dashboard

When you start building the Django-based dashboard, a clean structure under `Thesis/` could be:

- `Thesis_walter_march_2.ipynb` — all analysis and modelling.  
- `models/` — serialised model artefacts for deployment (e.g. `arimax.pkl`, `lstm_arima.h5`, scalers).  
- `figures/` — move all PNGs here (`eda_*.png`, `phase1_*.png`, `phase2_*.png`).  
- `dashboard/` — Django project for the web dashboard:
  - `manage.py`  
  - `dashboard_project/` (settings, urls, wsgi)  
  - `energy_app/` (views, urls, templates, static JS/CSS)  

The Django dashboard will:

- Load the final ARIMAX and/or LSTM-ARIMA models from the `models/` directory.  
- Provide pages for:  
  - **Overview** – show key figures (`phase1_baseline_results.png`, `phase2_performance_bars.png`).  
  - **Interactive Forecast** – user selects a date range/future horizon; the app calls the trained model and returns plots and numeric forecasts.  
  - **COVID Analysis** – side-by-side visualisation of normal vs COVID vs recovery forecasts.

This repository is now ready for the dashboard implementation and for drafting the dissertation chapters.

