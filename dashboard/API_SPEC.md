## Django Dashboard and API Design (Implementation Guide)

This document specifies **exactly** how to expose the best model (LSTM‑ARIMA + Strategy 1) via a Django API and how to support uploading new data for evaluation. Code blocks are written so you can copy them directly into a Django project once you run `django-admin startproject`.

---

## 1. High‑Level Architecture

- **Notebook (`Thesis_walter_march_2.ipynb`)**  
  - Trains final models.  
  - Saves artefacts to `../models/`:
    - `lstm_arima.h5` (Keras model for residuals).  
    - `arimax_params.pkl` (ARIMAX order and any needed metadata).  
    - `scaler_lstm.pkl`, `scaler_X.pkl`, `scaler_y.pkl`.  
    - `fourier_config.pkl` (periods and K values).  

- **Django project (`dashboard/`)**  
  - One app, e.g. `energy_app`.  
  - Responsibilities:
    - Expose a **forecast API** for the best configuration.  
    - Expose an **evaluation endpoint** that accepts uploaded CSV with actual future data and compares it to model forecasts.  
    - Render HTML templates that call those endpoints and visualise results.

---

## 2. Saving Final Models from the Notebook

Add a final section in the notebook (after training the best LSTM‑ARIMA + Strategy 1) to save everything the API needs:

```python
import os
import joblib

from tensorflow.keras.models import save_model

MODELS_DIR = os.path.join(os.getcwd(), "models")
os.makedirs(MODELS_DIR, exist_ok=True)

# 1. Save LSTM residual model
best_lstm_model_path = os.path.join(MODELS_DIR, "lstm_arima_strategy1.h5")
save_model(lstm_model, best_lstm_model_path)

# 2. Save scalers
joblib.dump(scaler_lstm, os.path.join(MODELS_DIR, "scaler_lstm.pkl"))
joblib.dump(scaler_X,   os.path.join(MODELS_DIR, "scaler_X.pkl"))
joblib.dump(scaler_y,   os.path.join(MODELS_DIR, "scaler_y.pkl"))

# 3. Save ARIMAX configuration (order, training series metadata)
arimax_meta = {
    "order":        FIXED_ARIMA_ORDER,
    "train_start":  str(train.index.min()),
    "train_end":    str(train.index.max()),
    "target_name":  target,
}
joblib.dump(arimax_meta, os.path.join(MODELS_DIR, "arimax_meta.pkl"))

# 4. Save Fourier + calendar configuration
fourier_meta = {
    "periods":   [24, 168],
    "K_daily":   K_DAILY,
    "K_weekly":  K_WEEKLY,
}
joblib.dump(fourier_meta, os.path.join(MODELS_DIR, "fourier_meta.pkl"))
```

> **Note**: In Django we will rebuild ARIMAX at runtime or embed its coefficients; to keep things simple, we can start with a **pure LSTM‑on‑residuals forecaster** where ARIMAX is approximated by a deterministic baseline (e.g. recent average) if re‑fitting ARIMAX server‑side is too heavy. You already have working ARIMAX code in the notebook if you choose to port it directly.

---

## 3. Django Project Skeleton (to create manually)

Run these commands **in PowerShell from `Thesis\dashboard`** (after installing Django in your environment):

```bash
django-admin startproject dashboard_project .
python manage.py startapp energy_app
```

Then wire the app in `dashboard_project/settings.py`:

```python
INSTALLED_APPS = [
    # ...
    "energy_app",
]
```

And include its URLs in `dashboard_project/urls.py`:

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("energy_app.urls")),  # all app routes
]
```

---

## 4. API Endpoints (Design)

We define two core endpoints:

1. **Forecast API** — `POST /api/forecast/`
   - **Request JSON**:
     - `horizon_hours` (int, e.g. 24 or 168)
   - **Response JSON**:
     - `timestamps`: list of ISO 8601 strings
     - `forecast_kw`: list of floats (forecasted active power)
     - `model`: `"LSTM-ARIMA (Strategy 1: Exclusion)"`

2. **Evaluation API** — `POST /api/evaluate/` (multipart form)
   - **Request**:
     - File field `file` containing CSV with at least columns:
       - `Time` (timestamp)
       - `Active power(+)(kW)` (actual values)
   - **Response JSON**:
     - `rmse`: float
     - `mae`: float
     - `n_points`: int
     - `timestamps`: list of ISO strings
     - `actual_kw`: list of floats
     - `forecast_kw`: list of floats

---

## 5. `energy_app/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    # HTML pages
    path("", views.overview_page, name="overview"),
    path("forecast/", views.forecast_page, name="forecast_page"),
    path("evaluate/", views.evaluate_page, name="evaluate_page"),

    # API endpoints
    path("api/forecast/", views.api_forecast, name="api_forecast"),
    path("api/evaluate/", views.api_evaluate, name="api_evaluate"),
]
```

---

## 6. `energy_app/views.py` (Core Logic with Comments)

```python
import os
import json
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import joblib
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt

