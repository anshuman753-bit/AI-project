"""
Model Training Module
Implements chronological time-series splitting, Linear Regression, Random Forest,
and Gradient Boosting training, model selection, and model persistence.
"""

import os
import sys
import json
import joblib
import numpy as np
import pandas as pd

# Ensure workspace root is in sys.path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from typing import Dict, Any, Tuple, Optional
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor

from src.data_preprocessing import (
    FEATURE_COLUMNS,
    load_and_validate_dataset,
    prepare_station_dataset
)
from src.evaluation import compute_metrics, format_metrics_table

MIN_OBSERVATIONS_FOR_TRAINING = 8

class GroundwaterModelPipeline:
    """
    Manages training, evaluation, persistence, and inference for groundwater regression models.
    """
    def __init__(self, station_name: Optional[str] = None):
        self.station_name = station_name
        self.models = {}
        self.best_model_name = "Random Forest Regressor"
        self.best_model = None
        self.feature_columns = FEATURE_COLUMNS
        self.metrics = {}
        self.train_size = 0
        self.test_size = 0
        self.split_date = None
        self.last_trained_timestamp = None
        self.insufficient_data = False
        self.training_log = []

    def prepare_train_test_split(
        self,
        df_featured: pd.DataFrame,
        test_ratio: float = 0.20
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series, Optional[str]]:
        """
        Performs a strictly chronological split to prevent future data leakage.
        """
        n = len(df_featured)
        if n < MIN_OBSERVATIONS_FOR_TRAINING:
            raise ValueError(f"Insufficient historical data: {n} records found (minimum {MIN_OBSERVATIONS_FOR_TRAINING} required).")

        split_idx = int(np.floor(n * (1.0 - test_ratio)))
        # Ensure at least 2 test samples
        split_idx = min(split_idx, n - 2)

        train_df = df_featured.iloc[:split_idx].copy()
        test_df = df_featured.iloc[split_idx:].copy()

        split_date = test_df["Date"].min().strftime("%Y-%m-%d")

        X_train = train_df[self.feature_columns]
        y_train = train_df["Water_Level_MBGL"]
        X_test = test_df[self.feature_columns]
        y_test = test_df["Water_Level_MBGL"]

        self.train_size = len(train_df)
        self.test_size = len(test_df)
        self.split_date = split_date

        return X_train, X_test, y_train, y_test, split_date

    def train_and_evaluate_all(
        self,
        df_featured: pd.DataFrame,
        test_ratio: float = 0.20
    ) -> Dict[str, Any]:
        """
        Trains Linear Regression, Random Forest, and Gradient Boosting on chronological split.
        Selects the best model based on validation RMSE.
        """
        if len(df_featured) < MIN_OBSERVATIONS_FOR_TRAINING:
            self.insufficient_data = True
            return {
                "success": False,
                "message": f"Insufficient data for reliable modeling ({len(df_featured)} records found, minimum {MIN_OBSERVATIONS_FOR_TRAINING} needed)."
            }

        X_train, X_test, y_train, y_test, split_date = self.prepare_train_test_split(df_featured, test_ratio)

        # 1. Linear Regression (interpretable trend baseline)
        lr = LinearRegression()
        lr.fit(X_train, y_train)
        pred_lr = lr.predict(X_test)
        metrics_lr = compute_metrics(y_test.values, pred_lr)

        # 2. Random Forest Regressor (non-linear ensemble)
        rf = RandomForestRegressor(
            n_estimators=100,
            max_depth=6,
            min_samples_split=2,
            random_state=42
        )
        rf.fit(X_train, y_train)
        pred_rf = rf.predict(X_test)
        metrics_rf = compute_metrics(y_test.values, pred_rf)

        # 3. Gradient Boosting Regressor (boosted trees for residuals)
        gb = GradientBoostingRegressor(
            n_estimators=100,
            learning_rate=0.05,
            max_depth=4,
            random_state=42
        )
        gb.fit(X_train, y_train)
        pred_gb = gb.predict(X_test)
        metrics_gb = compute_metrics(y_test.values, pred_gb)

        self.models = {
            "Linear Regression": lr,
            "Random Forest Regressor": rf,
            "Gradient Boosting Regressor": gb
        }

        self.metrics = {
            "Linear Regression": metrics_lr,
            "Random Forest Regressor": metrics_rf,
            "Gradient Boosting Regressor": metrics_gb
        }

        # Select model with lowest RMSE on chronological test set
        best_name = min(self.metrics, key=lambda m: self.metrics[m]["RMSE"])
        self.best_model_name = best_name
        self.best_model = self.models[best_name]

        return {
            "success": True,
            "best_model": best_name,
            "metrics": self.metrics,
            "train_size": self.train_size,
            "test_size": self.test_size,
            "split_date": self.split_date,
            "test_predictions": {
                "dates": df_featured.iloc[-self.test_size:]["Date"].dt.strftime("%Y-%m-%d").tolist(),
                "actual": y_test.tolist(),
                "linear_regression": pred_lr.tolist(),
                "random_forest": pred_rf.tolist(),
                "gradient_boosting": pred_gb.tolist()
            }
        }

    def save_model(self, model_dir: str = "models") -> Tuple[str, str]:
        """Serializes the trained pipeline and metadata to disk."""
        os.makedirs(model_dir, exist_ok=True)
        model_path = os.path.join(model_dir, "trained_model.pkl")
        meta_path = os.path.join(model_dir, "model_metadata.json")

        payload = {
            "station_name": self.station_name,
            "best_model_name": self.best_model_name,
            "best_model": self.best_model,
            "all_models": self.models,
            "feature_columns": self.feature_columns,
            "metrics": self.metrics,
            "train_size": self.train_size,
            "test_size": self.test_size,
            "split_date": self.split_date
        }
        joblib.dump(payload, model_path)

        metadata = {
            "station_name": self.station_name,
            "best_model_name": self.best_model_name,
            "metrics": self.metrics,
            "train_size": self.train_size,
            "test_size": self.test_size,
            "split_date": self.split_date,
            "feature_columns": self.feature_columns
        }
        with open(meta_path, "w") as f:
            json.dump(metadata, f, indent=4)

        return model_path, meta_path

    @classmethod
    def load_model(cls, model_dir: str = "models") -> Optional["GroundwaterModelPipeline"]:
        """Loads serialized model pipeline from disk."""
        model_path = os.path.join(model_dir, "trained_model.pkl")
        if not os.path.exists(model_path):
            return None

        try:
            payload = joblib.load(model_path)
            pipeline = cls(station_name=payload.get("station_name"))
            pipeline.best_model_name = payload.get("best_model_name")
            pipeline.best_model = payload.get("best_model")
            pipeline.models = payload.get("all_models", {})
            pipeline.feature_columns = payload.get("feature_columns", FEATURE_COLUMNS)
            pipeline.metrics = payload.get("metrics", {})
            pipeline.train_size = payload.get("train_size", 0)
            pipeline.test_size = payload.get("test_size", 0)
            pipeline.split_date = payload.get("split_date")
            return pipeline
        except Exception as e:
            print(f"Error loading model from {model_path}: {e}")
            return None

def train_default_models(csv_path: str = "data/groundwater_data.csv") -> Dict[str, Any]:
    """
    Trains and saves a robust baseline model pipeline using the full dataset.
    """
    df, report = load_and_validate_dataset(csv_path)
    if not report["valid"]:
        return {"success": False, "message": report["message"]}

    # Train on a benchmark reference station with rich historical records (e.g. Ludhiana Central or Sanganer)
    benchmark_station = "Ludhiana Central"
    df_st = prepare_station_dataset(df, benchmark_station)

    pipeline = GroundwaterModelPipeline(station_name=benchmark_station)
    res = pipeline.train_and_evaluate_all(df_st)
    if res["success"]:
        pipeline.save_model("models")
    return res

if __name__ == "__main__":
    result = train_default_models()
    print("Default model training result:", result["success"], "Best model:", result.get("best_model"))
    if result["success"]:
        print("Metrics:", json.dumps(result["metrics"], indent=2))
