"""
Views for the energy dashboard.

HTML views:
    - overview_page: landing page with key info and static figures.
    - forecast_page: page that will call the forecast API.
    - evaluate_page: page that will call the evaluation API.

API views:
    - api_forecast: returns JSON forecasts from the best model.
    - api_evaluate: accepts uploaded CSV and returns metrics vs forecast.

The detailed API behaviour is described in dashboard/API_SPEC.md.
"""

import json
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import joblib
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from tensorflow.keras.models import load_model

from .pipeline import clean_uploaded_raw


# ---------------------------------------------------------------------------
# Load KPI data once (if available)
# ---------------------------------------------------------------------------

KPI_GLOBAL: dict | None = None
KPI_DAILY: pd.DataFrame | None = None
KPI_WEEKLY: pd.DataFrame | None = None
KPI_MONTHLY: pd.DataFrame | None = None
KPI_YEARLY: pd.DataFrame | None = None
CURR_IMB_DAILY: pd.Series | None = None
VOLT_IMB_DAILY: pd.Series | None = None

LSTM_MODEL = None
SCALER_LSTM = None

try:
    data_path = Path(settings.BASE_DIR) / "data" / "clean_meter_dashboard.csv"
    kpi_df = pd.read_csv(data_path, parse_dates=["Time"]).set_index("Time")

    total_energy_kwh = float(kpi_df["Active power(+)(kW)"].sum())
    avg_power = float(kpi_df["Active power(+)(kW)"].mean())

    voltage_cols = [
        "A phase voltage(V)",
        "B phase voltage(V)",
        "C phase voltage(V)",
    ]
    current_cols = [
        "A phase current(A)",
        "B phase current(A)",
        "C phase current(A)",
    ]

    avg_voltage = float(kpi_df[voltage_cols].mean().mean())
    avg_current = float(kpi_df[current_cols].mean().mean())
    avg_pf = float(kpi_df["Power factor(%)"].mean())

    KPI_GLOBAL = {
        "total_energy_kwh": round(total_energy_kwh, 2),
        "avg_power_kw": round(avg_power, 2),
        "avg_voltage_v": round(avg_voltage, 2),
        "avg_current_a": round(avg_current, 2),
        "avg_pf": round(avg_pf, 3),
    }
    # downsampled series for charts (various aggregation levels)
    KPI_DAILY = (
        kpi_df[["Active power(+)(kW)"]]
        .resample("D")
        .mean()
        .rename(columns={"Active power(+)(kW)": "power_kw"})
    )
    KPI_WEEKLY = (
        kpi_df[["Active power(+)(kW)"]]
        .resample("W")
        .mean()
        .rename(columns={"Active power(+)(kW)": "power_kw"})
    )
    KPI_MONTHLY = (
        kpi_df[["Active power(+)(kW)"]]
        .resample("M")
        .mean()
        .rename(columns={"Active power(+)(kW)": "power_kw"})
    )
    KPI_YEARLY = (
        kpi_df[["Active power(+)(kW)"]]
        .resample("Y")
        .mean()
        .rename(columns={"Active power(+)(kW)": "power_kw"})
    )

    # Daily current and voltage imbalance (%)
    I = kpi_df[["A phase current(A)", "B phase current(A)", "C phase current(A)"]]
    I_mean = I.mean(axis=1).replace(0, np.nan)
    curr_imb = (I.max(axis=1) - I.min(axis=1)) / I_mean * 100.0

    V = kpi_df[["A phase voltage(V)", "B phase voltage(V)", "C phase voltage(V)"]]
    V_mean = V.mean(axis=1).replace(0, np.nan)
    volt_imb = (V.max(axis=1) - V.min(axis=1)) / V_mean * 100.0

    CURR_IMB_DAILY = curr_imb.resample("D").mean()
    VOLT_IMB_DAILY = volt_imb.resample("D").mean()

    # Load saved LSTM residual model and scaler, if available
    models_dir = Path(settings.BASE_DIR).parent / "models"
    lstm_path = models_dir / "lstm_arima_strategy1.h5"
    scaler_lstm_path = models_dir / "scaler_lstm.pkl"
    if lstm_path.exists() and scaler_lstm_path.exists():
        # Load without compiling to avoid deserialising training losses/metrics
        LSTM_MODEL = load_model(lstm_path, compile=False)
        SCALER_LSTM = joblib.load(scaler_lstm_path)
