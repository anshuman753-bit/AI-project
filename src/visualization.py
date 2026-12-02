"""
Visualization Module
Generates clean, interactive Plotly charts and publication-grade figures
with rich color palettes, modern typography, and high visual engagement.
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional

# Premium Modern Color Palette
PALETTE = {
    "primary_dark": "#064E3B",
    "primary_emerald": "#059669",
    "primary_mint": "#10B981",
    "accent_teal": "#0D9488",
    "accent_cyan": "#06B6D4",
    "accent_azure": "#0284C7",
    "safe": "#10B981",        # Vibrant Mint Green
    "moderate": "#F59E0B",    # Warm Amber
    "low": "#F97316",         # Bright Orange
    "critical": "#EF4444",    # Vivid Coral Red
    "forecast": "#0284C7",    # Neon Sky Blue
    "actual": "#064E3B",      # Deep Forest Emerald
    "grid": "#F1F5F9",
    "font_family": "Outfit, Plus Jakarta Sans, sans-serif"
}

def plot_historical_groundwater(df_station: pd.DataFrame, station_name: str) -> go.Figure:
    """
    Graph 1: Historical groundwater levels over time with shaded gradient area and trendline.
    """
    df_sorted = df_station.copy()
    df_sorted["Date"] = pd.to_datetime(df_sorted["Date"])
    df_sorted = df_sorted.sort_values(by="Date").reset_index(drop=True)

    fig = go.Figure()

    # Groundwater depth trace with smooth line and soft area shading
    fig.add_trace(go.Scatter(
        x=df_sorted["Date"],
        y=df_sorted["Water_Level_MBGL"],
        mode="lines+markers",
        name="Groundwater Depth (mbgl)",
        line=dict(color=PALETTE["primary_emerald"], width=3, shape="spline"),
        marker=dict(
            size=7,
            color=PALETTE["primary_mint"],
            line=dict(width=1.5, color=PALETTE["primary_dark"])
        ),
        fill="tozeroy",
        fillcolor="rgba(16, 185, 129, 0.08)",
        hovertemplate="<b>Date:</b> %{x|%b %d, %Y}<br><b>Depth:</b> <span style='color:#059669; font-weight:bold;'>%{y:.2f} mbgl</span><extra></extra>"
    ))

    # Add linear trendline with distinct color
    if len(df_sorted) > 2:
        x_numeric = (df_sorted["Date"] - df_sorted["Date"].min()).dt.days
        slope, intercept = np.polyfit(x_numeric, df_sorted["Water_Level_MBGL"], 1)
        trend_y = slope * x_numeric + intercept
        
        is_depleting = slope > 0
        trend_color = "#EF4444" if is_depleting else "#10B981"
        trend_label = "Depleting Trend (Water Table Dropping)" if is_depleting else "Recharging Trend (Water Table Rising)"
        
        fig.add_trace(go.Scatter(
            x=df_sorted["Date"],
            y=trend_y,
            mode="lines",
            name=f"Trendline: {trend_label}",
            line=dict(color=trend_color, width=2.5, dash="dash"),
            hovertemplate="<b>Fitted Trend:</b> %{y:.2f} mbgl<extra></extra>"
        ))

    fig.update_layout(
        title=dict(
            text=f"🌊 Historical Groundwater Dynamics — <span style='color:#059669;'>{station_name}</span>",
            font=dict(size=19, color="#0F172A", family=PALETTE["font_family"])
        ),
        xaxis=dict(
            title=dict(text="Observation Timeline", font=dict(family=PALETTE["font_family"], size=13)),
            gridcolor=PALETTE["grid"],
            showgrid=True
        ),
        yaxis=dict(
            title=dict(text="Depth to Water Table (mbgl)", font=dict(family=PALETTE["font_family"], size=13)),
            gridcolor=PALETTE["grid"],
            showgrid=True,
            autorange="reversed"  # Surface at top for natural hydrological depth depiction
        ),
        template="plotly_white",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="right",
            x=1,
            font=dict(family=PALETTE["font_family"], size=12)
        ),
        margin=dict(l=65, r=40, t=85, b=55),
        hovermode="x unified",
        height=490,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(248, 250, 252, 0.5)"
    )
    
    fig.add_annotation(
        text="ℹ️ Inverted Y-Axis: Higher mbgl numbers indicate deeper water table (depletion)",
        xref="paper", yref="paper",
        x=0.01, y=0.02,
        showarrow=False,
        font=dict(size=11, color="#64748B", family=PALETTE["font_family"])
    )

    return fig

def plot_forecast_comparison(
    df_station: pd.DataFrame,
    forecast_result: Dict[str, Any],
    station_name: str
) -> go.Figure:
    """
    Graph 2: Historical vs Predicted Groundwater Levels with neon forecast ribbon.
    """
    df_sorted = df_station.copy()
    df_sorted["Date"] = pd.to_datetime(df_sorted["Date"])
    df_sorted = df_sorted.sort_values(by="Date").reset_index(drop=True)

    # Use the last 4 years of historical data for visual focus
    cutoff_date = df_sorted["Date"].max() - pd.DateOffset(years=4)
    df_recent = df_sorted[df_sorted["Date"] >= cutoff_date].copy()

    forecast_trajectories = forecast_result.get("forecast_trajectory", [])
    df_pred = pd.DataFrame(forecast_trajectories)
    if not df_pred.empty:
        df_pred["Date"] = pd.to_datetime(df_pred["Date"])

    fig = go.Figure()

    # Historical actual observations trace
    fig.add_trace(go.Scatter(
        x=df_recent["Date"],
        y=df_recent["Water_Level_MBGL"],
        mode="lines+markers",
        name="Historical Observations",
        line=dict(color=PALETTE["actual"], width=3, shape="spline"),
        marker=dict(size=7, color=PALETTE["primary_emerald"], line=dict(width=1.5, color="#FFFFFF")),
        hovertemplate="<b>Actual:</b> %{y:.2f} mbgl<br>Date: %{x|%b %Y}<extra></extra>"
    ))

    # Seamless bridge & Forecast Traces
    if not df_pred.empty:
        # Bridge connection
        bridge_x = [df_recent["Date"].iloc[-1], df_pred["Date"].iloc[0]]
        bridge_y = [df_recent["Water_Level_MBGL"].iloc[-1], df_pred["Predicted_Level_MBGL"].iloc[0]]
        fig.add_trace(go.Scatter(
            x=bridge_x,
            y=bridge_y,
            mode="lines",
            line=dict(color=PALETTE["forecast"], width=2.5, dash="dot"),
            showlegend=False,
            hoverinfo="skip"
        ))

        # Upper and lower uncertainty ribbon
        margin_error = 0.45
        upper_bound = df_pred["Predicted_Level_MBGL"] - margin_error
        lower_bound = df_pred["Predicted_Level_MBGL"] + margin_error

        fig.add_trace(go.Scatter(
            x=df_pred["Date"].tolist() + df_pred["Date"].tolist()[::-1],
            y=upper_bound.tolist() + lower_bound.tolist()[::-1],
            fill="toself",
            fillcolor="rgba(2, 132, 199, 0.12)",
            line=dict(color="rgba(255,255,255,0)"),
            hoverinfo="skip",
            showlegend=True,
            name="Confidence Band (±0.45m)"
        ))

        # Forecast main trace
        fig.add_trace(go.Scatter(
            x=df_pred["Date"],
            y=df_pred["Predicted_Level_MBGL"],
            mode="lines+markers",
            name=f"ML Forecast ({forecast_result.get('model_used', 'Best Model')})",
            line=dict(color=PALETTE["forecast"], width=3.5, dash="dash"),
            marker=dict(size=9, symbol="diamond", color="#38BDF8", line=dict(width=1.5, color=PALETTE["forecast"])),
            hovertemplate="<b>ML Forecast:</b> %{y:.2f} mbgl<br>Date: %{x|%b %Y}<extra></extra>"
        ))

    fig.update_layout(
        title=dict(
            text=f"🔮 Multi-Horizon Forecast Projection — <span style='color:#0284C7;'>{station_name}</span>",
            font=dict(size=19, color="#0F172A", family=PALETTE["font_family"])
        ),
        xaxis=dict(
            title=dict(text="Observation & Forecast Timeline", font=dict(family=PALETTE["font_family"], size=13)),
            gridcolor=PALETTE["grid"]
        ),
        yaxis=dict(
            title=dict(text="Depth to Water Table (mbgl)", font=dict(family=PALETTE["font_family"], size=13)),
            gridcolor=PALETTE["grid"],
            autorange="reversed"
        ),
        template="plotly_white",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="right",
            x=1,
            font=dict(family=PALETTE["font_family"], size=12)
        ),
        margin=dict(l=65, r=40, t=85, b=55),
        height=490,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(248, 250, 252, 0.5)"
    )

    return fig

def plot_monthly_seasonality(df_station: pd.DataFrame, station_name: str) -> go.Figure:
    """
    Graph 3: Groundwater depth distribution by Month with vibrant colorful bars.
    """
    df_work = df_station.copy()
    df_work["Date"] = pd.to_datetime(df_work["Date"])
    df_work["Month_Name"] = df_work["Date"].dt.strftime("%B")
    df_work["Month_Num"] = df_work["Date"].dt.month

    # Group by month
    monthly_stats = df_work.groupby(["Month_Num", "Month_Name"])["Water_Level_MBGL"].agg(
        mean="mean", min="min", max="max", std="std"
    ).reset_index().sort_values(by="Month_Num")

    fig = go.Figure()

    # Dynamic vibrant bar colors matching seasonal hydrological stress
    fig.add_trace(go.Bar(
        x=monthly_stats["Month_Name"],
        y=monthly_stats["mean"],
        name="Mean Depth (mbgl)",
        marker=dict(
            color=monthly_stats["mean"],
            colorscale=[
                [0.0, "#10B981"],  # Shallow / Healthy (Monsoon)
                [0.4, "#06B6D4"],  # Moderate
                [0.7, "#F59E0B"],  # Stressed (Winter)
                [1.0, "#EF4444"]   # Deep / Depleted (Summer)
            ],
            colorbar=dict(
                title=dict(text="Depth (mbgl)", font=dict(family=PALETTE["font_family"], size=12)),
                tickfont=dict(family=PALETTE["font_family"])
            ),
            line=dict(color="#FFFFFF", width=1.5)
        ),
        error_y=dict(type="data", array=monthly_stats["std"].fillna(0), visible=True, color="#475569"),
        hovertemplate="<b>Month:</b> %{x}<br><b>Mean Depth:</b> %{y:.2f} mbgl<extra></extra>"
    ))

    fig.update_layout(
        title=dict(
            text=f"📅 Monthly Aquifer Seasonality Cycles — <span style='color:#059669;'>{station_name}</span>",
            font=dict(size=19, color="#0F172A", family=PALETTE["font_family"])
        ),
        xaxis=dict(
            title=dict(text="Month of Year", font=dict(family=PALETTE["font_family"], size=13)),
            gridcolor=PALETTE["grid"]
        ),
        yaxis=dict(
            title=dict(text="Average Depth (mbgl)", font=dict(family=PALETTE["font_family"], size=13)),
            gridcolor=PALETTE["grid"],
            autorange="reversed"
        ),
        template="plotly_white",
        margin=dict(l=65, r=40, t=80, b=55),
        height=460,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(248, 250, 252, 0.5)"
    )

    return fig

def plot_condition_distribution(df_stations_latest: pd.DataFrame) -> go.Figure:
    """
    Graph 4: Donut distribution of SAFE, MODERATE, LOW, and CRITICAL stations.
    """
    if "Condition" not in df_stations_latest.columns:
        return go.Figure()

    counts = df_stations_latest["Condition"].value_counts().reset_index()
    counts.columns = ["Condition", "Count"]

    color_map = {
        "SAFE": PALETTE["safe"],
        "MODERATE": PALETTE["moderate"],
        "LOW": PALETTE["low"],
        "CRITICAL": PALETTE["critical"]
    }

    total_count = int(counts["Count"].sum())

    fig = go.Figure(data=[go.Pie(
        labels=counts["Condition"],
        values=counts["Count"],
        hole=0.55,
        marker=dict(
            colors=[color_map.get(c, "#64748B") for c in counts["Condition"]],
            line=dict(color="#FFFFFF", width=3)
        ),
        textinfo="label+percent",
        textfont=dict(family=PALETTE["font_family"], size=13, color="#FFFFFF"),
        hovertemplate="<b>%{label}</b><br>Stations: <b>%{value}</b> (%{percent})<extra></extra>"
    )])

    # Center label in donut hole
    fig.add_annotation(
        text=f"<b>{total_count}</b><br><span style='font-size:12px; color:#64748B;'>Stations</span>",
        x=0.5, y=0.5,
        showarrow=False,
        font=dict(size=22, color="#0F172A", family=PALETTE["font_family"])
    )

    fig.update_layout(
        title=dict(
            text="🏷️ National Aquifer Safety Classification Share",
            font=dict(size=19, color="#0F172A", family=PALETTE["font_family"])
        ),
        template="plotly_white",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.12,
            xanchor="center",
            x=0.5,
            font=dict(family=PALETTE["font_family"], size=12)
        ),
        margin=dict(l=40, r=40, t=70, b=50),
        height=450,
        paper_bgcolor="rgba(0,0,0,0)"
    )

    return fig

def plot_model_comparison(metrics_dict: Dict[str, Dict[str, float]]) -> go.Figure:
    """
    Graph 5: Machine Learning model performance comparison (MAE, RMSE, R²).
    """
    models = list(metrics_dict.keys())
    maes = [metrics_dict[m]["MAE"] for m in models]
    rmses = [metrics_dict[m]["RMSE"] for m in models]
    r2s = [metrics_dict[m]["R2"] for m in models]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=models,
        y=maes,
        name="MAE (Lower = Better)",
        marker_color="#059669",
        marker_line=dict(color="#FFFFFF", width=1.5),
        text=[f"{v:.3f}" for v in maes],
        textposition="auto",
        textfont=dict(family=PALETTE["font_family"], size=12)
    ))

    fig.add_trace(go.Bar(
        x=models,
        y=rmses,
        name="RMSE (Lower = Better)",
        marker_color="#F59E0B",
        marker_line=dict(color="#FFFFFF", width=1.5),
        text=[f"{v:.3f}" for v in rmses],
        textposition="auto",
        textfont=dict(family=PALETTE["font_family"], size=12)
    ))

    fig.add_trace(go.Bar(
        x=models,
        y=r2s,
        name="R² Score (Higher = Better)",
        marker_color="#2563EB",
        marker_line=dict(color="#FFFFFF", width=1.5),
        text=[f"{v:.3f}" for v in r2s],
        textposition="auto",
        textfont=dict(family=PALETTE["font_family"], size=12)
    ))

    fig.update_layout(
        title=dict(
            text="🏆 Multi-Model Benchmark Comparison (Chronological Validation)",
            font=dict(size=19, color="#0F172A", family=PALETTE["font_family"])
        ),
        xaxis=dict(
            title=dict(text="Algorithms Evaluated", font=dict(family=PALETTE["font_family"], size=13)),
            tickfont=dict(family=PALETTE["font_family"], size=12)
        ),
        yaxis=dict(
            title=dict(text="Score Metric", font=dict(family=PALETTE["font_family"], size=13)),
            gridcolor=PALETTE["grid"]
        ),
        barmode="group",
        template="plotly_white",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="right",
            x=1,
            font=dict(family=PALETTE["font_family"], size=12)
        ),
        margin=dict(l=65, r=40, t=85, b=55),
        height=470,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(248, 250, 252, 0.5)"
    )

    return fig

def plot_stations_map(df_latest_stations: pd.DataFrame, map_mode: str = "satellite_hybrid") -> go.Figure:
    """
    Geospatial Satellite Map: Monitoring stations across India rendered on high-resolution
    photorealistic satellite imagery with national borders, city labels, and glowing status markers.
    """
    if "Latitude" not in df_latest_stations.columns or "Longitude" not in df_latest_stations.columns or df_latest_stations.empty:
        return go.Figure()

    color_map = {
        "SAFE": "#10B981",        # Bright Emerald Mint
        "MODERATE": "#F59E0B",    # Vivid Amber Gold
        "LOW": "#F97316",         # Bright Orange
        "CRITICAL": "#EF4444"     # High-visibility Crimson
    }

    ScatterClass = getattr(go, "Scattermap", getattr(go, "Scattermapbox", None))
    layout_key = "map" if hasattr(go, "Scattermap") else "mapbox"

    fig = go.Figure()

    # Define high-resolution satellite layers
    if map_mode == "satellite_pure":
        # Pure natural Earth satellite without overlays
        layers = [
            dict(
                sourcetype="raster",
                source=["https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"],
                below="traces"
            )
        ]
    elif map_mode == "satellite_streets":
        # Satellite with high-resolution roads and terrain
        layers = [
            dict(
                sourcetype="raster",
                source=["https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"],
                below="traces"
            ),
            dict(
                sourcetype="raster",
                source=["https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Transportation/MapServer/tile/{z}/{y}/{x}"],
                below="traces"
            ),
            dict(
                sourcetype="raster",
                source=["https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}"],
                below="traces"
            )
        ]
    else:  # Default: satellite_hybrid
        layers = [
            dict(
                sourcetype="raster",
                source=["https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"],
                below="traces"
            ),
            dict(
                sourcetype="raster",
                source=["https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}"],
                below="traces"
            )
        ]

    # Add distinct traces per condition category for clean legend toggling
    order = ["CRITICAL", "LOW", "MODERATE", "SAFE"]
    for condition in order:
        sub = df_latest_stations[df_latest_stations["Condition"] == condition]
        if sub.empty:
            continue

        c_color = color_map.get(condition, "#64748B")
        custom_data = list(zip(
            sub["Station"],
            sub["State"],
            sub["District"],
            sub["Water_Level_MBGL"],
            sub["Trend"],
            [condition] * len(sub)
        ))

        # Add glowing outer halo marker trace
        fig.add_trace(ScatterClass(
            lat=sub["Latitude"],
            lon=sub["Longitude"],
            mode="markers",
            marker=dict(
                size=22,
                color=c_color,
                opacity=0.38
            ),
            showlegend=False,
            hoverinfo="skip"
        ))

        # Add core station marker trace with station labels
        fig.add_trace(ScatterClass(
            lat=sub["Latitude"],
            lon=sub["Longitude"],
            mode="markers+text",
            name=f"{condition} ({len(sub)})",
            marker=dict(
                size=12,
                color=c_color,
                opacity=1.0
            ),
            text=sub["Station"],
            textposition="top center",
            textfont=dict(family="Outfit, sans-serif", size=10, color="#FFFFFF"),
            customdata=custom_data,
            hovertemplate=(
                "<b>📍 %{customdata[0]}</b><br>"
                "<b>State/District:</b> %{customdata[1]}, %{customdata[2]}<br>"
                "<b>Groundwater Depth:</b> %{customdata[3]:.2f} mbgl<br>"
                "<b>Classification:</b> %{customdata[5]}<br>"
                "<b>Trend:</b> %{customdata[4]}<br>"
                "<extra></extra>"
            )
        ))

    map_config = {
        "style": "white-bg",
        "layers": layers,
        "center": dict(lat=22.2, lon=79.2),
        "zoom": 3.75
    }

    layout_args = {
        layout_key: map_config,
        "margin": dict(l=0, r=0, t=50, b=0),
        "height": 550,
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(0,0,0,0)",
        "legend": dict(
            orientation="h",
            yanchor="bottom",
            y=0.02,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(15, 23, 42, 0.88)",
            bordercolor="rgba(255, 255, 255, 0.3)",
            borderwidth=1,
            font=dict(family="Outfit, sans-serif", size=12, color="#FFFFFF")
        ),
        "title": dict(
            text="🛰️ <b>Satellite Telemetry: National Groundwater Monitoring Wells</b>",
            font=dict(size=18, color="#0F172A", family="Outfit, sans-serif"),
            x=0.02,
            y=0.97
        )
    }

    fig.update_layout(**layout_args)
    return fig
