"""
Prediction Module
Implements multi-step recursive forecasting for 1, 3, 6, and 12-month horizons.
Updates lag features and rolling statistics dynamically during iterative forecasting.
"""

import os
import sys
import numpy as np
import pandas as pd
from datetime import datetime
from dateutil.relativedelta import relativedelta
from typing import Dict, Any, List, Optional

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.data_preprocessing import (
    FEATURE_COLUMNS,
    prepare_station_dataset,
    map_month_to_season
)
from src.model_training import GroundwaterModelPipeline

VALID_HORIZONS = {
    "Next 1 month": 1,
    "Next 3 months": 3,
    "Next 6 months": 6,
    "Next 12 months": 12
}

def generate_future_forecast(
    df_station: pd.DataFrame,
    pipeline: GroundwaterModelPipeline,
    horizon_label: str = "Next 6 months",
    model_choice: Optional[str] = None
) -> Dict[str, Any]:
    """
    Performs recursive multi-step forecasting into the future.
    
    Args:
        df_station: Historical data for the selected station.
        pipeline: Trained GroundwaterModelPipeline instance.
        horizon_label: One of 'Next 1 month', 'Next 3 months', 'Next 6 months', 'Next 12 months'.
        model_choice: Specific model to use, or None to use pipeline's best_model.
        
    Returns:
        Dictionary containing forecast metadata, trajectories, metrics, and trends.
    """
    months_ahead = VALID_HORIZONS.get(horizon_label, 6)
    
    # Ensure features are engineered
    if "Lag_1" not in df_station.columns:
        df_featured = prepare_station_dataset(df_station, df_station["Station"].iloc[0])
    else:
        df_featured = df_station.copy()
        
    if len(df_featured) == 0:
        return {
            "success": False,
            "message": "No observation records available for this station."
        }
        
    df_featured["Date"] = pd.to_datetime(df_featured["Date"])
    df_featured = df_featured.sort_values(by="Date").reset_index(drop=True)

    # Select the model to infer with
    if model_choice and model_choice in pipeline.models:
        model = pipeline.models[model_choice]
        active_model_name = model_choice
    else:
        model = pipeline.best_model
        active_model_name = pipeline.best_model_name

    if model is None:
        return {
            "success": False,
            "message": "No trained model found. Please train a model first."
        }

    # Latest actual observation
    last_row = df_featured.iloc[-1]
    last_date = last_row["Date"]
    current_level = float(last_row["Water_Level_MBGL"])
    last_time_index = int(last_row["Time_Index"])

    # Maintain a working buffer of depth values to dynamically compute lags and rolling stats
    depth_history = df_featured["Water_Level_MBGL"].tolist()

    forecast_records = []
    
    # We step month-by-month up to months_ahead
    for step in range(1, months_ahead + 1):
        future_date = last_date + relativedelta(months=step)
        future_year = future_date.year
        future_month = future_date.month
        future_quarter = (future_month - 1) // 3 + 1
        future_dayofyear = future_date.timetuple().tm_yday
        future_time_index = last_time_index + step

        # Cyclical month encoding
        month_sin = np.sin(2 * np.pi * future_month / 12.0)
        month_cos = np.cos(2 * np.pi * future_month / 12.0)

        # Lags derived from history buffer
        lag_1 = depth_history[-1]
        lag_2 = depth_history[-2] if len(depth_history) >= 2 else lag_1
        lag_3 = depth_history[-3] if len(depth_history) >= 3 else lag_2
        lag_4 = depth_history[-4] if len(depth_history) >= 4 else lag_3

        # Rolling statistics over last 3 steps
        recent_3 = depth_history[-3:] if len(depth_history) >= 3 else depth_history
        rolling_mean_3 = float(np.mean(recent_3))
        rolling_std_3 = float(np.std(recent_3)) if len(recent_3) > 1 else 0.0

        # Construct single-row feature vector matching FEATURE_COLUMNS exactly
        feature_dict = {
            "Year": future_year,
            "Month": future_month,
            "Quarter": future_quarter,
            "DayOfYear": future_dayofyear,
            "Time_Index": future_time_index,
            "Month_Sin": month_sin,
            "Month_Cos": month_cos,
            "Lag_1": lag_1,
            "Lag_2": lag_2,
            "Lag_3": lag_3,
            "Lag_4": lag_4,
            "Rolling_Mean_3": rolling_mean_3,
            "Rolling_Std_3": rolling_std_3
        }

        X_future = pd.DataFrame([feature_dict])[pipeline.feature_columns]
        pred_value = float(model.predict(X_future)[0])
        
        # Enforce physical bounds for water table depth (mbgl cannot be negative)
        pred_value = max(0.5, round(pred_value, 2))
        depth_history.append(pred_value)

        forecast_records.append({
            "Date": future_date.strftime("%Y-%m-%d"),
            "Month_Label": future_date.strftime("%b %Y"),
            "Predicted_Level_MBGL": pred_value,
            "Season": map_month_to_season(future_month),
            "Step": step
        })

    final_predicted_level = forecast_records[-1]["Predicted_Level_MBGL"]
    delta_mbgl = round(final_predicted_level - current_level, 2)

    # Trend calculation according to mbgl convention:
    # A larger mbgl number means depth has increased (water table has dropped / depleted)
    # A smaller mbgl number means depth has decreased (water table has risen / recharged)
    if delta_mbgl > 0.15:
        trend_status = "Depleting (Falling Water Table)"
        trend_direction = "Depleting"
        trend_description = (
            f"Groundwater depth is projected to increase by {abs(delta_mbgl):.2f} m "
            f"(water table drops from {current_level:.2f} mbgl to {final_predicted_level:.2f} mbgl)."
        )
    elif delta_mbgl < -0.15:
        trend_status = "Recharging (Rising Water Table)"
        trend_direction = "Recharging"
        trend_description = (
            f"Groundwater depth is projected to decrease by {abs(delta_mbgl):.2f} m "
            f"(water table rises from {current_level:.2f} mbgl to {final_predicted_level:.2f} mbgl)."
        )
    else:
        trend_status = "Stable (Equilibrium)"
        trend_direction = "Stable"
        trend_description = (
            f"Groundwater level is projected to remain relatively stable "
            f"(fluctuation within ±{abs(delta_mbgl):.2f} m around {current_level:.2f} mbgl)."
        )

    return {
        "success": True,
        "station": df_featured["Station"].iloc[0],
        "state": df_featured["State"].iloc[0],
        "district": df_featured["District"].iloc[0],
        "latest_recorded_date": last_date.strftime("%Y-%m-%d"),
        "latest_recorded_level": current_level,
        "forecast_horizon_label": horizon_label,
        "months_ahead": months_ahead,
        "final_predicted_date": forecast_records[-1]["Date"],
        "final_predicted_level": final_predicted_level,
        "difference_mbgl": delta_mbgl,
        "trend_status": trend_status,
        "trend_direction": trend_direction,
        "trend_description": trend_description,
        "model_used": active_model_name,
        "forecast_trajectory": forecast_records,
        "disclaimer": (
            "Forecasts are machine learning estimates based on historical precipitation and seasonal "
            "observation patterns, and should be evaluated alongside ground-truth sensor calibrations."
        )
    }