except FileNotFoundError:
    KPI_GLOBAL = None
    KPI_DAILY = None
    KPI_WEEKLY = None
    KPI_MONTHLY = None
    KPI_YEARLY = None
    CURR_IMB_DAILY = None
    VOLT_IMB_DAILY = None
    LSTM_MODEL = None
    SCALER_LSTM = None


# ---------------------------------------------------------------------------
# HTML page views
# ---------------------------------------------------------------------------


def overview_page(request):
    """
    Landing page with KPI cards and key figures.
    """
    context: dict = {}
    if KPI_GLOBAL is not None:
        context["kpi"] = KPI_GLOBAL

    def _series_to_lists_frame(frame: pd.DataFrame, col: str):
        dates = [d.strftime("%Y-%m-%d") for d in frame.index]
        vals = [float(v) if not np.isnan(v) else None for v in frame[col].values]
        return dates, vals

    import json  # local import to avoid polluting module namespace

    if KPI_DAILY is not None and not KPI_DAILY.empty:
        d_dates, d_vals = _series_to_lists_frame(KPI_DAILY, "power_kw")
        context["daily_series_json"] = json.dumps(
            {"dates": d_dates, "values": d_vals}
        )
    if KPI_WEEKLY is not None and not KPI_WEEKLY.empty:
        w_dates, w_vals = _series_to_lists_frame(KPI_WEEKLY, "power_kw")
        context["weekly_series_json"] = json.dumps(
            {"dates": w_dates, "values": w_vals}
        )
    if KPI_MONTHLY is not None and not KPI_MONTHLY.empty:
        m_dates, m_vals = _series_to_lists_frame(KPI_MONTHLY, "power_kw")
        context["monthly_series_json"] = json.dumps(
            {"dates": m_dates, "values": m_vals}
        )
    if KPI_YEARLY is not None and not KPI_YEARLY.empty:
        y_dates, y_vals = _series_to_lists_frame(KPI_YEARLY, "power_kw")
        context["yearly_series_json"] = json.dumps(
            {"dates": y_dates, "values": y_vals}
        )

    def _series_to_lists_series(s: pd.Series):
        dates = [d.strftime("%Y-%m-%d") for d in s.index]
        vals = [float(v) if not np.isnan(v) else None for v in s.values]
        return dates, vals

    if CURR_IMB_DAILY is not None and not CURR_IMB_DAILY.empty:
        context["curr_imb_dates"], context["curr_imb_values"] = _series_to_lists_series(
            CURR_IMB_DAILY
        )
    if VOLT_IMB_DAILY is not None and not VOLT_IMB_DAILY.empty:
        context["volt_imb_dates"], context["volt_imb_values"] = _series_to_lists_series(
            VOLT_IMB_DAILY
        )

    return render(request, "energy_app/overview.html", context)


def forecast_page(request):
    """
    Page with a simple form or JavaScript that calls /api/forecast/.
    """
    return render(request, "energy_app/forecast.html")


def evaluate_page(request):
    """
    Page with a file-upload form that posts to /api/evaluate/.
    """
    return render(request, "energy_app/evaluate.html")


# ---------------------------------------------------------------------------
# API views (placeholders — replace with real model logic later)
# ---------------------------------------------------------------------------


