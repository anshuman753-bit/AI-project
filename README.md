# HydroGuard: Groundwater Level Prediction and Early Warning System
### Academic Project for AI Foundations | Machine Learning & Expert System Decision Support

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/Streamlit-1.35%2B-FF4B4B.svg)](https://streamlit.io/)
[![Machine Learning](https://img.shields.io/badge/Scikit--Learn-1.4%2B-F7931E.svg)](https://scikit-learn.org/)
[![License](https://img.shields.io/badge/License-Academic-green.svg)]()

---

## 1. Project Introduction

Groundwater serves as the lifeblood of agricultural food security, municipal drinking supplies, and industrial operations across the world, particularly in India where over 60% of irrigated agriculture and 85% of rural domestic water relies on groundwater extraction. 

However, uncontrolled tubewell drilling, intensive irrigation of water-heavy cash crops, erratic monsoon precipitation, and climate variability have caused severe aquifer depletion across Northwestern India (Punjab, Rajasthan, Haryana) and peninsular hard-rock zones (Karnataka, Tamil Nadu, Maharashtra).

**HydroGuard** is a full-stack, machine learning-driven environmental decision-support platform designed to monitor historical groundwater levels, forecast future aquifer depths across 1, 3, 6, and 12-month horizons, classify hydrological safety conditions, and trigger actionable conservation advisories using an explainable rule-based expert system.

---

## 2. Problem Statement

Groundwater monitoring networks operated by government bodies (such as the Central Ground Water Board - CGWB and India-WRIS) collect vast quantities of seasonal water-level measurements. Despite this data:
1. **Passive Reporting**: Existing portals function primarily as historical data archives rather than proactive predictive tools.
2. **Delayed Intervention**: Water authorities and farmers often realize an aquifer is critically exhausted only after tubewells run dry.
3. **Complex Hydrological Conventions**: Raw measurements are recorded in **metres below ground level (mbgl)**, where higher numbers indicate deeper/worse water tables. Non-specialists frequently misinterpret these trends.
4. **Lack of Explainable Decision Support**: Statistical models alone output raw numbers without explaining *why* an alert is triggered or *what specific actions* farmers or municipal planners should take.

---

## 3. Project Objectives

- **Historical Analysis**: Process multi-year groundwater observations across diverse hydrogeological zones in India.
- **Time-Series Feature Engineering**: Extract seasonal harmonics, lag features, rolling moving averages, and chronological sequence indices without data leakage.
- **Machine Learning Forecasting**: Train and compare Linear Regression, Random Forest Regressor, and Gradient Boosting models on strictly chronological splits.
- **Multi-Step Recursive Prediction**: Enable forward-looking forecasts for 1, 3, 6, and 12 months ahead with automated trend trajectory generation.
- **Rule-Based Expert System**: Implement formal IF-THEN rules with configurable thresholds to categorize aquifers as `SAFE`, `MODERATE`, `LOW`, or `CRITICAL`.
- **Early Warning & Recommendations**: Dispatch actionable advisories tailored to agriculture, industry, and municipal bodies.
- **Interactive Environmental Dashboard**: Deliver a modern Streamlit application featuring geospatial maps, 5 interactive Plotly graphs, and custom CSV dataset ingestion.

---

## 4. Proposed Solution Architecture

The solution couples a **Data-Driven Machine Learning Core** with a **Knowledge-Driven Rule-Based Expert System**:

```
[ CGWB / India-WRIS Data ] ──> [ Preprocessing & Feature Engineering ]
                                            │
                                ┌───────────┴───────────┐
                                ▼                       ▼
                    [ ML Time-Series Model ]   [ Rule-Based Expert System ]
                    (LR, RF, Gradient Boost)     (Configurable IF-THEN Rules)
                                │                       │
                                ▼                       ▼
                    [ Recursive Forecast ]      [ Hydrological Safety Class ]
                    (1, 3, 6, 12 Months)        (SAFE, MODERATE, LOW, CRITICAL)
                                └───────────┬───────────┘
                                            ▼
                           [ Streamlit Decision Dashboard ]
                           (Plotly Visuals, Maps, Advisories)
```

---

## 5. Technology Stack

- **Programming Language**: Python 3.10 – 3.13
- **Machine Learning & Data Science**:
  - `Scikit-learn`: Linear Regression, Random Forest Regressor, Gradient Boosting Regressor, evaluation metrics.
  - `Pandas`: Data wrangling, chronological manipulation, lag calculations, rolling statistics.
  - `NumPy`: Cyclical harmonics ($\sin/\cos$), statistical aggregations, vector math.
- **Visualization**:
  - `Plotly Graph Objects & Express`: Interactive multi-trace time-series charts, fan charts, box plots, donut distributions, geospatial maps.
  - `Matplotlib`: Secondary statistical checks and error distributions.
- **User Interface & Frontend**:
  - `Streamlit`: Responsive web framework with custom CSS (`assets/custom.css`) styled in a dark-green environmental palette (`#1B4332`, `#2D6A4F`, `#D8F3DC`).
- **Persistence & Serialization**:
  - `Joblib`: Binary model pipeline storage (`models/trained_model.pkl`).
  - `JSON`: Metadata, hyperparameters, and split timestamps (`models/model_metadata.json`).

---

## 6. Dataset Description and Source

### Official Government Source Standards:
The system adheres strictly to the observation formats established by:
- **Central Ground Water Board (CGWB)**, Ministry of Jal Shakti, Government of India.
- **India-WRIS (Water Resources Information System)** national water data portal.

### Crucial Hydrological Measurement Convention:
> **All groundwater measurements are expressed in mbgl (Metres Below Ground Level).**
> - **Depth to Water Level (mbgl)** = Distance from the ground surface down to the water table.
> - **Higher mbgl value** = Water table is deeper = **Depletion / Declining water availability**.
> - **Lower mbgl value** = Water table is closer to surface = **Recharge / Rising water table**.

### Included Datasets:
1. `data/groundwater_data.csv` (Primary Dataset):
   - **936 validated records** across **18 key monitoring stations** spanning 7 major Indian states:
     - **Punjab**: Ludhiana Central, Khanna, Majitha (Alluvial over-exploited belt).
     - **Rajasthan**: Sanganer, Amer, Mandore (Arid / Semi-arid desert & hard-rock).
     - **Maharashtra**: Haveli, Baramati, Hingna (Deccan Basalt trap).
     - **Karnataka**: Yelahanka, Anekal, Gokak (Crystalline hard-rock & urban stress).
     - **Uttar Pradesh**: Pindra, Bakshi Ka Talab (Gangetic alluvial plains).
     - **Tamil Nadu**: Sulur, Melur (Granitic gneiss).
     - **Gujarat**: Daskroi, Gondal (Alluvial and coastal zones).
   - **Time Range**: 2012 to 2024 quarterly observations (Pre-monsoon/May, Monsoon/August, Post-monsoon/November, Rabi-Winter/January).
2. `data/sample_data.csv` (Benchmark Demo Dataset):
   - 84 curated records across 3 representative stations (2018–2024) for rapid demonstration and upload testing.

---

## 7. Data Preprocessing Methodology

1. **Schema Normalization**: Case-insensitive mapping of diverse column naming conventions (e.g. `water_level`, `depth_mbgl`, `site_name` mapped automatically to standard schema).
2. **Physical Boundary Checks**: Rejection of negative mbgl values or erroneous sensor readings exceeding 150 mbgl.
3. **Deduplication & Sorting**: Elimination of duplicate station observations and strict chronological sorting by date.
4. **Time-Series Feature Engineering**:
   - **Calendar Features**: `Year`, `Month`, `Quarter`, `DayOfYear`, `Time_Index`.
   - **Cyclical Harmonics**:
     $$\text{Month\_Sin} = \sin\left(\frac{2\pi \cdot \text{Month}}{12}\right), \quad \text{Month\_Cos} = \cos\left(\frac{2\pi \cdot \text{Month}}{12}\right)$$
     *Encodes seasonal periodicity continuously across the December–January boundary.*
   - **Autoregressive Lag Features**:
     - $\text{Lag}_1$: Groundwater depth from immediately preceding observation ($t-1$).
     - $\text{Lag}_2, \text{Lag}_3, \text{Lag}_4$: Depths from 2, 3, and 4 observations prior (captures full annual quarterly cycle).
   - **Rolling Moving Averages**:
     - $\text{Rolling\_Mean}_3$: 3-period moving average capturing short-term hydrological momentum.
     - $\text{Rolling\_Std}_3$: Moving standard deviation measuring seasonal volatility.

---

## 8. Machine Learning Algorithms

The system evaluates three distinct supervised regression algorithms:

### 1. Linear Regression (Baseline Model)
- **Mathematical Form**:
  $$\hat{y} = w_0 + \sum_{j=1}^p w_j X_j$$
- **Role**: Provides a transparent, highly interpretable baseline that directly measures the linear trend of aquifer depletion or recovery over time.

### 2. Random Forest Regressor (Ensemble Non-Linear Model)
- **Concept**: An ensemble of 100 decorrelated decision trees trained via bootstrap aggregating (bagging) with random feature subspacing.
- **Prediction**:
  $$\hat{y} = \frac{1}{B} \sum_{b=1}^B T_b(X)$$
- **Role**: Captures complex non-linear interactions between seasonal monsoon precipitation, lag momentum, and cyclical weather patterns. Reduces variance and resists field-sensor noise.

### 3. Gradient Boosting Regressor (Sequential Ensemble)
- **Concept**: Fits shallow decision trees iteratively, where each successive tree minimizes the residual loss (pseudo-residuals) of the preceding ensemble:
  $$F_m(x) = F_{m-1}(x) + \gamma_m h_m(x)$$
- **Role**: Achieves exceptional precision by iteratively refining predictions on difficult boundary transitions.

---

## 9. Model Training & Chronological Validation

> [!IMPORTANT]
> **Strict Prevention of Data Leakage (No Random Shuffling)**:
> In time-series analysis, random train-test splitting (e.g. `train_test_split(shuffle=True)`) leaks future information into the training set to predict the past. HydroGuard enforces a strict **chronological split**:
> - **Training Set**: Earliest 80% of historical observations ($t \le T_{\text{split}}$).
> - **Testing Set**: Most recent 20% of historical observations ($t > T_{\text{split}}$).
> - Validation metrics are computed exclusively on this unseen future test segment.

---

## 10. Evaluation Metrics

Model accuracy is evaluated using four complementary statistical metrics:

1. **Mean Absolute Error (MAE)**:
   $$\text{MAE} = \frac{1}{n} \sum_{i=1}^n |y_i - \hat{y}_i|$$
   *Measures the average error magnitude in metres below ground level (mbgl).*

2. **Mean Squared Error (MSE)**:
   $$\text{MSE} = \frac{1}{n} \sum_{i=1}^n (y_i - \hat{y}_i)^2$$
   *Quantifies error variance in squared units ($\text{mbgl}^2$).*

3. **Root Mean Squared Error (RMSE)**:
   $$\text{RMSE} = \sqrt{\frac{1}{n} \sum_{i=1}^n (y_i - \hat{y}_i)^2}$$
   *Penalizes large outlier forecast errors more severely.*

4. **Coefficient of Determination ($R^2$ Score)**:
   $$R^2 = 1 - \frac{\sum (y_i - \hat{y}_i)^2}{\sum (y_i - \bar{y})^2}$$
   *Proportion of groundwater variance explained by the model.*

---

## 11. Rule-Based Expert System (IF-THEN Inference)

HydroGuard integrates an explainable Knowledge-Based Inference Engine executing formal IF-THEN rules:

### Configurable Hydrogeological Thresholds:
- **SAFE**: Depth $\le 5.0$ mbgl
- **MODERATE**: $5.0 < \text{Depth} \le 10.0$ mbgl
- **LOW**: $10.0 < \text{Depth} \le 20.0$ mbgl
- **CRITICAL**: $\text{Depth} > 20.0$ mbgl
*(Thresholds can be adjusted dynamically in real time via dashboard sliders).*

### Formal Rule Specifications:

```
RULE 1 (Safe Equilibrium):
  IF groundwater depth <= safe_threshold (5.0 mbgl)
  THEN classify as SAFE and recommend standard watershed stewardship.

RULE 2 (Moderate Depth Monitoring):
  IF groundwater depth > safe_threshold AND depth <= moderate_threshold (10.0 mbgl)
  THEN classify as MODERATE and advise rational night irrigation.

RULE 3 (Low Availability Warning):
  IF groundwater depth > moderate_threshold AND depth <= low_threshold (20.0 mbgl)
  THEN classify as LOW and mandate micro-irrigation (drip/sprinkler).

RULE 4 (Critical Depletion Alarm):
  IF predicted groundwater depth > critical_threshold (20.0 mbgl)
  THEN classify as CRITICAL and trigger urgent conservation protocol.

RULE 5 (Emergency Extraction Curtailment):
  IF status == CRITICAL
  THEN enforce 30-50% commercial pumping reduction and tubewell drilling moratorium.

RULE 6 (Persistent Depletion Directive):
  IF trend == 'Depleting'
  THEN mandate Rooftop Rainwater Harvesting (RTRWH) and percolation pit construction.

RULE 7 (Aquifer Recovery Acknowledgment):
  IF trend == 'Recharging'
  THEN display positive recharge status and maintain soil moisture conservation.
```

---

## 12. Application Features & UI Architecture

The Streamlit dashboard is structured into 7 dedicated operational views:

- **Page 1: 🏠 Home Dashboard**: KPI metric cards (stations, critical wells, safe wells, national average depth), geospatial station map, and latest advisory bulletins.
- **Page 2: 📍 Location Analysis**: Cascading dropdowns (`State` $\rightarrow$ `District` $\rightarrow$ `Station`), historical overview metrics, interactive depth graph, and CSV data export.
- **Page 3: 🔮 Groundwater Prediction**: Recursive multi-horizon forecasting (1, 3, 6, 12 months), difference calculation ($\Delta$ mbgl), and step-by-step forecast trajectory.
- **Page 4: 📊 Visualization**: 5 publication-grade Plotly charts (Historical trend, forecast fan chart, monthly seasonality, condition distribution donut, and model comparison bar chart).
- **Page 5: 🧠 Expert System & Alerts**: Real-time rule firing trace, condition evaluation inspector, explainable rationale, and targeted domain actions.
- **Page 6: 📈 Model Performance & Viva Defense**: Chronological train/test scorecard, error metrics leaderboard, and student viva guide.
- **Page 7: 📁 Dataset Management**: CSV uploader, schema validator, benchmark dataset loader, and one-click model retrainer.

---

## 13. Project Directory Architecture

```
groundwater_prediction/
│
├── app.py                     # Main Streamlit web dashboard & multi-page navigation
├── requirements.txt           # Verified dependencies
├── README.md                  # Comprehensive academic & technical documentation
│
├── data/
│   ├── groundwater_data.csv   # Comprehensive CGWB standard dataset (936 rows, 18 stations)
│   └── sample_data.csv        # Benchmark sample dataset (84 rows, 3 stations)
│
├── models/
│   ├── trained_model.pkl      # Serialized model pipeline (Joblib)
│   └── model_metadata.json    # Evaluation metrics & split timestamps
│
├── src/
│   ├── __init__.py            # Package initialization & path setup
│   ├── data_preprocessing.py  # Validation, cleaning, and lag/cyclical feature engineering
│   ├── model_training.py      # Chronological split, LR, RF, Gradient Boosting pipelines
│   ├── prediction.py          # Iterative multi-step recursive forecasting engine
│   ├── expert_system.py       # Rule-based IF-THEN inference engine
│   ├── visualization.py       # 5 Plotly visual charts & geospatial mapping
│   └── evaluation.py          # MAE, MSE, RMSE, R2, MAPE metric calculators
│
├── tests/
│   └── test_system.py         # Automated unit & integration test suite (8 tests)
│
└── assets/
    └── custom.css             # Environmental dark green & crisp white theme styling
```

---

## 14. Installation & Setup Instructions

### Prerequisites
- Python 3.10, 3.11, 3.12, or 3.13 installed.
- Git (optional).

### Step-by-Step Installation

1. **Navigate to the Project Directory**:
   ```bash
   cd "c:\Users\Anshuman Sharma\OneDrive\Documents\CSE276 Project"
   ```

2. **(Optional) Create and Activate a Virtual Environment**:
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify Installation by Running the Automated Test Suite**:
   ```bash
   python -m unittest tests/test_system.py
   ```
   *(All 8 tests should pass in under 2 seconds).*

---

## 15. How to Run the Application

Launch the Streamlit web dashboard with:

```bash
streamlit run app.py
```

The application will open automatically in your browser at:
**`http://localhost:8501`**

---

## 16. How to Demonstrate the Project (Viva / Evaluation Guide)

When presenting this project to professors, examiners, or project evaluators:

1. **Step 1: Explain the Core Domain Problem (Home Dashboard)**:
   - Open `🏠 Home Dashboard`.
   - Point out the 4 KPI cards: Total Stations (18), Critical Alerts, Safe Wells, and National Average Depth.
   - Emphasize the **mbgl convention**: higher number means deeper water table (depletion).
   - Show the geospatial map of monitoring wells across India.

2. **Step 2: Demonstrate Station Profiling (Location Analysis)**:
   - Navigate to `📍 Location Analysis`.
   - Select State: **Punjab** $\rightarrow$ District: **Ludhiana** $\rightarrow$ Station: **Khanna**.
   - Show the historical time series (Graph 1) showing a persistent depletion trend from ~24 mbgl to ~38 mbgl due to intensive agriculture.

3. **Step 3: Run Machine Learning Prediction (Groundwater Prediction)**:
   - Navigate to `🔮 Groundwater Prediction`.
   - Select Station: **Rajasthan** $\rightarrow$ **Jaipur** $\rightarrow$ **Sanganer** (or Ludhiana).
   - Select Horizon: **Next 6 months** or **Next 12 months**.
   - Click **"🚀 Forecast Future Groundwater Level"**.
   - Show the seamless transition from historical actual readings into the forward recursive ML forecast (Graph 2).
   - Highlight the projected difference ($\Delta$ mbgl) and trend classification.

4. **Step 4: Demonstrate Explainable AI (Expert System & Alerts)**:
   - Navigate to `🧠 Expert System & Alerts`.
   - Show how the inference engine transparently lists which rules fired (e.g. `RULE 4` for critical depth, `RULE 5` for emergency curtailment, `RULE 6` for rainwater recharge).
   - Open the **Configure Thresholds** expander: move the critical slider from 20 to 30 mbgl, click **Apply**, and show how the classification dynamically adapts to local aquifer standards.

5. **Step 5: Justify the Machine Learning Design (Model Performance)**:
   - Navigate to `📈 Model Performance`.
   - Show the model leaderboard comparing Linear Regression, Random Forest, and Gradient Boosting.
   - Explain why **chronological splitting** was used instead of random shuffling to avoid data leakage.

6. **Step 6: Demonstrate Dataset Ingestion (Dataset Management)**:
   - Navigate to `📁 Dataset Management`.
   - Toggle between the **CGWB National Standard Dataset** and the **Benchmark Sample Dataset**.
   - Show that users can upload any custom CSV with standard columns and retrain the models with a single click.

---

## 17. Limitations and Future Improvements

- **Subsurface Lithology Integration**: Incorporating geological strata data (aquifer thickness, specific yield $S_y$, transmissivity).
- **Satellite InSAR Integration**: Fusing GRACE and InSAR ground subsidence telemetry to correlate water extraction with land subsidence.
- **Deep Learning Architectures**: Extending the forecasting suite to include LSTM (Long Short-Term Memory) networks and Temporal Fusion Transformers (TFT) as continuous DWLR sensor streams become available.
- **Automated Weather API Sync**: Connecting real-time IMD (India Meteorological Department) rainfall forecasts for dynamic multi-scenario simulation.

---

## 18. Academic Viva Questions & Answers Cheat-Sheet

| Viva Question | Expected Answer |
|---|---|
| **Why is a higher mbgl bad?** | mbgl measures "metres below ground level" to the water surface. A deeper level means more water has been extracted, lowering the water table. |
| **Why not use standard `train_test_split`?** | In time series, shuffling causes *data leakage* / *lookahead bias* where future records are used to predict past observations. Chronological split maintains temporal causality. |
| **Why do we need cyclical features?** | Month numbers (1 to 12) have a discontinuous jump from 12 to 1. $\sin$ and $\cos$ harmonic transformations map December and January adjacent on the unit circle. |
| **What is recursive multi-step forecasting?** | Forecasting step $t+1$, feeding the prediction back as a lag feature for $t+2$, and repeating through horizon $t+H$. |
| **Why combine ML with an Expert System?** | ML provides quantitative forecasts from data, while the Expert System translates those raw numbers into explainable, legally compliant, and actionable conservation decisions. |

---

*Developed for Academic Demonstration & Research in Artificial Intelligence & Environmental Systems.*
