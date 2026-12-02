"""
Evaluation Metrics Module
Calculates MAE, MSE, RMSE, and R2 Score for model performance analysis.
"""

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from typing import Dict, Any

def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """
    Computes standard regression evaluation metrics.
    """
    mae = float(mean_absolute_error(y_true, y_pred))
    mse = float(mean_squared_error(y_true, y_pred))
    rmse = float(np.sqrt(mse))
    r2 = float(r2_score(y_true, y_pred))

    # Calculate Mean Absolute Percentage Error (avoiding divide by zero)
    non_zero_mask = y_true > 0.01
    if np.any(non_zero_mask):
        mape = float(np.mean(np.abs((y_true[non_zero_mask] - y_pred[non_zero_mask]) / y_true[non_zero_mask])) * 100.0)
    else:
        mape = 0.0

    return {
        "MAE": round(mae, 4),
        "MSE": round(mse, 4),
        "RMSE": round(rmse, 4),
        "R2": round(r2, 4),
        "MAPE": round(mape, 2)
    }

def format_metrics_table(models_metrics: Dict[str, Dict[str, float]]) -> pd.DataFrame:
    """
    Converts a dictionary of model metrics into a presentation DataFrame.
    """
    records = []
    for model_name, metrics in models_metrics.items():
        records.append({
            "Model": model_name,
            "MAE (mbgl)": metrics.get("MAE", 0.0),
            "MSE (mbgl²)": metrics.get("MSE", 0.0),
            "RMSE (mbgl)": metrics.get("RMSE", 0.0),
            "R² Score": metrics.get("R2", 0.0),
            "MAPE (%)": metrics.get("MAPE", 0.0)
        })
    df_metrics = pd.DataFrame(records)
    # Sort by RMSE ascending (best first)
    if not df_metrics.empty and "RMSE (mbgl)" in df_metrics.columns:
        df_metrics = df_metrics.sort_values(by="RMSE (mbgl)").reset_index(drop=True)
    return df_metrics
