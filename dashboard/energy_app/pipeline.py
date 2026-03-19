"""
Data cleaning pipeline for uploaded raw smart-meter files.

This module implements a lightweight version of the notebook pipeline
so that the Django dashboard can:
  - Accept raw KPLC-style CSV uploads,
  - Correct timestamps to a continuous hourly index,
  - Handle outages and missing values,
  - Enforce basic physical constraints.

It focuses on the variables needed for evaluation and forecasting:
  - 'Time'
  - 'Active power(+)(kW)'
  - Per-phase voltages and currents (if present)
  - 'Power factor(%)'
"""

from __future__ import annotations

from typing import Sequence

import numpy as np
import pandas as pd


def correct_meter_timestamps(df: pd.DataFrame) -> pd.DataFrame:
    """
    Build a continuous hourly time index from the raw 'Time' column.

    Assumptions:
      - 'Time' is a parseable datetime string.
      - Data may have gaps; we fill the gaps with NaN rows so that the
        downstream imputation step can see outages explicitly.
    """
    if "Time" not in df.columns:
        raise ValueError("Expected a 'Time' column in uploaded data.")

    # Parse timestamps
    ts = pd.to_datetime(df["Time"], errors="coerce")
    if ts.isna().all():
        raise ValueError("Could not parse any timestamps in 'Time' column.")

    df = df.copy()
    df["Time_parsed"] = ts

    # Drop completely unparseable rows
    df = df.dropna(subset=["Time_parsed"])

    # Sort by time
    df = df.sort_values("Time_parsed")

    start_time = df["Time_parsed"].min()
    end_time = df["Time_parsed"].max()

    full_index = pd.date_range(start=start_time, end=end_time, freq="H")
    df_full = pd.DataFrame(index=full_index)

    # Drop helper and set index
    df = df.drop(columns=["Time"])
    df = df.set_index("Time_parsed")

    # Left-join onto full hourly index
    df_merged = df_full.join(df, how="left")
    df_merged.index.name = "Time"

    # Flag outages (rows with all NaN in data columns)
    data_cols = [c for c in df_merged.columns if c != "is_outage"]
    df_merged["is_outage"] = df_merged[data_cols].isna().all(axis=1)

    return df_merged


def _clip_non_negative(df: pd.DataFrame, cols: Sequence[str]) -> pd.DataFrame:
    for c in cols:
        if c in df.columns:
            df[c] = df[c].clip(lower=0)
    return df


def impute_and_clean(df: pd.DataFrame) -> pd.DataFrame:
    """
    Impute missing values and enforce basic physical constraints.

    This is a pragmatic, server-side version of the notebook's more
    detailed imputation:
      - Forward/backward fill short gaps,
      - Hour-of-day median fill for remaining holes,
      - Non-negative clipping for power/current/voltage,
      - Power factor constrained to [0, 1].
    """
    df = df.copy()

    power_cols = [c for c in df.columns if "power(" in c or "power(+)" in c]
    current_cols = [c for c in df.columns if "current(" in c]
    voltage_cols = [c for c in df.columns if "voltage(" in c]

    # 1) Forward/backward fill for relatively short gaps (up to 6h)
    df[power_cols + current_cols + voltage_cols] = df[
        power_cols + current_cols + voltage_cols
    ].ffill(limit=6).bfill(limit=6)

    # 2) Hour-of-day median imputation for remaining NaNs
    def _hourly_median_fill(series: pd.Series) -> pd.Series:
        if series.isna().sum() == 0:
            return series
        # group by hour-of-day
        medians = series.groupby(series.index.hour).transform("median")
        return series.fillna(medians)

    for col in power_cols + current_cols + voltage_cols:
        if col in df.columns:
            df[col] = _hourly_median_fill(df[col])

    # 3) Clip to physically reasonable ranges
    df = _clip_non_negative(df, power_cols + current_cols + voltage_cols)
    if "Power factor(%)" in df.columns:
        # Convert to fraction 0-1 if provided as 0-1; or keep as % if 0-100.
        # Here we simply clip to [0, 1.0] as most datasets use 0-1 scale.
        df["Power factor(%)"] = df["Power factor(%)"].clip(lower=0, upper=1.0)

    return df


def clean_uploaded_raw(df_raw: pd.DataFrame) -> pd.DataFrame:
    """
    Full cleaning pipeline for an uploaded raw CSV:
      - Correct timestamps to an hourly index,
      - Impute missing values,
      - Enforce basic physical constraints.

    Returns a dataframe indexed by hourly Time with cleaned measurements.
    """
    ts_fixed = correct_meter_timestamps(df_raw)
    cleaned = impute_and_clean(ts_fixed)
    return cleaned