@csrf_exempt
def api_forecast(request):
    """
    POST /api/forecast/

    Request JSON:
        { "horizon_hours": 24 }

        }
    """
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=405)

    try:
        payload = json.loads(request.body.decode("utf-8"))
        horizon_hours = int(payload.get("horizon_hours", 24))
    except Exception:
        return JsonResponse({"error": "Invalid JSON payload"}, status=400)

    if LSTM_MODEL is None or SCALER_LSTM is None:
        return JsonResponse(
            {"error": "Forecast model not available. Ensure models are saved."},
            status=500,
        )

    # Use the cleaned CSV as history source for now
    try:
        data_path = Path(settings.BASE_DIR) / "data" / "clean_meter_dashboard.csv"
        hist_df = pd.read_csv(data_path, parse_dates=["Time"]).set_index("Time")
    except FileNotFoundError:
        return JsonResponse(
            {"error": "History data not found for forecasting."}, status=500
        )

    if "Active power(+)(kW)" not in hist_df.columns:
        return JsonResponse(
            {"error": "History data missing 'Active power(+)(kW)' column."},
            status=500,
        )

    series = hist_df["Active power(+)(kW)"].dropna()
    if len(series) < 24:
        return JsonResponse(
            {"error": "Not enough history to generate forecast (need >= 24 points)."},
            status=500,
        )

    # Simple LSTM autoregressive forecast using last 24 hours of active power
    n_lags = 24
    hist_vals = series.values.astype(float)
    scaled = SCALER_LSTM.transform(hist_vals.reshape(-1, 1)).flatten()
    window = scaled[-n_lags:].copy()

    forecasts_scaled = []
    for _ in range(horizon_hours):
        x = window.reshape(1, n_lags, 1)
        y_scaled = float(LSTM_MODEL.predict(x, verbose=0)[0, 0])
        forecasts_scaled.append(y_scaled)
        window = np.concatenate([window[1:], [y_scaled]])

    forecasts = SCALER_LSTM.inverse_transform(
        np.array(forecasts_scaled).reshape(-1, 1)
    ).flatten()

    last_time = series.index.max().replace(minute=0, second=0, microsecond=0)
    start_time = last_time + timedelta(hours=1)
    idx = [start_time + timedelta(hours=i) for i in range(horizon_hours)]

    # last n_lags points of actual history for plotting alongside forecast
    history_window = hist_vals[-n_lags:]
    history_idx = series.index[-n_lags:]

    return JsonResponse(
        {
            "model": "LSTM-ARIMA (Strategy 1: Exclusion)",
            "timestamps": [ts.isoformat() for ts in idx],
            "forecast_kw": [float(v) for v in forecasts],
            "history_timestamps": [ts.isoformat() for ts in history_idx],
            "history_kw": [float(v) for v in history_window],
        }
    )


@csrf_exempt
def api_evaluate(request):
    """
    POST /api/evaluate/ with multipart/form-data containing a CSV file.

    For now, this uses a naive baseline forecast (mean of uploaded series).
    Later you will plug in the same forecast logic as api_forecast, but
    aligned to the uploaded timestamps.
    """
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=405)

    if "file" not in request.FILES:
        return JsonResponse({"error": "No file provided (field name 'file')"}, status=400)

    uploaded_file = request.FILES["file"]

    try:
        df_raw = pd.read_csv(uploaded_file)
    except Exception as exc:
        return JsonResponse({"error": f"Could not read CSV: {exc}"}, status=400)

    if "Time" not in df_raw.columns:
        return JsonResponse({"error": "CSV must contain a 'Time' column."}, status=400)

    # Run the uploaded raw dataframe through the cleaning pipeline
    try:
        df_clean = clean_uploaded_raw(df_raw)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)

    if "Active power(+)(kW)" not in df_clean.columns:
        return JsonResponse(
            {"error": "Cleaned data does not contain 'Active power(+)(kW)'."},
            status=400,
        )

    y_actual = df_clean["Active power(+)(kW)"].astype(float)
    horizon_hours = len(y_actual)

    # For now, still use a naive forecast (mean of cleaned series).
    # Later, this is where the saved LSTM-ARIMA model will be called.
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

