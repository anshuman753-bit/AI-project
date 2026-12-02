"""
Data Preprocessing and Feature Engineering Module
Handles dataset loading, validation, cleaning, and time-series feature engineering.
"""

import os
import numpy as np
import pandas as pd
from typing import Tuple, List, Dict, Any, Optional

# Standard Expected Schema
REQUIRED_COLUMNS = ["Date", "State", "District", "Station", "Water_Level_MBGL"]
OPTIONAL_COLUMNS = ["Rainfall_MM", "Latitude", "Longitude", "Season", "Data_Source"]

FEATURE_COLUMNS = [
    "Year",
    "Month",
    "Quarter",
    "DayOfYear",
    "Time_Index",
    "Month_Sin",
    "Month_Cos",
    "Lag_1",
    "Lag_2",
    "Lag_3",
    "Lag_4",
    "Rolling_Mean_3",
    "Rolling_Std_3"
]

def load_and_validate_dataset(filepath_or_buffer) -> Tuple[Optional[pd.DataFrame], Dict[str, Any]]:
    """
    Loads dataset from CSV file or Streamlit UploadedFile buffer and validates schema.
    Returns:
        (DataFrame or None, validation_report_dict)
    """
    report = {
        "valid": False,
        "message": "",
        "missing_columns": [],
        "total_rows": 0,
        "stations_count": 0,
        "states": [],
        "date_min": None,
        "date_max": None,
        "null_count": 0,
        "duplicate_count": 0
    }
    
    try:
        if isinstance(filepath_or_buffer, str):
            if not os.path.exists(filepath_or_buffer):
                report["message"] = f"File not found: {filepath_or_buffer}"
                return None, report
            df = pd.read_csv(filepath_or_buffer)
        else:
            df = pd.read_csv(filepath_or_buffer)
    except Exception as e:
        report["message"] = f"Error reading CSV: {str(e)}"
        return None, report

    # Normalize column names: strip whitespace, handle case insensitivity
    col_mapping = {}
    for col in df.columns:
        norm = col.strip().lower().replace(" ", "_")
        if norm in ["date", "datetime", "observation_date", "timestamp"]:
            col_mapping[col] = "Date"
        elif norm in ["state", "state_name"]:
            col_mapping[col] = "State"
        elif norm in ["district", "district_name"]:
            col_mapping[col] = "District"
        elif norm in ["station", "station_name", "location", "site_name", "well_name"]:
            col_mapping[col] = "Station"
        elif norm in ["water_level_mbgl", "water_level", "groundwater_level", "gw_level", "depth_mbgl", "water_level(m)"]:
            col_mapping[col] = "Water_Level_MBGL"
        elif norm in ["rainfall_mm", "rainfall", "rain_mm", "rain"]:
            col_mapping[col] = "Rainfall_MM"
        elif norm in ["latitude", "lat"]:
            col_mapping[col] = "Latitude"
        elif norm in ["longitude", "lon", "long"]:
            col_mapping[col] = "Longitude"
        elif norm in ["season", "season_name"]:
            col_mapping[col] = "Season"

    df = df.rename(columns=col_mapping)

    # Check required columns
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    report["missing_columns"] = missing
    if missing:
        report["message"] = f"Missing mandatory columns: {', '.join(missing)}"
        return None, report

    # Validate Dates
    try:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    except Exception as e:
        report["message"] = f"Invalid date formatting: {str(e)}"
        return None, report

    # Drop rows with null dates or invalid water level
    initial_len = len(df)
    df = df.dropna(subset=["Date", "Station", "Water_Level_MBGL"])
    
    # Cast water level to float and filter physical bounds
    df["Water_Level_MBGL"] = pd.to_numeric(df["Water_Level_MBGL"], errors="coerce")
    df = df.dropna(subset=["Water_Level_MBGL"])
    # Physical bounds for mbgl: water table can range from 0.1 to 150 mbgl
    df = df[(df["Water_Level_MBGL"] >= 0.0) & (df["Water_Level_MBGL"] <= 150.0)]

    # Deduplicate observations per station and date
    dups = df.duplicated(subset=["Station", "Date"]).sum()
    report["duplicate_count"] = int(dups)
    if dups > 0:
        df = df.drop_duplicates(subset=["Station", "Date"], keep="last")

    # Sort chronologically within station
    df = df.sort_values(by=["Station", "Date"]).reset_index(drop=True)

    # Populate optional defaults if missing
    if "Season" not in df.columns:
        df["Season"] = df["Date"].dt.month.map(map_month_to_season)
    if "Rainfall_MM" not in df.columns:
        df["Rainfall_MM"] = 0.0
    if "Latitude" not in df.columns:
        df["Latitude"] = 20.5937  # Central India centroid fallback
    if "Longitude" not in df.columns:
        df["Longitude"] = 78.9629
    if "Data_Source" not in df.columns:
        df["Data_Source"] = "User-Uploaded-Dataset"

    report["valid"] = True
    report["total_rows"] = len(df)
    report["stations_count"] = int(df["Station"].nunique())
    report["states"] = sorted(df["State"].unique().tolist())
    report["date_min"] = df["Date"].min().strftime("%Y-%m-%d")
    report["date_max"] = df["Date"].max().strftime("%Y-%m-%d")
    report["null_count"] = initial_len - len(df)
    report["message"] = f"Dataset validated successfully: {len(df)} rows across {report['stations_count']} stations."

    return df, report