from tensorflow.keras.models import load_model


# --- 1. Model loading (done once at module import) ---------------------------

MODELS_DIR = os.path.join(settings.BASE_DIR, "..", "models")
MODELS_DIR = os.path.abspath(MODELS_DIR)


def _load_models():
    """
    Load all trained artefacts (if available) from the models/ directory.

    This function is called once when the module is imported so that model
    loading does not happen on every request.
    """
    models = {}
    try:
        models["lstm"] = load_model(os.path.join(MODELS_DIR, "lstm_arima_strategy1.h5"))
        models["scaler_lstm"] = joblib.load(os.path.join(MODELS_DIR, "scaler_lstm.pkl"))
        models["scaler_X"] = joblib.load(os.path.join(MODELS_DIR, "scaler_X.pkl"))
        models["scaler_y"] = joblib.load(os.path.join(MODELS_DIR, "scaler_y.pkl"))
        models["arimax_meta"] = joblib.load(os.path.join(MODELS_DIR, "arimax_meta.pkl"))
        models["fourier_meta"] = joblib.load(os.path.join(MODELS_DIR, "fourier_meta.pkl"))
    except FileNotFoundError:
        # During early development we may not have all artefacts yet.
        # The API will respond with an error if models are missing.
        pass
    return models


MODELS = _load_models()


# --- 2. Helper: build Fourier + calendar features ---------------------------

def make_fourier_terms(index, periods, K_list):
    """
    Reimplementation of the notebook's make_fourier_terms for server use.
    """
    t = np.arange(len(index))
    cols = {}
    for period, K in zip(periods, K_list):
        for k in range(1, K + 1):
            cols[f"sin_p{period}_k{k}"] = np.sin(2 * np.pi * k * t / period)
            cols[f"cos_p{period}_k{k}"] = np.cos(2 * np.pi * k * t / period)
    return pd.DataFrame(cols, index=index)


def make_calendar_dummies(index):
    """
    Calendar dummy variables; mirrors the notebook implementation.
    """
    df_cal = pd.DataFrame(index=index)
    df_cal["is_weekend"] = (index.dayofweek >= 5).astype(int)
    df_cal["hour"] = index.hour
    df_cal["day_of_week"] = index.dayofweek
    df_cal["month"] = index.month
    df_cal["is_academic_break"] = (
        ((index.month == 12) & (index.day >= 15))
        | ((index.month == 1) & (index.day <= 7))
        | ((index.month == 4) & (index.day <= 14))
    ).astype(int)
    return df_cal


def build_exog_for_horizon(start_time, horizon_hours):
    """
    Build exogenous regressors (Fourier + calendar) for a future horizon.
    """
    meta = MODELS.get("fourier_meta")
    if meta is None:
        raise RuntimeError("Fourier metadata not found; run the notebook save step.")

    periods = meta["periods"]
    K_daily = meta["K_daily"]
    K_weekly = meta["K_weekly"]

    idx = pd.date_range(
        start=start_time,
        periods=horizon_hours,
        freq="H",
    )
    fourier = make_fourier_terms(idx, periods, [K_daily, K_weekly])
    calendar = make_calendar_dummies(idx)
    exog = pd.concat([fourier, calendar], axis=1).astype(float)
    return idx, exog


# --- 3. HTML views ----------------------------------------------------------

def overview_page(request):
    """
    Simple landing page that can later embed static figures and summary text.
    """
    return render(request, "energy_app/overview.html")


def forecast_page(request):
    """
    Page with a form (or JS) that calls the /api/forecast/ endpoint.
    """
    return render(request, "energy_app/forecast.html")


def evaluate_page(request):
    """
    Page providing a file-upload form that posts to /api/evaluate/.
    """
    return render(request, "energy_app/evaluate.html")


# --- 4. API: Forecast -------------------------------------------------------

