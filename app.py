"""
Groundwater Level Prediction and Early Warning System
Streamlit Dashboard Application
Academic Project: AI Foundations
"""

import os
import sys
import json
import numpy as np
import pandas as pd
import streamlit as st

# Ensure project root is in sys.path
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.data_preprocessing import (
    load_and_validate_dataset,
    prepare_station_dataset,
    REQUIRED_COLUMNS
)
from src.model_training import GroundwaterModelPipeline, MIN_OBSERVATIONS_FOR_TRAINING
from src.prediction import generate_future_forecast, VALID_HORIZONS
from src.expert_system import GroundwaterExpertSystem, DEFAULT_THRESHOLDS
from src.evaluation import format_metrics_table
from src.visualization import (
    plot_historical_groundwater,
    plot_forecast_comparison,
    plot_monthly_seasonality,
    plot_condition_distribution,
    plot_model_comparison,
    plot_stations_map
)

# ---------------------------------------------------------
# Page Configuration & Styling
# ---------------------------------------------------------
st.set_page_config(
    page_title="HydroGuard — Groundwater Prediction",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject Custom CSS
css_file = os.path.join(ROOT_DIR, "assets", "custom.css")
if os.path.exists(css_file):
    with open(css_file, "r") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
else:
    st.markdown("""
    <style>
        .block-container { padding-top: 1.5rem; }
        .metric-card { background-color: #F8FAFC; border-left: 4px solid #1B4332; padding: 1rem; border-radius: 8px; }
    </style>
    """, unsafe_allow_html=True)

# ---------------------------------------------------------
# Session State Initialization
# ---------------------------------------------------------
if "dataset_path" not in st.session_state:
    st.session_state.dataset_path = "data/groundwater_data.csv"

if "dataset_label" not in st.session_state:
    st.session_state.dataset_label = "CGWB National Standard Dataset (18 Stations)"

if "raw_df" not in st.session_state:
    df, report = load_and_validate_dataset(st.session_state.dataset_path)
    st.session_state.raw_df = df
    st.session_state.data_report = report

if "model_pipeline" not in st.session_state:
    pipeline = GroundwaterModelPipeline.load_model("models")
    if pipeline is None and st.session_state.raw_df is not None:
        from src.model_training import train_default_models
        train_default_models()
        pipeline = GroundwaterModelPipeline.load_model("models")
    st.session_state.model_pipeline = pipeline

if "expert_thresholds" not in st.session_state:
    st.session_state.expert_thresholds = DEFAULT_THRESHOLDS.copy()

expert_system = GroundwaterExpertSystem(st.session_state.expert_thresholds)

# Helper function to classify all stations' latest readings
@st.cache_data(ttl=600)
def get_all_stations_summary(df: pd.DataFrame, thresholds: dict) -> pd.DataFrame:
    """Computes the latest groundwater level and condition for each station."""
    if df is None or df.empty:
        return pd.DataFrame()
    
    exp = GroundwaterExpertSystem(thresholds)
    summary_rows = []
    
    for station, group in df.groupby("Station"):
        grp_sorted = group.sort_values(by="Date").reset_index(drop=True)
        latest = grp_sorted.iloc[-1]
        depth = float(latest["Water_Level_MBGL"])
        
        # Determine trend from last 4 observations if available
        if len(grp_sorted) >= 4:
            delta_recent = depth - grp_sorted.iloc[-4]["Water_Level_MBGL"]
            trend = "Depleting" if delta_recent > 0.2 else ("Recharging" if delta_recent < -0.2 else "Stable")
        else:
            trend = "Stable"
            
        eval_res = exp.evaluate_condition(current_depth=depth, trend_direction=trend)
        
        summary_rows.append({
            "State": latest["State"],
            "District": latest["District"],
            "Station": station,
            "Latitude": latest.get("Latitude", 20.59),
            "Longitude": latest.get("Longitude", 78.96),
            "Latest_Date": latest["Date"].strftime("%Y-%m-%d"),
            "Water_Level_MBGL": depth,
            "Condition": eval_res["classification"],
            "Trend": trend
        })
        
    return pd.DataFrame(summary_rows)

stations_summary_df = get_all_stations_summary(st.session_state.raw_df, st.session_state.expert_thresholds)

# ---------------------------------------------------------
# Sidebar Navigation & Dataset Selector
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("""
    <div class='sidebar-brand-box'>
        <div class='brand-icon-halo'>💧</div>
        <div style='font-family: Outfit; font-size: 1.65rem; font-weight: 900; color: #ECFDF5; letter-spacing: -0.03em; text-shadow: 0 2px 10px rgba(0,0,0,0.3);'>HydroGuard</div>
        <div style='font-size: 0.72rem; font-weight: 800; color: #34D399; text-transform: uppercase; letter-spacing: 0.12em; margin-top: 3px;'>✦ AI Groundwater Intelligence ✦</div>
    </div>
    """, unsafe_allow_html=True)
    st.divider()

    menu_options = [
        "🏠 Home Dashboard",
        "📍 Location Analysis",
        "🔮 Groundwater Prediction",
        "📊 Visualization",
        "🧠 Expert System & Alerts",
        "📈 Model Performance",
        "📁 Dataset Management"
    ]
    selected_page = st.radio("Navigation", menu_options, label_visibility="collapsed")

    st.divider()
    st.markdown("""
    <div style='padding: 0.9rem 0.6rem; background: rgba(16,185,129,0.12); border: 1px solid rgba(52,211,153,0.3); border-radius: 12px; margin-bottom: 0.5rem;'>
        <div style='font-size: 0.72rem; font-weight: 800; color: #34D399; text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 0.4rem;'>🗄️ Active Dataset</div>
        <div style='font-size: 0.82rem; font-weight: 600; color: #A7F3D0;'>{label}</div>
    </div>
    """.format(label=st.session_state.dataset_label), unsafe_allow_html=True)
    if st.session_state.raw_df is not None:
        rc = len(st.session_state.raw_df)
        sc = st.session_state.raw_df['Station'].nunique()
        st.markdown(f"""
        <div style='display:flex; gap:0.5rem; margin-top:0.4rem;'>
            <div style='flex:1; background:rgba(5,150,105,0.18); border-radius:8px; padding:0.5rem 0.6rem; text-align:center;'>
                <div style='font-family:Outfit; font-size:1.1rem; font-weight:800; color:#34D399;'>{rc:,}</div>
                <div style='font-size:0.65rem; color:#6EE7B7; font-weight:600; text-transform:uppercase; letter-spacing:0.06em;'>Records</div>
            </div>
            <div style='flex:1; background:rgba(6,182,212,0.18); border-radius:8px; padding:0.5rem 0.6rem; text-align:center;'>
                <div style='font-family:Outfit; font-size:1.1rem; font-weight:800; color:#67E8F9;'>{sc}</div>
                <div style='font-size:0.65rem; color:#A5F3FC; font-weight:600; text-transform:uppercase; letter-spacing:0.06em;'>Stations</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()
    st.markdown("""
    <div style='padding: 0.8rem 0.6rem; background: rgba(245,158,11,0.12); border: 1px solid rgba(252,211,77,0.3); border-radius: 10px;'>
        <div style='font-size: 0.7rem; font-weight: 800; color: #FCD34D; text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 0.4rem;'>⚠️ Measurement Note</div>
        <div style='font-size: 0.78rem; color: #FDE68A; line-height: 1.5;'>
            Higher mbgl = Deeper water table = Depletion<br>
            Lower mbgl = Shallower table = Recharge
        </div>
    </div>
    """, unsafe_allow_html=True)

# ---------------------------------------------------------
# PAGE 1: HOME DASHBOARD
# ---------------------------------------------------------
if selected_page == "🏠 Home Dashboard":
    st.markdown("""
    <div class='hero-banner'>
        <div class='hero-pill'>
            <span class='live-dot'></span> System Operational • CGWB Calibrated
        </div>
        <h1 class='hero-title'>Groundwater Level Prediction & Early Warning System</h1>
        <p class='hero-subtitle'>
            An intelligent environmental analytics platform coupling chronological machine learning regression,
            iterative multi-horizon forecasting, and transparent rule-based expert decision support across Indian aquifer basins.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Key Performance Metric Cards with Vibrant Styling
    col1, col2, col3, col4 = st.columns(4)
    
    total_stations = len(stations_summary_df)
    critical_count = len(stations_summary_df[stations_summary_df["Condition"] == "CRITICAL"]) if not stations_summary_df.empty else 0
    safe_count = len(stations_summary_df[stations_summary_df["Condition"] == "SAFE"]) if not stations_summary_df.empty else 0
    avg_depth = stations_summary_df["Water_Level_MBGL"].mean() if not stations_summary_df.empty else 0.0
    states_count = st.session_state.raw_df['State'].nunique() if st.session_state.raw_df is not None else 0

    with col1:
        st.markdown(f"""
        <div class='kpi-card kpi-card-emerald'>
            <div class='kpi-header'>
                <span class='kpi-title'>Monitoring Network</span>
                <div class='kpi-icon-wrap icon-emerald'>🏛️</div>
            </div>
            <div class='kpi-value kpi-value-emerald'>{total_stations}</div>
            <div class='kpi-subtitle'>Wells across {states_count} Indian States</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class='kpi-card kpi-card-safe'>
            <div class='kpi-header'>
                <span class='kpi-title'>Safe Aquifer Zones</span>
                <div class='kpi-icon-wrap icon-safe'>🌿</div>
            </div>
            <div class='kpi-value kpi-value-safe'>{safe_count}</div>
            <div class='kpi-subtitle'>Depth ≤ {st.session_state.expert_thresholds['safe_max']:.1f} mbgl</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class='kpi-card kpi-card-critical'>
            <div class='kpi-header'>
                <span class='kpi-title'>Critical Alerts</span>
                <div class='kpi-icon-wrap icon-critical'>🚨</div>
            </div>
            <div class='kpi-value kpi-value-critical'>{critical_count}</div>
            <div class='kpi-subtitle'>Depth > {st.session_state.expert_thresholds['critical_threshold']:.1f} mbgl (Urgent)</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class='kpi-card kpi-card-ocean'>
            <div class='kpi-header'>
                <span class='kpi-title'>National Mean Depth</span>
                <div class='kpi-icon-wrap icon-ocean'>🌊</div>
            </div>
            <div class='kpi-value kpi-value-ocean'>{avg_depth:.2f} <span style='font-size: 1.1rem; font-weight:700;'>mbgl</span></div>
            <div class='kpi-subtitle'>Field Telemetry Aggregation</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Active Critical Alerts Section
    st.subheader("🚨 Critical Aquifer Advisory Bulletins")
    crit_stations = stations_summary_df[stations_summary_df["Condition"] == "CRITICAL"]
    if not crit_stations.empty:
        for _, c_row in crit_stations.head(3).iterrows():
            st.markdown(f"""
            <div class='alert-box alert-critical'>
                <div style='font-size: 1.5rem;'>⚠️</div>
                <div>
                    <b>CRITICAL WARNING: Station {c_row['Station']} ({c_row['District']}, {c_row['State']})</b><br>
                    Water table has depleted to <b>{c_row['Water_Level_MBGL']:.2f} mbgl</b> (Triggered RULE 4 & RULE 5).
                    Severe over-extraction detected. Curtail non-essential tubewell pumping immediately.
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.success("All active monitoring stations are currently below the critical threshold.")

    # Geospatial Satellite Station Map & Regional Breakdown
    st.markdown("<br>", unsafe_allow_html=True)
    map_col, summary_col = st.columns([1.65, 1])

    with map_col:
        m_head_col, m_opt_col = st.columns([1.4, 1])
        with m_head_col:
            st.markdown("<h3 style='font-family: Outfit; margin:0;'><span class='gradient-text'>🛰️ Satellite Well Network</span></h3>", unsafe_allow_html=True)
            st.caption("High-resolution photorealistic orbital telemetry with real-time aquifer condition overlays")
        with m_opt_col:
            sat_layer_option = st.selectbox(
                "Satellite Layer Mode",
                ["🛰️ Hybrid (Satellite + Borders)", "🌍 Pure Satellite (Earth Surface)", "🛣️ Satellite + Transport Roads"],
                label_visibility="collapsed"
            )
            selected_map_mode = "satellite_hybrid"
            if "Pure" in sat_layer_option:
                selected_map_mode = "satellite_pure"
            elif "Roads" in sat_layer_option:
                selected_map_mode = "satellite_streets"

        if not stations_summary_df.empty:
            map_fig = plot_stations_map(stations_summary_df, map_mode=selected_map_mode)
            st.plotly_chart(map_fig, use_container_width=True)
        else:
            st.info("No spatial coordinates available to render map.")

    with summary_col:
        st.markdown("<h3 style='font-family: Outfit; margin:0;'><span class='gradient-text'>📊 Real-Time Station Telemetry</span></h3>", unsafe_allow_html=True)
        st.caption("Latest recorded depth (mbgl) and automated condition classification")
        if not stations_summary_df.empty:
            display_cols = ["Station", "State", "Water_Level_MBGL", "Condition", "Trend"]
            st.dataframe(
                stations_summary_df[display_cols].sort_values(by="Water_Level_MBGL", ascending=False),
                column_config={
                    "Water_Level_MBGL": st.column_config.NumberColumn("Depth (mbgl)", format="%.2f"),
                    "Condition": st.column_config.TextColumn("Status"),
                    "Trend": st.column_config.TextColumn("Trend")
                },
                hide_index=True,
                height=550,
                use_container_width=True
            )

# ---------------------------------------------------------
# PAGE 2: LOCATION ANALYSIS
# ---------------------------------------------------------
elif selected_page == "📍 Location Analysis":
    st.markdown("""
    <div style='background:linear-gradient(135deg,#064E3B 0%,#059669 50%,#06B6D4 100%);
                border-radius:20px; padding:1.8rem 2.2rem; margin-bottom:1.5rem;
                box-shadow:0 12px 40px -8px rgba(6,78,59,0.4);'>
        <div style='font-size:0.72rem;font-weight:800;color:#34D399;text-transform:uppercase;letter-spacing:0.12em;margin-bottom:0.5rem;'>📍 Hydrogeological Module</div>
        <h1 style='font-family:Outfit;font-size:2rem;font-weight:900;color:#fff;margin:0 0 0.4rem;letter-spacing:-0.025em;'>Location Analysis</h1>
        <p style='color:rgba(236,253,245,0.85);margin:0;font-size:0.95rem;'>Examine multi-year groundwater trajectories, seasonal aquifer fluctuations, and extraction profiles for any CGWB monitoring station.</p>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.raw_df is None or st.session_state.raw_df.empty:
        st.error("Dataset not loaded. Please upload or load a dataset in Dataset Management.")
    else:
        df = st.session_state.raw_df
        # Cascading Selectors: State -> District -> Station
        col1, col2, col3 = st.columns(3)
        with col1:
            states_available = sorted(df["State"].unique().tolist())
            selected_state = st.selectbox("1. Select State", states_available)

        with col2:
            districts_available = sorted(df[df["State"] == selected_state]["District"].unique().tolist())
            selected_district = st.selectbox("2. Select District", districts_available)

        with col3:
            stations_available = sorted(
                df[(df["State"] == selected_state) & (df["District"] == selected_district)]["Station"].unique().tolist()
            )
            selected_station = st.selectbox("3. Select Monitoring Station", stations_available)

        st.divider()

        # Station Data Extraction
        station_df = df[df["Station"] == selected_station].copy()
        station_df["Date"] = pd.to_datetime(station_df["Date"])
        station_df = station_df.sort_values(by="Date").reset_index(drop=True)

        # Station Overview Cards
        s_min = station_df["Water_Level_MBGL"].min()
        s_max = station_df["Water_Level_MBGL"].max()
        s_mean = station_df["Water_Level_MBGL"].mean()
        s_latest = station_df["Water_Level_MBGL"].iloc[-1]
        s_count = len(station_df)
        date_start = station_df["Date"].min().strftime("%b %Y")
        date_end = station_df["Date"].max().strftime("%b %Y")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Latest Level", f"{s_latest:.2f} mbgl", help="Most recently recorded depth to groundwater")
        c2.metric("Historical Mean Depth", f"{s_mean:.2f} mbgl", help="Long-term arithmetic mean depth")
        c3.metric("Depth Fluctuation Range", f"{s_min:.1f} – {s_max:.1f} mbgl", help="Historical minimum (peak recharge) to maximum (deepest depletion)")
        c4.metric("Observation Records", f"{s_count}", f"{date_start} to {date_end}")

        st.markdown("<br>", unsafe_allow_html=True)

        # Historical Trend Chart (Graph 1)
        st.subheader("📈 Historical Groundwater Levels Over Time")
        fig_hist = plot_historical_groundwater(station_df, selected_station)
        st.plotly_chart(fig_hist, use_container_width=True)

        # Data Records Table with CSV Export
        st.subheader("📋 Historical Observation Records")
        display_sub = station_df[["Date", "State", "District", "Station", "Water_Level_MBGL", "Rainfall_MM", "Season"]].copy()
        display_sub["Date"] = display_sub["Date"].dt.strftime("%Y-%m-%d")
        
        st.dataframe(
            display_sub.sort_values(by="Date", ascending=False),
            column_config={
                "Date": "Date of Observation",
                "Water_Level_MBGL": st.column_config.NumberColumn("Groundwater Depth (mbgl)", format="%.2f"),
                "Rainfall_MM": st.column_config.NumberColumn("Precipitation (mm)", format="%.1f")
            },
            hide_index=True,
            use_container_width=True,
            height=300
        )

        csv_data = display_sub.to_csv(index=False).encode("utf-8")
        st.download_button(
            label=f"⬇️ Download {selected_station} CSV Records",
            data=csv_data,
            file_name=f"{selected_station.replace(' ', '_')}_groundwater_records.csv",
            mime="text/csv"
        )

# ---------------------------------------------------------
# PAGE 3: GROUNDWATER PREDICTION
# ---------------------------------------------------------
elif selected_page == "🔮 Groundwater Prediction":
    st.markdown("""
    <div style='background:linear-gradient(135deg,#312E81 0%,#7C3AED 45%,#0D9488 100%);
                border-radius:20px; padding:1.8rem 2.2rem; margin-bottom:1.5rem;
                box-shadow:0 12px 40px -8px rgba(49,46,129,0.4);'>
        <div style='font-size:0.72rem;font-weight:800;color:#C4B5FD;text-transform:uppercase;letter-spacing:0.12em;margin-bottom:0.5rem;'>🔮 ML Forecast Engine</div>
        <h1 style='font-family:Outfit;font-size:2rem;font-weight:900;color:#fff;margin:0 0 0.4rem;letter-spacing:-0.025em;'>Groundwater Prediction</h1>
        <p style='color:rgba(237,233,254,0.85);margin:0;font-size:0.95rem;'>Forecast aquifer depths using trained ML regression pipelines and recursive multi-horizon time-series modeling.</p>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.raw_df is None or st.session_state.raw_df.empty:
        st.error("No dataset available. Please load a dataset first.")
    else:
        df = st.session_state.raw_df
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            states_available = sorted(df["State"].unique().tolist())
            selected_state = st.selectbox("Select State", states_available, key="pred_state")
        with col2:
            districts_available = sorted(df[df["State"] == selected_state]["District"].unique().tolist())
            selected_district = st.selectbox("Select District", districts_available, key="pred_dist")
        with col3:
            stations_available = sorted(
                df[(df["State"] == selected_state) & (df["District"] == selected_district)]["Station"].unique().tolist()
            )
            selected_station = st.selectbox("Select Station", stations_available, key="pred_st")
        with col4:
            prediction_horizon = st.selectbox(
                "Prediction Period",
                ["Next 1 month", "Next 3 months", "Next 6 months", "Next 12 months"],
                index=2
            )

        # Advanced Algorithm Override Option
        avail_models = ["Best Performing (Auto-Selected)", "Linear Regression", "Random Forest Regressor", "Gradient Boosting Regressor"]
        selected_algo = st.selectbox("Select Prediction Model Algorithm", avail_models, index=0)
        algo_choice = None if "Auto-Selected" in selected_algo else selected_algo

        predict_button = st.button("🚀 Forecast Future Groundwater Level", type="primary", use_container_width=True)

        if predict_button:
            station_df = df[df["Station"] == selected_station].copy()
            
            if len(station_df) < MIN_OBSERVATIONS_FOR_TRAINING:
                st.warning(
                    f"⚠️ Insufficient historical data: Station {selected_station} has only {len(station_df)} observations. "
                    f"At least {MIN_OBSERVATIONS_FOR_TRAINING} observations are required to produce reliable forecasts."
                )
            else:
                with st.spinner("Executing iterative recursive time-series forecast..."):
                    forecast_res = generate_future_forecast(
                        df_station=station_df,
                        pipeline=st.session_state.model_pipeline,
                        horizon_label=prediction_horizon,
                        model_choice=algo_choice
                    )

                if not forecast_res["success"]:
                    st.error(forecast_res["message"])
                else:
                    st.session_state.latest_forecast = forecast_res
                    st.session_state.latest_forecast_station = selected_station

        # Display results if available in session
        if "latest_forecast" in st.session_state and st.session_state.get("latest_forecast_station") == selected_station:
            res = st.session_state.latest_forecast
            st.divider()

            # Prediction Summary Metrics
            curr = res["latest_recorded_level"]
            pred = res["final_predicted_level"]
            delta = res["difference_mbgl"]
            trend_str = res["trend_status"]

            # Evaluate expert condition for predicted level
            eval_future = expert_system.evaluate_condition(
                current_depth=curr,
                predicted_depth=pred,
                trend_direction=res["trend_direction"]
            )

            m1, m2, m3, m4 = st.columns(4)
            m1.metric(
                "Latest Recorded Level",
                f"{curr:.2f} mbgl",
                f"Recorded: {res['latest_recorded_date']}"
            )
            m2.metric(
                f"Predicted ({res['forecast_horizon_label']})",
                f"{pred:.2f} mbgl",
                f"Horizon: {res['final_predicted_date']}"
            )
            m3.metric(
                "Projected Change (Δ mbgl)",
                f"{delta:+.2f} m",
                "Depth change",
                delta_color="inverse"  # In mbgl, increase is bad (inverse)
            )
            m4.markdown(f"""
            <div style='padding: 0.8rem; background-color: #F8FAFC; border-radius: 8px; border: 1px solid #E2E8F0;'>
                <div style='font-size: 0.8rem; font-weight: 600; color: #64748B;'>EXPECTED CONDITION</div>
                <div style='margin-top: 0.3rem;'>
                    <span class='badge badge-{eval_future["alert_type"]}'>{eval_future["classification"]}</span>
                </div>
                <div style='font-size: 0.75rem; color: #64748B; margin-top: 0.3rem;'>{res['trend_direction']} trend</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # Expected Trend Callout
            if res["trend_direction"] == "Depleting":
                st.warning(f"📉 **Trend Alert:** {res['trend_description']}")
            elif res["trend_direction"] == "Recharging":
                st.success(f"📈 **Positive Recovery:** {res['trend_description']}")
            else:
                st.info(f"⚖️ **Equilibrium:** {res['trend_description']}")

            # Graph 2: Historical vs Predicted Comparison
            st.subheader("📊 Forecast Horizon Projection Trajectory")
            station_df = df[df["Station"] == selected_station].copy()
            fig_fc = plot_forecast_comparison(station_df, res, selected_station)
            st.plotly_chart(fig_fc, use_container_width=True)

            # Step-by-Step Forecast Trajectory Table
            with st.expander("🔍 View Step-by-Step Monthly Forecast Trajectory"):
                df_traj = pd.DataFrame(res["forecast_trajectory"])
                st.dataframe(
                    df_traj[["Step", "Date", "Month_Label", "Season", "Predicted_Level_MBGL"]],
                    column_config={
                        "Step": "Projection Step",
                        "Predicted_Level_MBGL": st.column_config.NumberColumn("Predicted Depth (mbgl)", format="%.2f")
                    },
                    hide_index=True,
                    use_container_width=True
                )

            # Formal Academic Disclaimer
            st.caption(f"ℹ️ **Model Inferred:** {res['model_used']}. {res['disclaimer']}")

# ---------------------------------------------------------
# PAGE 4: VISUALIZATION
# ---------------------------------------------------------
elif selected_page == "📊 Visualization":
    st.markdown("""
    <div style='background:linear-gradient(135deg,#0369A1 0%,#06B6D4 50%,#059669 100%);
                border-radius:20px; padding:1.8rem 2.2rem; margin-bottom:1.5rem;
                box-shadow:0 12px 40px -8px rgba(3,105,161,0.4);'>
        <div style='font-size:0.72rem;font-weight:800;color:#A5F3FC;text-transform:uppercase;letter-spacing:0.12em;margin-bottom:0.5rem;'>📊 Visual Analytics</div>
        <h1 style='font-family:Outfit;font-size:2rem;font-weight:900;color:#fff;margin:0 0 0.4rem;letter-spacing:-0.025em;'>Hydrological Visualizations</h1>
        <p style='color:rgba(224,242,254,0.85);margin:0;font-size:0.95rem;'>Interactive multi-scale visual analytics capturing aquifer health distribution, long-term trends, seasonal dynamics, and model performance.</p>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.raw_df is None or st.session_state.raw_df.empty:
        st.error("No dataset available.")
    else:
        df = st.session_state.raw_df

        # Station selection for localized graphs
        st_list = sorted(df["Station"].unique().tolist())
        sel_station = st.selectbox("Select Station for Localized Analysis", st_list, index=0)
        station_df = df[df["Station"] == sel_station].copy()

        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "Graph 1: Historical Depths",
            "Graph 2: Historical vs Predicted",
            "Graph 3: Monthly Seasonality",
            "Graph 4: Condition Distribution",
            "Graph 5: Model Comparison"
        ])

        with tab1:
            st.markdown("#### Graph 1: Historical Groundwater Depths Over Time")
            st.caption("Illustrates long-term multi-year water table dynamics with linear trend decomposition.")
            fig1 = plot_historical_groundwater(station_df, sel_station)
            st.plotly_chart(fig1, use_container_width=True)

        with tab2:
            st.markdown("#### Graph 2: Historical vs Predicted Groundwater Levels")
            st.caption("Connects recent historical observations to forward recursive machine learning forecasts.")
            if st.session_state.model_pipeline is not None:
                fc_res = generate_future_forecast(station_df, st.session_state.model_pipeline, "Next 12 months")
                fig2 = plot_forecast_comparison(station_df, fc_res, sel_station)
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.warning("Model pipeline not initialized.")

        with tab3:
            st.markdown("#### Graph 3: Groundwater Trend by Month & Seasonal Dynamics")
            st.caption("Highlights cyclical variations: summer pumping depletion (May) versus monsoon recharge replenishment (August/November).")
            fig3 = plot_monthly_seasonality(station_df, sel_station)
            st.plotly_chart(fig3, use_container_width=True)

        with tab4:
            st.markdown("#### Graph 4: Aquifer Condition Distribution Across Monitoring Stations")
            st.caption("Distribution of active monitoring wells classified as SAFE, MODERATE, LOW, or CRITICAL.")
            fig4 = plot_condition_distribution(stations_summary_df)
            st.plotly_chart(fig4, use_container_width=True)

        with tab5:
            st.markdown("#### Graph 5: Machine Learning Model Performance Comparison")
            st.caption("Side-by-side benchmark of MAE, RMSE, and R² scores evaluated on chronological test records.")
            if st.session_state.model_pipeline and st.session_state.model_pipeline.metrics:
                fig5 = plot_model_comparison(st.session_state.model_pipeline.metrics)
                st.plotly_chart(fig5, use_container_width=True)
            else:
                st.info("No trained models found in pipeline.")

# ---------------------------------------------------------
# PAGE 5: EXPERT SYSTEM
# ---------------------------------------------------------
elif selected_page == "🧠 Expert System & Alerts":
    st.markdown("""
    <div style='background:linear-gradient(135deg,#78350F 0%,#D97706 40%,#059669 100%);
                border-radius:20px; padding:1.8rem 2.2rem; margin-bottom:1.5rem;
                box-shadow:0 12px 40px -8px rgba(120,53,15,0.4);'>
        <div style='font-size:0.72rem;font-weight:800;color:#FDE68A;text-transform:uppercase;letter-spacing:0.12em;margin-bottom:0.5rem;'>🧠 Expert Inference Engine</div>
        <h1 style='font-family:Outfit;font-size:2rem;font-weight:900;color:#fff;margin:0 0 0.4rem;letter-spacing:-0.025em;'>Rule-Based Expert System & Early Warning</h1>
        <p style='color:rgba(254,243,199,0.85);margin:0;font-size:0.95rem;'>Transparent IF-THEN hydrological inference engine with rule firing traces, explainable classification, and targeted mitigation plans.</p>
    </div>
    """, unsafe_allow_html=True)

    # Threshold Configuration Sliders
    with st.expander("⚙️ Configure Hydrogeological Thresholds (mbgl)", expanded=False):
        st.caption("Adjust classification boundaries based on specific regional aquifer guidelines or academic demonstration settings.")
        tc1, tc2, tc3 = st.columns(3)
        with tc1:
            new_safe = st.slider("Safe Threshold (Max mbgl)", 1.0, 15.0, float(st.session_state.expert_thresholds["safe_max"]), 0.5)
        with tc2:
            new_mod = st.slider("Moderate Threshold (Max mbgl)", new_safe + 1.0, 25.0, float(st.session_state.expert_thresholds["moderate_max"]), 0.5)
        with tc3:
            new_crit = st.slider("Critical Depletion Threshold (mbgl)", new_mod + 1.0, 50.0, float(st.session_state.expert_thresholds["critical_threshold"]), 1.0)
        
        if st.button("Apply New Thresholds"):
            st.session_state.expert_thresholds = {
                "safe_max": new_safe,
                "moderate_max": new_mod,
                "low_max": new_crit,
                "critical_threshold": new_crit
            }
            expert_system.update_thresholds(new_safe, new_mod, new_crit, new_crit)
            st.success("Thresholds updated successfully! Station summary refreshed.")
            st.rerun()

    if st.session_state.raw_df is None or st.session_state.raw_df.empty:
        st.error("No dataset loaded.")
    else:
        df = st.session_state.raw_df
        # Select Station for Inference Evaluation
        st_selected = st.selectbox("Select Station to Evaluate", sorted(df["Station"].unique().tolist()))
        st_data = df[df["Station"] == st_selected].sort_values(by="Date").reset_index(drop=True)
        curr_depth = float(st_data["Water_Level_MBGL"].iloc[-1])

        # Get prediction if model available
        pred_depth = None
        trend = "Stable"
        if st.session_state.model_pipeline is not None:
            fc = generate_future_forecast(st_data, st.session_state.model_pipeline, "Next 6 months")
            if fc["success"]:
                pred_depth = fc["final_predicted_level"]
                trend = fc["trend_direction"]

        eval_result = expert_system.evaluate_condition(
            current_depth=curr_depth,
            predicted_depth=pred_depth,
            trend_direction=trend
        )

        st.divider()

        # Classification & Alert Header
        status_col, alert_col = st.columns([1, 2])
        with status_col:
            st.markdown(f"""
            <div style='text-align: center; padding: 1.5rem; background-color: #F8FAFC; border-radius: 12px; border: 2px solid {eval_result["badge_color"]};'>
                <div style='font-size: 0.9rem; font-weight: 600; color: #64748B;'>CLASSIFICATION STATUS</div>
                <div style='font-size: 2.2rem; font-weight: 800; color: {eval_result["badge_color"]}; margin: 0.4rem 0;'>
                    {eval_result["classification"]}
                </div>
                <div style='font-size: 0.85rem; color: #64748B;'>Current: {curr_depth:.2f} mbgl | Forecast: {pred_depth:.2f} mbgl</div>
            </div>
            """, unsafe_allow_html=True)

        with alert_col:
            st.markdown(f"""
            <div class='alert-box alert-{eval_result["alert_type"]}' style='height: 100%; display: flex; align-items: center;'>
                <div>
                    <h3 style='margin: 0; font-size: 1.15rem; color: inherit;'>📢 Official System Advisory</h3>
                    <p style='margin: 0.5rem 0 0 0; font-size: 0.95rem; line-height: 1.4;'>
                        {eval_result["alert_message"]}
                    </p>
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Triggered IF-THEN Rules Trace
        st.subheader("📋 Triggered IF-THEN Rules & Reasoning Trace")
        st.caption("Demonstrating explainable AI: the exact logical assertions evaluated by the expert inference engine.")

        for rule in eval_result["triggered_rules"]:
            is_critical = "CRITICAL" in rule.get("action","").upper() or "RULE 4" in rule.get("rule_id","") or "RULE 5" in rule.get("rule_id","")
            card_class = "rule-card rule-card-critical" if is_critical else "rule-card"
            icon = "🔴" if is_critical else "🟢"
            with st.container():
                st.markdown(f"""
                <div class='{card_class}'>
                    <div style='display:flex; align-items:center; gap:0.6rem; margin-bottom:0.5rem;'>
                        <span style='font-size:1.2rem;'>{icon}</span>
                        <span style='font-family:Outfit; font-weight:800; color:{"#9F1239" if is_critical else "#064E3B"}; font-size:0.98rem;'>
                            {rule['rule_id']}: {rule['name']}
                        </span>
                    </div>
                    <div style='font-family: JetBrains Mono, monospace; font-size:0.82rem; background:rgba(15,23,42,0.05); padding:0.5rem 0.8rem; border-radius:6px; margin:0.4rem 0; border-left:3px solid {"#E11D48" if is_critical else "#059669"};'>
                        <span style='color:#6B7280; font-weight:600;'>IF </span><span style='color:{"#9F1239" if is_critical else "#064E3B"};'>{rule['condition']}</span>
                    </div>
                    <div style='font-size:0.85rem; color:#374151; margin-top:0.3rem;'>
                        <span style='font-weight:700; color:{"#E11D48" if is_critical else "#059669"};'>→ THEN </span>{rule['action']}
                    </div>
                </div>
                """, unsafe_allow_html=True)

        # Scientific Explanation
        st.subheader("🔬 Hydrological Explanation")
        for exp in eval_result["explanations"]:
            st.write(f"• {exp}")

        # Actionable Mitigation Measures
        st.subheader("🛠️ Recommended Sustainable Groundwater Management Actions")
        for rec in eval_result["recommendations"]:
            st.info(rec)

# ---------------------------------------------------------
# PAGE 6: MODEL PERFORMANCE
# ---------------------------------------------------------
elif selected_page == "📈 Model Performance":
    st.markdown("""
    <div style='background:linear-gradient(135deg,#1E1B4B 0%,#4338CA 50%,#0D9488 100%);
                border-radius:20px; padding:1.8rem 2.2rem; margin-bottom:1.5rem;
                box-shadow:0 12px 40px -8px rgba(30,27,75,0.45);'>
        <div style='font-size:0.72rem;font-weight:800;color:#A5B4FC;text-transform:uppercase;letter-spacing:0.12em;margin-bottom:0.5rem;'>📈 Model Evaluation</div>
        <h1 style='font-family:Outfit;font-size:2rem;font-weight:900;color:#fff;margin:0 0 0.4rem;letter-spacing:-0.025em;'>Machine Learning Model Performance</h1>
        <p style='color:rgba(224,231,255,0.85);margin:0;font-size:0.95rem;'>Rigorous chronological validation benchmarks, error distributions (MAE, RMSE, R²), and hyperparameter telemetry.</p>
    </div>
    """, unsafe_allow_html=True)

    pipeline = st.session_state.model_pipeline
    if pipeline is None or not pipeline.metrics:
        st.warning("No model metrics available. Please train models in Dataset Management.")
    else:
        # Benchmark Metrics Table
        st.subheader("🏆 Model Comparison Leaderboard")
        metrics_df = format_metrics_table(pipeline.metrics)
        st.dataframe(
            metrics_df,
            hide_index=True,
            use_container_width=True
        )

        st.divider()

        # Training Setup Card
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Selected Algorithm", pipeline.best_model_name)
        c2.metric("Training Samples", f"{pipeline.train_size}")
        c3.metric("Testing Samples", f"{pipeline.test_size}")
        c4.metric("Split Date", f"{pipeline.split_date}")

        st.caption("🔒 **Chronological Split:** 80% train, 20% test without shuffling to strictly prevent future data leakage.")

        # Metric Visual Comparison Chart
        st.subheader("📊 Evaluation Metrics Benchmark")
        fig_comp = plot_model_comparison(pipeline.metrics)
        st.plotly_chart(fig_comp, use_container_width=True)

# ---------------------------------------------------------
# PAGE 7: DATASET MANAGEMENT
# ---------------------------------------------------------
elif selected_page == "📁 Dataset Management":
    st.markdown("""
    <div style='background:linear-gradient(135deg,#064E3B 0%,#059669 40%,#F59E0B 100%);
                border-radius:20px; padding:1.8rem 2.2rem; margin-bottom:1.5rem;
                box-shadow:0 12px 40px -8px rgba(6,78,59,0.4);'>
        <div style='font-size:0.72rem;font-weight:800;color:#FDE68A;text-transform:uppercase;letter-spacing:0.12em;margin-bottom:0.5rem;'>📁 Data Hub</div>
        <h1 style='font-family:Outfit;font-size:2rem;font-weight:900;color:#fff;margin:0 0 0.4rem;letter-spacing:-0.025em;'>Dataset Management & Model Retraining</h1>
        <p style='color:rgba(254,252,232,0.85);margin:0;font-size:0.95rem;'>Ingest custom groundwater CSV files, validate schema integrity, and trigger one-click machine learning model retraining.</p>
    </div>
    """, unsafe_allow_html=True)

    # Preset Dataset Loader
    st.subheader("🔄 Switch Active Dataset")
    ds_col1, ds_col2 = st.columns(2)
    with ds_col1:
        if st.button("Load CGWB National Dataset (18 Stations, 936 Records)", use_container_width=True):
            st.session_state.dataset_path = "data/groundwater_data.csv"
            st.session_state.dataset_label = "CGWB National Standard Dataset (18 Stations)"
            df, report = load_and_validate_dataset(st.session_state.dataset_path)
            st.session_state.raw_df = df
            st.session_state.data_report = report
            st.success("Loaded CGWB National Standard Dataset!")
            st.rerun()

    with ds_col2:
        if st.button("Load Benchmark Sample Dataset (3 Stations, 84 Records)", use_container_width=True):
            st.session_state.dataset_path = "data/sample_data.csv"
            st.session_state.dataset_label = "Sample Benchmark Demo Dataset (3 Stations)"
            df, report = load_and_validate_dataset(st.session_state.dataset_path)
            st.session_state.raw_df = df
            st.session_state.data_report = report
            st.info("Loaded Benchmark Sample Dataset!")
            st.rerun()

    st.divider()

    # Custom CSV File Uploader
    st.subheader("📤 Upload Custom Groundwater CSV Dataset")
    st.caption("Upload your own CSV containing groundwater measurements. Mandatory columns: `Date`, `State`, `District`, `Station`, `Water_Level_MBGL`.")

    uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"])

    if uploaded_file is not None:
        with st.spinner("Validating and parsing uploaded dataset..."):
            df_uploaded, rep = load_and_validate_dataset(uploaded_file)

        if not rep["valid"]:
            st.error(f"❌ Validation Failed: {rep['message']}")
            st.write("Expected columns:", REQUIRED_COLUMNS)
        else:
            st.success(f"✅ Validation Passed! Found {rep['total_rows']} rows across {rep['stations_count']} stations.")
            
            # Show Health Summary
            h1, h2, h3, h4 = st.columns(4)
            h1.metric("Rows", rep["total_rows"])
            h2.metric("Stations", rep["stations_count"])
            h3.metric("Date Span", f"{rep['date_min']} to {rep['date_max']}")
            h4.metric("Deduplicated", rep["duplicate_count"])

            st.dataframe(df_uploaded.head(10), use_container_width=True)

            if st.button("📥 Apply & Activate Uploaded Dataset", type="primary"):
                # Save uploaded file to data/custom_data.csv
                custom_path = os.path.join("data", "custom_data.csv")
                df_uploaded.to_csv(custom_path, index=False)
                st.session_state.dataset_path = custom_path
                st.session_state.dataset_label = f"Uploaded Custom Dataset ({uploaded_file.name})"
                st.session_state.raw_df = df_uploaded
                st.session_state.data_report = rep
                st.success("Uploaded dataset activated! You can now retrain the models.")
                st.rerun()

    # Model Retraining Section
    st.divider()
    st.subheader("⚡ Train / Retrain Machine Learning Model Pipeline")
    st.caption("Retrains Linear Regression, Random Forest, and Gradient Boosting models on the active dataset using chronological validation.")

    retrain_station = st.selectbox(
        "Select Reference Station for Pipeline Training",
        sorted(st.session_state.raw_df["Station"].unique().tolist()) if st.session_state.raw_df is not None else []
    )

    if st.button("⚙️ Start Model Retraining", type="primary"):
        if st.session_state.raw_df is None:
            st.error("No active dataset to train on.")
        else:
            with st.spinner(f"Retraining models on {retrain_station}..."):
                st_data = prepare_station_dataset(st.session_state.raw_df, retrain_station)
                if len(st_data) < MIN_OBSERVATIONS_FOR_TRAINING:
                    st.error(f"Station {retrain_station} has only {len(st_data)} records, minimum {MIN_OBSERVATIONS_FOR_TRAINING} required.")
                else:
                    new_pipeline = GroundwaterModelPipeline(station_name=retrain_station)
                    t_res = new_pipeline.train_and_evaluate_all(st_data)
                    
                    if t_res["success"]:
                        new_pipeline.save_model("models")
                        st.session_state.model_pipeline = new_pipeline
                        st.success(f"🎉 Models successfully retrained! Best algorithm: **{t_res['best_model']}**")
                        st.dataframe(format_metrics_table(t_res["metrics"]), use_container_width=True)
                    else:
                        st.error(t_res["message"])