def map_month_to_season(month: int) -> str:
    """Maps month number to Indian hydrological seasons."""
    if month in [12, 1, 2]:
        return "Winter"
    elif month in [3, 4, 5]:
        return "Pre-Monsoon"
    elif month in [6, 7, 8, 9]:
        return "Monsoon"
    else:
        return "Post-Monsoon"

def engineer_time_series_features(df_station: pd.DataFrame) -> pd.DataFrame:
    """
    Computes time-based features, cyclical harmonics, lag values,
    and rolling statistics for a single station's chronologically sorted data.
    """
    df_feat = df_station.copy()
    df_feat["Date"] = pd.to_datetime(df_feat["Date"])
    df_feat = df_feat.sort_values(by="Date").reset_index(drop=True)

    # Basic Calendar Features
    df_feat["Year"] = df_feat["Date"].dt.year
    df_feat["Month"] = df_feat["Date"].dt.month
    df_feat["Quarter"] = df_feat["Date"].dt.quarter
    if hasattr(df_feat["Date"].dt, "day_of_year"):
        df_feat["DayOfYear"] = df_feat["Date"].dt.day_of_year
    else:
        df_feat["DayOfYear"] = df_feat["Date"].dt.dayofyear
    df_feat["Time_Index"] = np.arange(len(df_feat))

    # Cyclical Month Encoding
    df_feat["Month_Sin"] = np.sin(2 * np.pi * df_feat["Month"] / 12.0)
    df_feat["Month_Cos"] = np.cos(2 * np.pi * df_feat["Month"] / 12.0)

    # Lag features: previous observations
    # For quarterly or monthly series, lags 1 to 4 capture the prior cycle
    df_feat["Lag_1"] = df_feat["Water_Level_MBGL"].shift(1)
    df_feat["Lag_2"] = df_feat["Water_Level_MBGL"].shift(2)
    df_feat["Lag_3"] = df_feat["Water_Level_MBGL"].shift(3)
    df_feat["Lag_4"] = df_feat["Water_Level_MBGL"].shift(4)

    # Rolling statistics (3-period moving average and standard deviation)
    df_feat["Rolling_Mean_3"] = df_feat["Water_Level_MBGL"].shift(1).rolling(window=3, min_periods=1).mean()
    df_feat["Rolling_Std_3"] = df_feat["Water_Level_MBGL"].shift(1).rolling(window=3, min_periods=1).std().fillna(0.0)

    # Backfill earliest rows for lags so we preserve all training data
    df_feat["Lag_1"] = df_feat["Lag_1"].bfill()
    df_feat["Lag_2"] = df_feat["Lag_2"].bfill()
    df_feat["Lag_3"] = df_feat["Lag_3"].bfill()
    df_feat["Lag_4"] = df_feat["Lag_4"].bfill()
    df_feat["Rolling_Mean_3"] = df_feat["Rolling_Mean_3"].bfill()
    df_feat["Rolling_Std_3"] = df_feat["Rolling_Std_3"].fillna(0.0)

    return df_feat

def prepare_station_dataset(df: pd.DataFrame, station_name: str) -> pd.DataFrame:
    """Filters dataset for a specific station and engineers all features."""
    sub_df = df[df["Station"] == station_name].copy()
    if len(sub_df) == 0:
        return pd.DataFrame()
    return engineer_time_series_features(sub_df)