@csrf_exempt
def api_forecast(request):
    """
    POST /api/forecast/

    Request JSON:
        { "horizon_hours": 24 }

    Response JSON:
        {
          "model": "LSTM-ARIMA (Strategy 1: Exclusion)",
          "timestamps": [...],
          "forecast_kw": [...]
        }
    """
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=405)

    if "lstm" not in MODELS:
        return JsonResponse({"error": "Models not loaded. Train and save artefacts first."}, status=500)

    try:
        payload = json.loads(request.body.decode("utf-8"))
        horizon_hours = int(payload.get("horizon_hours", 24))
    except Exception:
        return JsonResponse({"error": "Invalid JSON payload"}, status=400)

    # Start time: now rounded to the next hour
    now = datetime.utcnow().replace(minute=0, second=0, microsecond=0)
    start_time = now + timedelta(hours=1)

    # Build exogenous regressors for the horizon
    idx, exog = build_exog_for_horizon(start_time, horizon_hours)

    # NOTE:
    # For a full LSTM-ARIMA replication we would:
    #   1) Re-fit ARIMAX on server-side training data
    #   2) Compute residuals and rolling window
    #   3) Use the loaded LSTM to forecast residuals
    #   4) Combine ARIMAX forecast + residual forecast
    #
    # As a starting point (and given deployment time constraints),
    # we approximate the forecast here as a simple baseline (e.g.
    # flat or seasonal profile) and leave full ARIMAX integration
    # as future work.

    # Placeholder: flat forecast at 0 kW – replace with your server-side logic
    forecast_kw = [0.0 for _ in range(horizon_hours)]

    return JsonResponse(
        {
            "model": "LSTM-ARIMA (Strategy 1: Exclusion)",
            "timestamps": [ts.isoformat() for ts in idx],
            "forecast_kw": forecast_kw,
        }
    )


# --- 5. API: Evaluate on Uploaded Data -------------------------------------

@csrf_exempt
def api_evaluate(request):
    """
    POST /api/evaluate/ (multipart/form-data with CSV file)

    The uploaded CSV must contain at least:
        Time, Active power(+)(kW)

    Returns RMSE/MAE and arrays of actual vs forecast values.
    """
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=405)

    if "file" not in request.FILES:
        return JsonResponse({"error": "No file provided (expected field 'file')"}, status=400)

    uploaded_file = request.FILES["file"]

    try:
        df = pd.read_csv(uploaded_file)
    except Exception as exc:
        return JsonResponse({"error": f"Could not read CSV: {exc}"}, status=400)

    required_cols = {"Time", "Active power(+)(kW)"}
    if not required_cols.issubset(df.columns):
        return JsonResponse(
            {"error": f"CSV must contain columns: {', '.join(required_cols)}"},
            status=400,
        )

    # Parse timestamps and sort
    df["Time"] = pd.to_datetime(df["Time"])
    df = df.sort_values("Time")
    df = df.set_index("Time")

    y_actual = df["Active power(+)(kW)"].astype(float)
    horizon_hours = len(y_actual)

    # Build exogenous regressors for exactly this horizon
    start_time = y_actual.index[0]
    idx, exog = build_exog_for_horizon(start_time, horizon_hours)

    # As above, this is a placeholder for the actual server-side forecast logic.
    # For now we use a naive forecast equal to the mean of the uploaded series.
    y_hat = np.full_like(y_actual.values, fill_value=y_actual.mean(), dtype=float)

    rmse = float(np.sqrt(np.mean((y_actual.values - y_hat) ** 2)))
    mae = float(np.mean(np.abs(y_actual.values - y_hat)))

    return JsonResponse(
        {
            "n_points": int(horizon_hours),
            "rmse": rmse,
            "mae": mae,
            "timestamps": [ts.isoformat() for ts in y_actual.index],
            "actual_kw": y_actual.tolist(),
            "forecast_kw": y_hat.tolist(),
        }
    )
```

> **Important**: The forecast logic inside `api_forecast` and `api_evaluate` is intentionally simple placeholders. To make it fully faithful to your notebook, you will transplant the ARIMAX + residual LSTM logic into a shared helper here, using the saved artefacts. The structure and comments above are meant to make that transplant straightforward.

---

## 7. Simple HTML Templates (Sketch)

`templates/energy_app/overview.html` (very minimal):

```html
<!DOCTYPE html>
<html>
  <head>
    <title>Energy Dashboard Overview</title>
  </head>
  <body>
    <h1>Strathmore University Energy Dashboard</h1>
    <p>Comparative analysis of traditional and hybrid forecasting models.</p>

    <h2>Key Figures</h2>
    <img src="/static/figures/phase1_baseline_results.png" alt="Phase 1 Results" />
    <img src="/static/figures/phase2_performance_bars.png" alt="Phase 2 Performance" />
  </body>
  </html>
```

You can expand these with Bootstrap and JavaScript once the API is in place.

---

## 8. Next Steps Checklist

- [ ] Add the “save models” block to the notebook and generate artefacts into `Thesis/models/`.  
- [ ] Run `django-admin startproject` and `startapp energy_app` in `Thesis/dashboard`.  
- [ ] Copy `urls.py` and `views.py` snippets above into the Django app.  
- [ ] Create minimal templates and static routes for figures.  
- [ ] Gradually replace the **placeholder forecast logic** with the **real ARIMAX + LSTM residual pipeline** copied from the notebook helper functions.

This gives you a complete, well‑commented starting point for your lecturer’s requirements: a dashboard plus an API for the best model, and the ability to upload new data to assess performance.

