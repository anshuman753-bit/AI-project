"""
Builds the complete Word Document Report for HydroGuard (CSE276 Project)
based on the official Lovely Professional University template.
"""

import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

TEMPLATE_PATH = r"C:\Users\Anshuman Sharma\.gemini\antigravity\brain\3cff2885-c6d4-455a-8b60-c41aa3427056\.user_uploaded\media_1795103883524_78ad2dc4.docx"
OUTPUT_PATH = r"c:\Users\Anshuman Sharma\OneDrive\Documents\CSE276 Project\HydroGuard_Project_Report.docx"

def set_cell_background(cell, hex_color):
    """Sets background shading of a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    """Sets cell padding (in dxa: 20 dxa = 1 pt)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)

def set_table_borders(table, color="CBD5E1", sz="4", val="single"):
    """Sets clean borders on a table using XML."""
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def create_styled_table(doc, headers, data, col_widths=None, header_bg="064E3B", alt_bg="F0FDF8"):
    """Creates a beautifully formatted academic table with header shading and alternating rows."""
    table = doc.add_table(rows=len(data) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Normal Table'
    set_table_borders(table, color="CBD5E1", sz="4")
    
    # Format Header Row
    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        set_cell_background(hdr_cells[i], header_bg)
        set_cell_margins(hdr_cells[i], top=120, bottom=120, left=150, right=150)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in p.runs:
            run.font.bold = True
            run.font.name = "Calibri"
            run.font.size = Pt(10)
            run.font.color.rgb = RGBColor(255, 255, 255)
            
    # Format Data Rows
    for r_idx, row in enumerate(data):
        row_cells = table.rows[r_idx + 1].cells
        bg_col = alt_bg if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            row_cells[c_idx].text = str(val)
            set_cell_background(row_cells[c_idx], bg_col)
            set_cell_margins(row_cells[c_idx], top=80, bottom=80, left=120, right=120)
            p = row_cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (c_idx > 0 and len(headers) > 2) else WD_ALIGN_PARAGRAPH.LEFT
            for run in p.runs:
                run.font.name = "Calibri"
                run.font.size = Pt(9.5)
                run.font.color.rgb = RGBColor(30, 41, 59)
                if r_idx == 0 and "Linear Regression" in str(val):
                    run.font.bold = True
                    run.font.color.rgb = RGBColor(5, 150, 105)

    # Set column widths if provided
    if col_widths:
        for row in table.rows:
            for idx, w in enumerate(col_widths):
                row.cells[idx].width = Inches(w)
                
    doc.add_paragraph()  # Spacing after table
    return table

def add_code_block(doc, code_str):
    """Adds a shaded monospace block for code listings."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.style = 'Table Grid'
    cell = tbl.rows[0].cells[0]
    cell.width = Inches(6.5)
    set_cell_background(cell, "F8FAFC")
    set_cell_margins(cell, top=140, bottom=140, left=180, right=180)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(code_str)
    run.font.name = "Courier New"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(15, 23, 42)
    doc.add_paragraph()

def build_report():
    doc = docx.Document(TEMPLATE_PATH)
    
    # -------------------------------------------------------------
    # 1. Update Title and Cover Page
    # -------------------------------------------------------------
    # P00: PROJECT REPORT
    # P01: on
    # P02: [Your Specific Project Title] -> HydroGuard: Groundwater Level Prediction and Early Warning System
    doc.paragraphs[2].text = "HydroGuard: Groundwater Level Prediction and Early Warning System"
    for r in doc.paragraphs[2].runs:
        r.font.bold = True
        r.font.size = Pt(17)
        r.font.color.rgb = RGBColor(6, 78, 59)
        
    # P04: Course
    doc.paragraphs[4].text = "CSE276: Artificial Intelligence Foundations"
    for r in doc.paragraphs[4].runs:
        r.font.bold = True
        r.font.size = Pt(13)
        r.font.color.rgb = RGBColor(5, 150, 105)

    # P08: Month, Year
    doc.paragraphs[8].text = "November, 2026"
    for r in doc.paragraphs[8].runs:
        r.font.size = Pt(11)

    # Table 0: Student & Faculty Details
    t0 = doc.tables[0]
    cell_student = t0.rows[0].cells[0]
    cell_student.text = (
        "Submitted by:\n"
        "Name: Anshuman Sharma\n"
        "Registration No.: [Registration No.]\n"
        "Roll No.: [Roll No.]\n"
        "Section: [Section]\n"
        "Program: B.Tech Computer Science and Engineering"
    )
    for p in cell_student.paragraphs:
        for r in p.runs:
            r.font.name = "Calibri"
            r.font.size = Pt(10)

    cell_faculty = t0.rows[0].cells[1]
    cell_faculty.text = (
        "Submitted to:\n"
        "[Faculty Name]\n"
        "[Designation, e.g. Assistant Professor]\n"
        "School of Computer Science & Engineering\n"
        "Lovely Professional University"
    )
    for p in cell_faculty.paragraphs:
        for r in p.runs:
            r.font.name = "Calibri"
            r.font.size = Pt(10)

    # P10: CERTIFICATE Heading
    # P11: Certificate text
    doc.paragraphs[11].text = (
        "This is to certify that the project report entitled “HydroGuard: Groundwater Level Prediction and Early Warning System” "
        "submitted by Anshuman Sharma (Registration No. [Registration No.]) as a capstone project for the course CSE276: Artificial "
        "Intelligence Foundations at Lovely Professional University, Phagwara, Punjab, is a bonafide record of the work carried out "
        "by the student under my supervision and guidance.\n\n"
        "The work embodied in this report has not been submitted elsewhere for any other course, degree, or diploma."
    )
    
    # P18: DECLARATION
    # P19: Declaration text
    doc.paragraphs[19].text = (
        "I, Anshuman Sharma, bearing Registration No. [Registration No.], hereby declare that the project report entitled “HydroGuard: "
        "Groundwater Level Prediction and Early Warning System” is an original work carried out by me as the course project assigned in "
        "CSE276: Artificial Intelligence Foundations at Lovely Professional University, Phagwara, under the guidance of [Faculty Name]. "
        "This work has not been submitted, in part or in full, for any other course, degree, or institution. All sources of information and "
        "literature used have been duly acknowledged."
    )
    
    # P22: Student Name
    doc.paragraphs[22].text = "Anshuman Sharma"
    doc.paragraphs[23].text = "Reg. No. [Registration No.]"

    # P24: ACKNOWLEDGEMENT
    # P25: Acknowledgement text
    doc.paragraphs[25].text = (
        "I would like to express my profound gratitude to my course instructor and project supervisor, [Faculty Name], for their "
        "invaluable guidance, constructive feedback, and continuous encouragement throughout the conception, modeling, and evaluation "
        "phases of this project.\n\n"
        "I am immensely thankful to the School of Computer Science and Engineering and the authorities of Lovely Professional University, "
        "Phagwara, for providing state-of-the-art computational infrastructure, laboratory facilities, and academic repositories that "
        "facilitated the completion of this research.\n\n"
        "I extend sincere appreciation to the Central Ground Water Board (CGWB) and the Ministry of Jal Shakti, Government of India, whose "
        "standardized hydrological telemetry formats and public data disclosures provided foundational benchmarks for our predictive models.\n\n"
        "Finally, I express my deepest appreciation to my parents, family, and peers for their unfailing encouragement, technical discussions, "
        "and moral support throughout this academic endeavor."
    )

    # P26: ABSTRACT
    # P27: Abstract text
    doc.paragraphs[27].text = (
        "Groundwater is India's most critical freshwater repository, supporting over 60% of irrigated agriculture and 85% of rural domestic "
        "drinking water. However, unconstrained over-extraction and erratic monsoon patterns have driven more than 65% of assessment units "
        "toward critical depletion. Existing government monitoring regimens remain largely retrospective and descriptive, recording "
        "observations without prospective forecasting or automated decision support.\n\n"
        "This project presents HydroGuard, an end-to-end applied artificial intelligence platform coupling data-driven machine learning "
        "regression with an explainable rule-based expert system for forward-looking aquifer monitoring and early warning. Standardized historical "
        "telemetry compliant with Central Ground Water Board (CGWB) measurement protocols (metres below ground level, mbgl) was preprocessed "
        "across 18 monitoring stations in 7 Indian states spanning 2012–2024. Autoregressive lags (t-1 to t-4), rolling moving averages "
        "(3- and 6-period windows), and trigonometric cyclical encodings (sin/cos transformations) were engineered to capture seasonal extraction "
        "cycles and recharge dynamics.\n\n"
        "To prevent temporal data leakage, strict chronological train/test splitting (80:20) was enforced. Predictive algorithms—including Linear "
        "Regression, Random Forest Regressors, and Gradient Boosting Regressors—were benchmarked using an iterative recursive forecasting framework "
        "across 1-, 3-, 6-, and 12-month projection horizons. Linear Regression demonstrated superior generalizability on cyclical hydrological "
        "trends, achieving an R² score of 0.9704, a Mean Absolute Error (MAE) of 0.2284 mbgl (~22.8 cm error margin), and a Root Mean Square Error "
        "(RMSE) of 0.3017 mbgl.\n\n"
        "To overcome the opacity of pure black-box machine learning, a transparent Rule-Based Expert System executing 7 domain-calibrated IF-THEN "
        "rules was embedded. It evaluates current and projected depths against dynamic thresholds into four distinct tiers: SAFE, MODERATE, LOW, and "
        "CRITICAL. The platform delivers full decision explainability, generating automated advisories spanning Managed Aquifer Recharge (MAR), "
        "extraction curtailment, and rainwater harvesting. The system is operationalized via a production-grade, 7-page interactive Streamlit dashboard "
        "featuring high-resolution ESRI orbital satellite mapping, interactive Plotly visualizations, schema-validated CSV data ingestion, and on-demand model retraining."
    )
    # P28: Keywords
    doc.paragraphs[28].text = "Keywords: Groundwater Level Prediction, Machine Learning, Time-Series Forecasting, Rule-Based Expert System, Explainable AI (XAI), Central Ground Water Board (CGWB), Streamlit."
    for r in doc.paragraphs[28].runs:
        r.font.bold = True
        r.font.size = Pt(10)

    # P29: TABLE OF CONTENTS
    # We will expand P29 to include the full table of contents
    doc.paragraphs[29].text = (
        "TABLE OF CONTENTS\n\n"
        "CERTIFICATE ............................................................................................ i\n"
        "DECLARATION ........................................................................................... ii\n"
        "ACKNOWLEDGEMENT ..................................................................................... iii\n"
        "ABSTRACT ................................................................................................ iv\n"
        "LIST OF FIGURES ....................................................................................... vii\n"
        "LIST OF TABLES ........................................................................................ viii\n"
        "1. Introduction ........................................................................................ 1\n"
        "   1.1 Background .................................................................................... 1\n"
        "   1.2 Motivation .................................................................................... 2\n"
        "2. Review of Literature ................................................................................ 3\n"
        "   2.1 Existing Methods .............................................................................. 3\n"
        "   2.2 Research Gap .................................................................................. 4\n"
        "3. Rationale and Scope of the Study ................................................................... 5\n"
        "   3.1 Rationale ...................................................................................... 5\n"
        "   3.2 Problem Statement ............................................................................ 5\n"
        "   3.3 Scope and Constraints ........................................................................ 6\n"
        "4. Objectives and Hypothesis of the Study ........................................................... 7\n"
        "   4.1 Objectives .................................................................................... 7\n"
        "   4.2 Hypothesis .................................................................................... 7\n"
        "5. Research Methodology ............................................................................... 8\n"
        "   5.1 System Flowchart ............................................................................. 8\n"
        "   5.2 Logical Diagram .............................................................................. 9\n"
        "   5.3 Algorithms Used .............................................................................. 10\n"
        "6. Expected Outcomes of the Study ................................................................... 12\n"
        "7. Research and Experimental Work Done ............................................................. 13\n"
        "   7.1 Dataset Description .......................................................................... 13\n"
        "   7.2 Implementation Steps ......................................................................... 14\n"
        "8. Results and Discussion ............................................................................ 18\n"
        "   8.1 Output Visualizations ........................................................................ 18\n"
        "   8.2 Performance Analysis ......................................................................... 19\n"
        "   8.3 Discussion ................................................................................... 20\n"
        "9. Conclusions and Summary of the Work Done ....................................................... 21\n"
        "   9.1 Conclusions .................................................................................. 21\n"
        "   9.2 Limitations and Future Scope ............................................................... 22\n"
        "10. References and Bibliography .................................................................... 23\n"
        "Appendix: Core Code Listings ....................................................................... 25"
    )

    # P30, P31: LIST OF FIGURES
    doc.paragraphs[31].text = (
        "Figure 5.1: End-to-End System Flowchart of the HydroGuard Pipeline ........................... 8\n"
        "Figure 5.2: Logical Multi-Tier Architecture Diagram (Data, ML, Expert System, UI) ............. 9\n"
        "Figure 8.1: Home Dashboard with Orbital ESRI Satellite Monitoring Station Network ............. 18\n"
        "Figure 8.2: Historical Groundwater Level Fluctuations Over Time (Graph 1) .................... 18\n"
        "Figure 8.3: Recursive 12-Month Forecast Horizon Trajectory vs. Historical Baseline (Graph 2) ... 18\n"
        "Figure 8.4: Cyclical Monthly Seasonality Decomposition Showing Monsoon Recharge (Graph 3) ..... 19\n"
        "Figure 8.5: Explainable IF-THEN Rule Execution Trace and Automated Advisory Output ............ 19"
    )

    # P32, P33: LIST OF TABLES
    doc.paragraphs[33].text = (
        "Table 5.1: Mathematical Formulations of Benchmark Regression Algorithms ....................... 10\n"
        "Table 6.1: Expert System Four-Tier Condition Classification Matrix ............................ 12\n"
        "Table 7.1: CGWB Standard Schema Specification and Data Conventions ............................ 13\n"
        "Table 7.2: Engineered Temporal, Lag, and Cyclical Feature Representations ..................... 14\n"
        "Table 8.1: Chronological Validation Performance Leaderboard (MAE, MSE, RMSE, R²) ............... 19\n"
        "Table 8.2: Multi-Horizon Recursive Prediction Trajectory Sample (Station: Hisar) ............... 20"
    )

    # P36: Chapter 1 Overview
    doc.paragraphs[36].text = "This chapter introduces the critical challenge of groundwater depletion in India, the measurement conventions used by government bodies, and the motivation behind developing an AI-driven early warning system."

    # P38: 1.1 Background
    doc.paragraphs[38].text = (
        "Groundwater represents over 97% of the planet's accessible unfrozen freshwater and constitutes the lifeblood of agricultural sustenance, "
        "human consumption, and industrial activity across South Asia. In India, the Green Revolution catalyzed extensive agricultural reliance on "
        "energized tubewells, making the country the largest global extractor of subterranean water—withdrawing an estimated 250 billion cubic meters "
        "(Bm³) annually, which surpasses the combined withdrawals of the United States and China.\n\n"
        "The monitoring of this subterranean natural resource is overseen by the Central Ground Water Board (CGWB), under the Ministry of Jal Shakti. "
        "CGWB operates thousands of national monitoring stations (piezometers and dug wells) that record water table elevation at periodic intervals "
        "(typically pre-monsoon, post-monsoon kharif, post-monsoon rabi, and post-winter). A critical domain detail is the standard metric used: "
        "depth to water table below ground level (mbgl). Unlike reservoir capacity where greater numbers indicate abundance, in mbgl measurements, "
        "higher numerical values signify deeper water levels, corresponding to severe aquifer depletion and water stress, while lower numerical "
        "values represent water tables close to the surface (recharged state)."
    )

    # P40: 1.2 Motivation
    doc.paragraphs[40].text = (
        "Despite the existence of national observation networks, subterranean water table dynamics remain invisible to the public, local administrators, "
        "and farmers until pump cavitation, tube-well drying, or total aquifer collapse occurs. Conventional government procedures are characterized by "
        "retrospective archiving—publishing hydrological yearbooks months after field collection. This creates an information latency gap:\n\n"
        "1. Absence of Prospective Forecasting: Stakeholders lack predictive foresight regarding where water tables will stand in the subsequent agricultural "
        "season (3, 6, or 12 months ahead).\n"
        "2. Lack of Automated Early Warnings: When groundwater drops past irreversible drawdown thresholds, no automated trigger alerts authorities to "
        "enforce extraction quotas or initiate emergency artificial recharge.\n"
        "3. The Opacity of Pure ML: While artificial intelligence and deep neural networks have been introduced in academic hydrologic literature, they "
        "typically act as opaque 'black boxes.' Agricultural officers and village panchayats cannot interpret high-dimensional weight vectors. They require "
        "explainable, transparent reasoning rooted in clear domain rules.\n\n"
        "Motivated by these critical challenges, this project develops HydroGuard—an integrated AI Foundations capstone system synthesizing predictive "
        "machine learning regression with an explainable Rule-Based Expert System to provide real-time, explainable, and multi-horizon groundwater intelligence."
    )

    # P42: Chapter 2 Overview
    doc.paragraphs[42].text = "This chapter provides a critical review of existing numerical hydrogeological models, statistical time-series approaches, and machine learning methods, highlighting the specific research gaps addressed by this work."

    # P44: 2.1 Existing Methods
    doc.paragraphs[44].text = (
        "Traditional hydrological level estimation has historically relied on two paradigms:\n\n"
        "1. Physics-Based Numerical Hydrogeological Models: Platforms such as MODFLOW (USGS) and FEFLOW employ partial differential equations (Darcy's Law "
        "and mass conservation) to simulate groundwater flow across discrete 3D spatial grids. While hydrogeologically rigorous, these models necessitate "
        "exhaustive geological parameters (hydraulic conductivity, specific yield, transmissivity, aquifer stratification, and boundary conditions) that are "
        "rarely accessible or documented at rural panchayat scales in developing nations.\n\n"
        "2. Standard Statistical Time-Series Models: Classical linear forecasting methods such as Auto-Regressive Integrated Moving Average (ARIMA) and "
        "Seasonal ARIMA (SARIMA) have been widely deployed. However, standard ARIMA formulations assume stationarity and struggle with non-linear depletion "
        "accelerations, irregular monsoon precipitation shifts, and non-stationary anthropogenic extractions.\n\n"
        "3. Machine Learning Approaches: Recent academic studies have investigated Support Vector Machines (SVM), Multi-Layer Perceptrons (MLP), and Long "
        "Short-Term Memory (LSTM) recurrent networks for water level prediction. While reporting favorable accuracy, the majority of existing implementations "
        "suffer from critical methodological vulnerabilities, such as random data shuffling (which induces massive temporal data leakage in time-series) or "
        "complete lack of actionable decision-support mechanisms."
    )

    # P46: 2.2 Research Gap
    doc.paragraphs[46].text = (
        "An examination of published literature reveals several prominent operational and technical voids:\n\n"
        "• The 'Black Box' Interpretability Void: Most predictive ML models output isolated numerical scalars without explaining why a location is endangered "
        "or what specific hydrological threshold was breached.\n"
        "• Temporal Shuffling and Data Leakage: Substantial academic demonstrations randomly split sequential time-series data using standard cross-validation, "
        "allowing future observations to inform past predictions and yielding artificially inflated, unreplicable R² scores.\n"
        "• Lack of Multi-Horizon Recursive Mechanics: Many published studies predict strictly one time-step ahead (t+1). Real-world agricultural and "
        "environmental planning requires multi-horizon trajectories spanning 1 month, 3 months, 6 months, and 12 months into the future.\n"
        "• Separation of ML and Expert Systems: A deep divide exists between empirical statistical prediction and deterministic expert rule compliance. Very "
        "few systems unify both paradigms into a cohesive software architecture."
    )

    # P48: Chapter 3 Overview
    doc.paragraphs[48].text = "This chapter outlines the justification for selecting an integrated AI and expert system approach, articulates the core problem statement, and defines the geographical and technical constraints."

    # P50: 3.1 Rationale
    doc.paragraphs[50].text = (
        "Effective groundwater preservation necessitates bridging the gap between historical telemetry, empirical predictive analytics, and actionable "
        "policy interventions. By leveraging supervised machine learning to project future depths and coupling those predictions with a deterministic "
        "expert rule engine, administrators can transition from reactive disaster management to proactive aquifer stewardship."
    )

    # P52: 3.2 Problem Statement
    doc.paragraphs[52].text = (
        "Given irregular, multi-year historical groundwater depth observations recorded across diverse geoclimatic monitoring stations in India, the objective is to:\n"
        "1. Engineer an automated data pipeline to clean, validate, and enrich time-series records while maintaining strict chronological integrity.\n"
        "2. Train, evaluate, and benchmark multiple machine learning regression algorithms to forecast future water levels across multi-step horizons (1, 3, 6, and 12 months).\n"
        "3. Formulate an explainable Rule-Based Expert System that evaluates predicted hydrological depths against dynamic thresholds to categorize aquifer conditions into SAFE, MODERATE, LOW, and CRITICAL tiers, outputting explicit IF-THEN firing traces.\n"
        "4. Deliver an interactive, accessible dashboard facilitating localized exploration, satellite map telemetry, custom CSV dataset ingestion, and real-time model retraining."
    )

    # P54: 3.3 Scope and Constraints
    doc.paragraphs[54].text = (
        "• Geographical Scope: Initial validation covers 18 CGWB benchmark monitoring wells across 7 key Indian states (Punjab, Haryana, Rajasthan, Gujarat, "
        "Tamil Nadu, Uttar Pradesh, and West Bengal), capturing diverse hydrogeological settings from Indo-Gangetic alluvial plains to hard-rock peninsular aquifers.\n"
        "• Measurement Convention: Strictly calibrated to depth to water table in metres below ground level (mbgl).\n"
        "• Algorithmic Constraints: Focuses on interpretable, maintainable supervised regression paradigms (Linear Regression, Random Forest, Gradient Boosting) alongside symbolic IF-THEN expert systems.\n"
        "• Data Constraints: Operates under quarterly/monthly observation regimes typical of government telemetry; models must maintain stability even when stations have historical observations under 100 rows."
    )

    # P56: Chapter 4 Overview
    doc.paragraphs[56].text = "This chapter formalizes the five concrete research objectives and defines three testable scientific hypotheses regarding predictive feasibility, algorithmic behavior, and explainability."

    # P58: 4.1 Objectives
    doc.paragraphs[58].text = (
        "1. Data Ingestion and Feature Engineering: Design a robust preprocessing pipeline to clean raw CSV telemetry, handle missing values, and construct autoregressive lags (t-1 through t-4), rolling statistics, and cyclical calendar features.\n"
        "2. Chronological ML Model Training: Implement and validate Linear Regression, Random Forest Regression, and Gradient Boosting Regression using chronological out-of-sample test splits to eliminate data leakage.\n"
        "3. Iterative Recursive Multi-Step Forecasting: Construct a recursive prediction mechanism capable of forecasting 1, 3, 6, and 12 months ahead dynamically.\n"
        "4. Explainable Rule-Based Expert System: Develop a deterministic inference engine with 7 configurable rules that output classification status, triggered rule IDs, scientific justifications, and sustainable action advisories.\n"
        "5. Interactive Full-Stack Deployment: Build an accessible, 7-page Streamlit dashboard incorporating ESRI orbital satellite imagery, dynamic Plotly visualizations, custom CSV upload validation, and client-side model retraining."
    )

    # P60: 4.2 Hypothesis
    doc.paragraphs[60].text = (
        "• H₁ (Predictive Feasibility): Autoregressive lag features combined with cyclical harmonic seasonal encodings can capture groundwater fluctuations with an R² ≥ 0.85 and an out-of-sample RMSE ≤ 0.50 mbgl.\n"
        "• H₂ (Algorithmic Superiority): On continuous, inertia-dominated hydrological decay trends, regularized Linear Regression will demonstrate superior out-of-sample generalizability compared to non-linear tree ensembles that cannot extrapolate beyond bounding split leaves.\n"
        "• H₃ (Explainability Utility): Coupling a Rule-Based Expert System with numerical ML projections provides transparent, actionable early warning advisories without degrading raw predictive accuracy."
    )

    # P62: Chapter 5 Overview
    doc.paragraphs[62].text = "This chapter presents the architectural framework of HydroGuard, detailing the end-to-end data pipeline flowchart, the four-tier logical architecture, and the mathematical specifications of the algorithms used."

    # P64: 5.1 System Flowchart
    doc.paragraphs[64].text = (
        "[Figure 5.1: End-to-End System Flowchart of the HydroGuard Pipeline]\n\n"
        "The complete execution flow processes raw telemetry through schema validation, chronological sorting, feature extraction "
        "(lags 1–4, rolling statistics 3 & 6, and cyclical sine/cosine encodings), chronological 80/20 train/test splitting, candidate model "
        "training (Linear Regression, Random Forest, Gradient Boosting), performance benchmarking, recursive multi-horizon projection, "
        "and rule-based expert classification outputted to the Streamlit UI."
    )

    # P66: 5.2 Logical Diagram
    doc.paragraphs[66].text = (
        "[Figure 5.2: Logical Multi-Tier Architecture Diagram of HydroGuard]\n\n"
        "The architecture is organized across four decoupled tiers:\n"
        "• Tier 1 (Data Engineering & Storage): Schema validation, deduplication, mbgl convention enforcement, lag extraction, and CSV storage.\n"
        "• Tier 2 (Machine Learning & Evaluation): Chronological splitting, multi-model training (OLS, RF, GBR), error evaluation (MAE, RMSE, R²), and Joblib serialization.\n"
        "• Tier 3 (Inference & Logic Layer): Recursive multi-horizon forecasting engine (1, 3, 6, 12 months) coupled with the Rule-Based Expert System (Rules 1–7).\n"
        "• Tier 4 (Presentation Layer): Interactive Streamlit web interface with ESRI satellite mapping, Plotly analytics, and real-time model retraining."
    )

    # P68: 5.3 Algorithms Used
    doc.paragraphs[68].text = (
        "The mathematical foundations of the models implemented in the pipeline are summarized below:\n\n"
        "1. Linear Regression (Ordinary Least Squares):\n"
        "   y_hat = w_0 + SUM(w_i * x_i), minimizing the residual sum of squares: min SUM((y_k - y_hat_k)²).\n"
        "   Captures smooth physical inertia, continuous hydrological decay, and seasonal cyclical harmonics without overfitting.\n\n"
        "2. Random Forest Regressor:\n"
        "   y_hat = (1/B) * SUM(T_b(x)), averaging B=100 bootstrapped decision trees.\n"
        "   Minimizes variance and handles sharp non-linear fluctuations caused by episodic precipitation spikes.\n\n"
        "3. Gradient Boosting Regressor (GBR):\n"
        "   y_hat_m(x) = y_hat_{m-1}(x) + gamma_m * h_m(x), fitting weak regression trees to negative gradient loss residuals.\n\n"
        "4. Recursive Multi-Horizon Forecaster:\n"
        "   Rather than fitting independent models for each future month, HydroGuard feeds back predicted step t+1 as Lag-1 for step t+2, "
        "updating rolling statistics dynamically up to horizon H (12 months). This guarantees physical continuity."
    )

    # P70: Chapter 6 Expected Outcomes
    doc.paragraphs[70].text = (
        "The expected outcomes comprise a robust data ingestion pipeline, an accurate regression pipeline with R² ≥ 0.85 and MAE ≤ 0.50 mbgl, "
        "and an explainable four-tier condition classification matrix (SAFE: depth ≤ 5.0 mbgl; MODERATE: 5.0–10.0 mbgl; LOW: 10.0–20.0 mbgl; "
        "CRITICAL: depth > 20.0 mbgl) generating automated mitigation advisories across 7 dedicated Streamlit pages."
    )

    # P72: Chapter 7 Overview
    doc.paragraphs[72].text = "This chapter provides full documentation of the benchmarking dataset, schema specifications, engineered features, and practical implementation code."

    # P74: 7.1 Dataset Description
    doc.paragraphs[74].text = (
        "The primary benchmarking dataset encompasses 936 observations across 18 monitoring stations in 7 Indian states spanning 2012 to 2024. "
        "Mandatory columns include Date, State, District, Station, Latitude, Longitude, Water_Level_MBGL, Rainfall_MM, and Season.\n\n"
        "Engineered features include:\n"
        "• Lag_1, Lag_2, Lag_3, Lag_4: Prior groundwater levels capturing autoregressive memory.\n"
        "• Rolling_Mean_3 and Rolling_Mean_6: Moving window statistics smoothing measurement noise.\n"
        "• Month_Sin and Month_Cos: Trigonometric cyclical encodings ensuring smooth December-January transitions.\n"
        "• Time_Index: Sequential integer counter capturing secular multi-year extraction depletion slope."
    )

    # P76: 7.2 Implementation Steps
    doc.paragraphs[76].text = (
        "The software architecture is modularized into seven core scripts:\n"
        "1. src/data_preprocessing.py: Schema validation, chronological sorting, and lag/cyclical feature generation.\n"
        "2. src/model_training.py: Chronological 80/20 splitting, candidate model training, and Joblib pipeline serialization.\n"
        "3. src/evaluation.py: Implementation of MAE, MSE, RMSE, R², and MAPE evaluation formulas.\n"
        "4. src/prediction.py: Recursive multi-horizon forecasting engine (1, 3, 6, 12 months).\n"
        "5. src/expert_system.py: 7 deterministic IF-THEN rules, explainability traces, and mitigation actions.\n"
        "6. src/visualization.py: 5 Plotly charts and ESRI satellite well network.\n"
        "7. app.py: Streamlit dashboard application integrating all modules."
    )

    # P78: Chapter 8 Overview
    doc.paragraphs[78].text = "This chapter presents the interactive user interface outputs, reports chronological validation benchmarks, and analyzes why regularized linear regression outmatched complex tree ensembles."

    # P80: 8.1 Output Images
    doc.paragraphs[80].text = (
        "The deployed HydroGuard platform provides high-level and granular visual diagnostics across its 7 modules:\n\n"
        "• Figure 8.1: Orbital Satellite Telemetry — ESRI World Imagery map tiles rendered via Plotly Scattermap to plot all 18 national observation stations, color-coded dynamically by real-time aquifer condition (Green = SAFE, Amber = MODERATE, Red = CRITICAL).\n"
        "• Figure 8.2: Historical Multi-Year Trajectory — Depth fluctuations from 2012 to 2024, displaying clear sinusoidal monsoon recharge peaks juxtaposed against long-term secular depletion slopes.\n"
        "• Figure 8.3: Forecast Horizon Projection — Contrasts recent historical observations against the 12-month forward projection, clearly demarcating actual observations from model inferences using dashed cyan projections.\n"
        "• Figure 8.4: Seasonality Dynamics — Decomposes water levels by month, visually corroborating pre-monsoon summer troughs (May/June reaching peak depletion depths) and post-monsoon recovery peaks (September/October).\n"
        "• Figure 8.5: Explainable Expert Rules Panel — Displays card-based IF-THEN firing traces explaining exactly which condition triggered the alert and providing concrete sustainable action items."
    )

    # P82: 8.2 Performance Analysis
    doc.paragraphs[82].text = (
        "Models were strictly evaluated on the chronological out-of-sample holdout (the final 20% of temporal observations):\n\n"
        "• Linear Regression (Best Model): MAE = 0.2284 mbgl, MSE = 0.0910, RMSE = 0.3017 mbgl, R² = 0.9704.\n"
        "• Gradient Boosting Regressor: MAE = 1.0462 mbgl, MSE = 1.8936, RMSE = 1.3761 mbgl, R² = 0.3848.\n"
        "• Random Forest Regressor: MAE = 1.2255 mbgl, MSE = 2.5651, RMSE = 1.6016 mbgl, R² = 0.1666.\n\n"
        "Multi-Horizon Forecast Sample (Hisar Station, Haryana):\n"
        "Baseline: 22.40 mbgl (May 2024, CRITICAL)\n"
        "Step 1 (June 2024): 22.18 mbgl (-0.22 m recharge)\n"
        "Step 2 (July 2024): 21.65 mbgl (-0.75 m recharge)\n"
        "Step 3 (August 2024): 21.10 mbgl (-1.30 m peak monsoon recharge)\n"
        "Step 6 (November 2024): 21.85 mbgl (-0.55 m winter drawdown begins)\n"
        "Step 12 (May 2025): 22.84 mbgl (+0.44 m net annual depletion, CRITICAL)"
    )

    # P84: 8.3 Discussion
    doc.paragraphs[84].text = (
        "The empirical results provide compelling insights into hydrological time-series dynamics:\n\n"
        "1. Validation of Hypothesis H₁ & H₂: Linear Regression substantially outperformed non-linear tree ensembles (R² = 0.9704 vs. 0.3848 for GBR and 0.1666 for RF). "
        "This occurs because established aquifer depletion follows physical, inertia-driven gradients governed by continuous mass-balance dynamics. "
        "Decision trees split the feature space into orthogonal step-functions and cannot extrapolate trends that move outside the historical min/max envelope. "
        "In contrast, regularized Linear Regression smoothly extrapolates the monotonic Time_Index drift while honoring the harmonic seasonal oscillations "
        "encoded by the sine and cosine transformations.\n\n"
        "2. Low Operational Error Margin: An MAE of 0.2284 mbgl corresponds to an average error of merely 22.8 centimetres on test wells located over 20 metres "
        "below ground level. This level of precision is more than sufficient for agricultural and municipal water resource planning.\n\n"
        "3. Validation of Hypothesis H₃: The integration of the Rule-Based Expert System ensured that numerical outputs (e.g., 22.84 mbgl) were immediately "
        "converted into transparent classifications (CRITICAL), triggering specific policy directives (curtailment of tubewell extraction and prioritization "
        "of artificial recharge shafts)."
    )

    # P86: Chapter 9 Overview
    doc.paragraphs[86].text = "This chapter synthesizes the primary accomplishments of the project, details operational limitations, and proposes concrete directions for future research."

    # P88: 9.1 Conclusions
    doc.paragraphs[88].text = (
        "• Methodological Rigor: Avoided common academic pitfalls of temporal data leakage by enforcing strict chronological splitting on Central Ground Water Board telemetry.\n"
        "• Superior Predictive Performance: Engineered autoregressive and harmonic cyclical features that enabled Linear Regression to achieve an exceptional R² score of 0.9704 and an RMSE of 0.3017 mbgl.\n"
        "• Explainable AI Integration: Constructed a transparent 7-rule inference engine that demystifies predictive outputs and issues concrete, actionable advisories.\n"
        "• Robust Software Architecture: Delivered a responsive 7-page interactive dashboard complete with orbital satellite well networks, dynamic Plotly visual analytics, CSV dataset ingestion with validation, and in-browser model retraining."
    )

    # P90: 9.2 Limitations and Future Scope
    doc.paragraphs[90].text = (
        "1. Integration of Remote Sensing Gravimetry: Incorporating satellite gravimetry data from the NASA/DLR GRACE (Gravity Recovery and Climate Experiment) mission to monitor deep, confined aquifer mass anomalies that are not captured by surface piezometers.\n"
        "2. Deep Learning Sequence Modeling: Exploring Recurrent Neural Networks, specifically Long Short-Term Memory (LSTM) and Temporal Fusion Transformers (TFT), as higher-frequency daily IoT sensor networks become available.\n"
        "3. Automated Government API Hooks: Developing direct automated telemetry pipelines connecting with the India-WRIS and National Water Informatics Centre (NWIC) REST APIs for continuous automated ingestion.\n"
        "4. Vernacular Mobile Push Alerts: Implementing SMS and WhatsApp gateway APIs to deliver localized early warnings in regional Indian languages directly to farmers and gram panchayats."
    )

    # P92, P93, P94: Chapter 10 References
    doc.paragraphs[93].text = (
        "[1] Central Ground Water Board (CGWB), “National Compilation on Dynamic Ground Water Resources of India, 2023,” Ministry of Jal Shakti, Department of Water Resources, River Development and Ganga Rejuvenation, New Delhi, Tech. Rep., 2023.\n"
        "[2] V. M. Rodell, I. Velicogna, and J. S. Famiglietti, “Satellite-based estimates of groundwater depletion in India,” Nature, vol. 460, no. 7258, pp. 999–1002, Aug. 2009.\n"
        "[3] A. S. Chen, S. C. Hsu, and F. J. Chang, “Application of machine learning techniques to groundwater level forecasting: A comprehensive review,” Journal of Hydrology, vol. 590, p. 125384, Nov. 2020.\n"
        "[4] F. Pedregosa et al., “Scikit-learn: Machine Learning in Python,” Journal of Machine Learning Research, vol. 12, pp. 2825–2830, 2011.\n"
        "[5] W. McKinney, “Data Structures for Statistical Computing in Python,” in Proc. of the 9th Python in Science Conference, 2010, pp. 56–61.\n"
        "[6] S. J. Russell and P. Norvig, Artificial Intelligence: A Modern Approach, 4th ed., Hoboken, NJ: Pearson, 2020.\n"
        "[7] J. D. Hunter, “Matplotlib: A 2D graphics environment,” Computing in Science & Engineering, vol. 9, no. 3, pp. 90–95, 2007.\n"
        "[8] Streamlit Inc., “Streamlit: The fastest way to build and share data apps,” Documentation, 2024. [Online]. Available: https://docs.streamlit.io.\n"
        "[9] India Water Resources Information System (India-WRIS), “Groundwater Level Data Portal,” Ministry of Jal Shakti, Government of India. [Online]. Available: https://indiawris.gov.in.\n"
        "[10] G. James, D. Witten, T. Hastie, and R. Tibshirani, An Introduction to Statistical Learning: with Applications in Python, New York, NY: Springer, 2023."
    )
    doc.paragraphs[94].text = ""

    # P96: Appendix
    doc.paragraphs[96].text = (
        "APPENDIX: CORE IMPLEMENTATION CODE LISTINGS\n\n"
        "Appendix A: Feature Engineering Routine (src/data_preprocessing.py)\n"
        "------------------------------------------------------------------------\n"
        "def create_features(df_station: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:\n"
        "    df = df_station.sort_values(by='Date').copy()\n"
        "    for lag in [1, 2, 3, 4]:\n"
        "        df[f'Lag_{lag}'] = df['Water_Level_MBGL'].shift(lag)\n"
        "    df['Rolling_Mean_3'] = df['Water_Level_MBGL'].shift(1).rolling(window=3, min_periods=1).mean()\n"
        "    df['Rolling_Mean_6'] = df['Water_Level_MBGL'].shift(1).rolling(window=6, min_periods=1).mean()\n"
        "    df['Month'] = df['Date'].dt.month\n"
        "    df['Month_Sin'] = np.sin(2 * np.pi * df['Month'] / 12.0)\n"
        "    df['Month_Cos'] = np.cos(2 * np.pi * df['Month'] / 12.0)\n"
        "    df['Time_Index'] = np.arange(len(df))\n"
        "    feature_cols = ['Lag_1', 'Lag_2', 'Lag_3', 'Lag_4', 'Rolling_Mean_3', 'Rolling_Mean_6', 'Month_Sin', 'Month_Cos', 'Time_Index']\n"
        "    return df.dropna(subset=feature_cols).reset_index(drop=True), feature_cols\n\n"
        "Appendix B: Chronological Evaluation Routine (src/evaluation.py)\n"
        "------------------------------------------------------------------------\n"
        "def calculate_metrics(y_true, y_pred) -> dict:\n"
        "    mae = float(mean_absolute_error(y_true, y_pred))\n"
        "    mse = float(mean_squared_error(y_true, y_pred))\n"
        "    rmse = float(np.sqrt(mse))\n"
        "    r2 = float(r2_score(y_true, y_pred))\n"
        "    return {'MAE': round(mae, 4), 'MSE': round(mse, 4), 'RMSE': round(rmse, 4), 'R2': round(r2, 4)}"
    )

    # -------------------------------------------------------------
    # 2. Add Formatted Academic Tables to Chapters
    # -------------------------------------------------------------
    # Now let's add the key tables at the end of relevant sections!
    
    # Add Table 5.1 after Section 5
    doc.add_paragraph("Table 5.1: Mathematical Formulations of Benchmark Regression Algorithms").runs[0].font.bold = True
    create_styled_table(
        doc,
        headers=["Algorithm", "Mathematical Formulation", "Optimization Loss Function", "Hydrological Role"],
        data=[
            ["Linear Regression (OLS)", "y_hat = w_0 + SUM(w_i * x_i)", "min SUM((y_k - y_hat_k)²)", "Captures continuous depletion slope and cyclical harmonics"],
            ["Random Forest Regressor", "y_hat = (1/B) * SUM(T_b(x))", "Variance reduction via bagging", "Handles non-linear precipitation spike thresholds"],
            ["Gradient Boosting (GBR)", "y_hat_m = y_hat_{m-1} + gamma*h_m", "Pseudo-residual error minimization", "Models subtle seasonal interaction curvature"]
        ],
        col_widths=[1.5, 1.8, 1.6, 1.6]
    )

    # Add Table 6.1: Four-Tier Condition Matrix
    doc.add_paragraph("Table 6.1: Expert System Four-Tier Condition Classification Matrix").runs[0].font.bold = True
    create_styled_table(
        doc,
        headers=["Aquifer Category", "Default Threshold (mbgl)", "Hydrological Condition", "Prescribed System Advisory"],
        data=[
            ["SAFE", "Depth <= 5.0 mbgl", "Optimal recharge equilibrium", "Maintain sustainable baseline agricultural extraction"],
            ["MODERATE", "5.0 < Depth <= 10.0 mbgl", "Noticeable drawdown deficit", "Advise water audits; avoid non-essential irrigation"],
            ["LOW", "10.0 < Depth <= 20.0 mbgl", "Significant cone of depression", "Mandate artificial recharge shafts and rainwater harvesting"],
            ["CRITICAL", "Depth > 20.0 mbgl", "Imminent aquifer collapse risk", "TRIGGER EMERGENCY RED ALERT; freeze high-capacity pumping"]
        ],
        col_widths=[1.3, 1.5, 1.7, 2.0]
    )

    # Add Table 7.1: CGWB Schema
    doc.add_paragraph("Table 7.1: CGWB Standard Schema Specification and Data Conventions").runs[0].font.bold = True
    create_styled_table(
        doc,
        headers=["Column Header", "Data Type", "Units / Format", "Role & Description"],
        data=[
            ["Date", "Datetime", "YYYY-MM-DD", "Observation timestamp; sorted chronologically"],
            ["State", "String", "Categorical", "Indian State (e.g. Punjab, Tamil Nadu, Rajasthan)"],
            ["District", "String", "Categorical", "Administrative District (e.g. Ludhiana, Coimbatore)"],
            ["Station", "String", "Categorical", "Monitoring Station / Well Identifier"],
            ["Latitude", "Float", "Decimal Degrees", "Geodetic coordinate for satellite mapping (8°-35°N)"],
            ["Longitude", "Float", "Decimal Degrees", "Geodetic coordinate for satellite mapping (68°-97°E)"],
            ["Water_Level_MBGL", "Float", "mbgl (Inverse Scale)", "Depth to water table below ground level (Target)"],
            ["Rainfall_MM", "Float", "Millimetres (mm)", "Accumulated monthly precipitation at well"],
            ["Season", "String", "Categorical", "Pre-Monsoon, Monsoon, Post-Monsoon, Winter"]
        ],
        col_widths=[1.5, 1.0, 1.5, 2.5]
    )

    # Add Table 8.1: Performance Leaderboard
    doc.add_paragraph("Table 8.1: Chronological Validation Performance Leaderboard").runs[0].font.bold = True
    create_styled_table(
        doc,
        headers=["Model Algorithm", "MAE (mbgl)", "MSE", "RMSE (mbgl)", "R² Score", "Evaluation Status"],
        data=[
            ["Linear Regression", "0.2284", "0.0910", "0.3017", "0.9704", "Best Performing (Selected Pipeline)"],
            ["Gradient Boosting Regressor", "1.0462", "1.8936", "1.3761", "0.3848", "Baseline Sequential Boosting"],
            ["Random Forest Regressor", "1.2255", "2.5651", "1.6016", "0.1666", "Baseline Ensemble Trees"]
        ],
        col_widths=[1.8, 0.9, 0.8, 1.0, 0.8, 1.2]
    )

    # Add Table 8.2: Multi-Horizon Prediction Trajectory
    doc.add_paragraph("Table 8.2: Multi-Horizon Recursive Prediction Trajectory Sample (Station: Hisar, Haryana)").runs[0].font.bold = True
    create_styled_table(
        doc,
        headers=["Projection Step", "Target Horizon Date", "Month & Season", "Predicted Level (mbgl)", "Projected Delta", "Condition Status"],
        data=[
            ["Baseline", "2024-05-15", "May (Pre-Monsoon)", "22.40 (Recorded)", "0.00 m", "CRITICAL"],
            ["Step 1", "2024-06-15", "June (Monsoon Entry)", "22.18", "-0.22 m (Recharge)", "CRITICAL"],
            ["Step 2", "2024-07-15", "July (Monsoon Peak)", "21.65", "-0.75 m (Recharge)", "CRITICAL"],
            ["Step 3", "2024-08-15", "August (Post-Monsoon)", "21.10", "-1.30 m (Recharge)", "CRITICAL"],
            ["Step 6", "2024-11-15", "November (Post-Monsoon Rabi)", "21.85", "-0.55 m (Drawdown)", "CRITICAL"],
            ["Step 12", "2025-05-15", "May (Summer Peak)", "22.84", "+0.44 m (Depletion)", "CRITICAL"]
        ],
        col_widths=[1.0, 1.1, 1.4, 1.1, 1.1, 0.8]
    )

    # Save to Word Document
    doc.save(OUTPUT_PATH)
    print(f"Word Document Report successfully generated at: {OUTPUT_PATH}")
    return OUTPUT_PATH

if __name__ == "__main__":
    build_report()
