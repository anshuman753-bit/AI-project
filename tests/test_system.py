"""
Comprehensive Automated Test Suite for Groundwater Prediction System
Tests data pipeline, ML model training, prediction engine, expert system, and visualizations.
"""

import os
import sys
import unittest
import numpy as np
import pandas as pd

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.data_preprocessing import (
    load_and_validate_dataset,
    prepare_station_dataset,
    engineer_time_series_features,
    REQUIRED_COLUMNS,
    FEATURE_COLUMNS
)
from src.model_training import GroundwaterModelPipeline
from src.prediction import generate_future_forecast, VALID_HORIZONS
from src.expert_system import GroundwaterExpertSystem, DEFAULT_THRESHOLDS
from src.visualization import (
    plot_historical_groundwater,
    plot_forecast_comparison,
    plot_monthly_seasonality,
    plot_condition_distribution,
    plot_model_comparison
)

class TestGroundwaterSystem(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data_path = os.path.join(ROOT_DIR, "data", "groundwater_data.csv")
        cls.sample_path = os.path.join(ROOT_DIR, "data", "sample_data.csv")
        cls.df, cls.report = load_and_validate_dataset(cls.data_path)

    def test_01_dataset_validation(self):
        """Test schema validation and health of CGWB dataset."""
        self.assertTrue(self.report["valid"])
        self.assertGreater(self.report["total_rows"], 500)
        self.assertGreaterEqual(self.report["stations_count"], 10)
        for col in REQUIRED_COLUMNS:
            self.assertIn(col, self.df.columns)

    def test_02_sample_dataset_validation(self):
        """Test benchmark sample dataset validation."""
        df_sample, rep_sample = load_and_validate_dataset(self.sample_path)
        self.assertTrue(rep_sample["valid"])
        self.assertEqual(df_sample["Station"].nunique(), 3)

    def test_03_feature_engineering(self):
        """Test lag features, rolling statistics, and cyclical encoding."""
        station_df = self.df[self.df["Station"] == "Ludhiana Central"].copy()
        feat_df = engineer_time_series_features(station_df)
        
        for col in FEATURE_COLUMNS:
            self.assertIn(col, feat_df.columns)
            self.assertEqual(feat_df[col].isna().sum(), 0, f"NaNs found in feature column {col}")

        # Check cyclical encoding bounds
        self.assertTrue(np.all(feat_df["Month_Sin"] >= -1.0) and np.all(feat_df["Month_Sin"] <= 1.0))
        self.assertTrue(np.all(feat_df["Month_Cos"] >= -1.0) and np.all(feat_df["Month_Cos"] <= 1.0))

    def test_04_chronological_model_training(self):
        """Test model training without data leakage and model evaluation."""
        station_df = prepare_station_dataset(self.df, "Ludhiana Central")
        pipeline = GroundwaterModelPipeline(station_name="Ludhiana Central")
        res = pipeline.train_and_evaluate_all(station_df, test_ratio=0.20)

        self.assertTrue(res["success"])
        self.assertIn("Linear Regression", res["metrics"])
        self.assertIn("Random Forest Regressor", res["metrics"])
        self.assertIn("Gradient Boosting Regressor", res["metrics"])
        
        # Chronological split check
        self.assertGreater(pipeline.train_size, 0)
        self.assertGreater(pipeline.test_size, 0)
        self.assertEqual(pipeline.train_size + pipeline.test_size, len(station_df))

        # Check metrics sanity
        lr_metrics = res["metrics"]["Linear Regression"]
        self.assertGreater(lr_metrics["R2"], 0.70)
        self.assertLess(lr_metrics["RMSE"], 2.0)

    def test_05_model_persistence(self):
        """Test saving and reloading models from disk."""
        pipeline = GroundwaterModelPipeline.load_model(os.path.join(ROOT_DIR, "models"))
        self.assertIsNotNone(pipeline)
        self.assertIsNotNone(pipeline.best_model)
        self.assertIn(pipeline.best_model_name, pipeline.models)

    def test_06_future_forecasting_horizons(self):
        """Test recursive multi-step forecasting across all 4 horizons."""
        pipeline = GroundwaterModelPipeline.load_model(os.path.join(ROOT_DIR, "models"))
        station_df = prepare_station_dataset(self.df, "Sanganer")

        for horizon, months in VALID_HORIZONS.items():
            fc = generate_future_forecast(station_df, pipeline, horizon_label=horizon)
            self.assertTrue(fc["success"])
            self.assertEqual(len(fc["forecast_trajectory"]), months)
            self.assertGreater(fc["final_predicted_level"], 0.0)
            self.assertIn(fc["trend_direction"], ["Depleting", "Recharging", "Stable"])

    def test_07_expert_system_rules(self):
        """Test expert system rule firing for all 4 categories and trend advisories."""
        expert = GroundwaterExpertSystem()

        # Rule 1: SAFE (depth <= 5 mbgl)
        res_safe = expert.evaluate_condition(current_depth=3.5, predicted_depth=4.0, trend_direction="Stable")
        self.assertEqual(res_safe["classification"], "SAFE")
        self.assertEqual(res_safe["primary_rule"], "RULE 1")

        # Rule 2: MODERATE (5 < depth <= 10 mbgl)
        res_mod = expert.evaluate_condition(current_depth=7.2, predicted_depth=8.0, trend_direction="Stable")
        self.assertEqual(res_mod["classification"], "MODERATE")
        self.assertEqual(res_mod["primary_rule"], "RULE 2")

        # Rule 3: LOW (10 < depth <= 20 mbgl)
        res_low = expert.evaluate_condition(current_depth=14.5, predicted_depth=16.0, trend_direction="Stable")
        self.assertEqual(res_low["classification"], "LOW")
        self.assertEqual(res_low["primary_rule"], "RULE 3")

        # Rule 4 & 5: CRITICAL (depth > 20 mbgl)
        res_crit = expert.evaluate_condition(current_depth=28.0, predicted_depth=32.0, trend_direction="Depleting")
        self.assertEqual(res_crit["classification"], "CRITICAL")
        self.assertEqual(res_crit["primary_rule"], "RULE 4")
        
        rule_ids = [r["rule_id"] for r in res_crit["triggered_rules"]]
        self.assertIn("RULE 4", rule_ids)
        self.assertIn("RULE 5", rule_ids)  # Emergency curtailment rule
        self.assertIn("RULE 6", rule_ids)  # Depleting trend recharge directive

        # Rule 7: Recovery Message
        res_recov = expert.evaluate_condition(current_depth=12.0, predicted_depth=9.5, trend_direction="Recharging")
        rule_ids_recov = [r["rule_id"] for r in res_recov["triggered_rules"]]
        self.assertIn("RULE 7", rule_ids_recov)

    def test_08_visualizations_render(self):
        """Test that all 5 required visualizations construct valid Plotly figures."""
        station_df = self.df[self.df["Station"] == "Ludhiana Central"].copy()
        pipeline = GroundwaterModelPipeline.load_model(os.path.join(ROOT_DIR, "models"))
        fc = generate_future_forecast(station_df, pipeline, "Next 6 months")

        fig1 = plot_historical_groundwater(station_df, "Ludhiana Central")
        self.assertIsNotNone(fig1)

        fig2 = plot_forecast_comparison(station_df, fc, "Ludhiana Central")
        self.assertIsNotNone(fig2)

        fig3 = plot_monthly_seasonality(station_df, "Ludhiana Central")
        self.assertIsNotNone(fig3)

        dummy_stations = pd.DataFrame([
            {"Station": "S1", "Condition": "SAFE"},
            {"Station": "S2", "Condition": "CRITICAL"}
        ])
        fig4 = plot_condition_distribution(dummy_stations)
        self.assertIsNotNone(fig4)

        fig5 = plot_model_comparison(pipeline.metrics)
        self.assertIsNotNone(fig5)

        # Test Satellite Map
        from src.visualization import plot_stations_map
        dummy_map_df = pd.DataFrame([
            {"Station": "Ludhiana Central", "State": "Punjab", "District": "Ludhiana", "Latitude": 30.9010, "Longitude": 75.8573, "Water_Level_MBGL": 28.5, "Condition": "CRITICAL", "Trend": "Depleting"},
            {"Station": "Hingna", "State": "Maharashtra", "District": "Nagpur", "Latitude": 21.0667, "Longitude": 78.9667, "Water_Level_MBGL": 4.2, "Condition": "SAFE", "Trend": "Recharging"}
        ])
        fig_map = plot_stations_map(dummy_map_df, map_mode="satellite_hybrid")
        self.assertIsNotNone(fig_map)

if __name__ == "__main__":
    unittest.main()
