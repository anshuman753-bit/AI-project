"""
HydroGuard Presentation Generator
Academic Presentation for AI Foundations (CSE276)
Creates a modern, 16:9 widescreen PowerPoint deck with custom branding and speaker notes.
"""

import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_deck():
    prs = Presentation()
    # 16:9 Widescreen dimensions
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Color Palette Constants
    DARK_FOREST = RGBColor(2, 44, 34)       # #022C22
    EMERALD = RGBColor(5, 150, 105)         # #059669
    MINT = RGBColor(52, 211, 153)           # #34D399
    TEAL = RGBColor(13, 148, 136)           # #0D9488
    CYAN = RGBColor(6, 182, 212)            # #06B6D4
    NAVY = RGBColor(15, 23, 42)             # #0F172A
    CARD_BG = RGBColor(255, 255, 255)       # #FFFFFF
    BG_LIGHT = RGBColor(240, 253, 248)      # #F0FDF8
    TEXT_MUTED = RGBColor(100, 116, 139)    # #64748B
    TEXT_DARK = RGBColor(30, 41, 59)        # #1E293B
    CRITICAL_RED = RGBColor(225, 29, 72)    # #E11D48
    AMBER = RGBColor(217, 119, 6)           # #D97706
    CARD_BORDER = RGBColor(209, 250, 229)   # #D1FAE5

    def add_bg(slide, dark=False):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = DARK_FOREST if dark else BG_LIGHT
        bg.line.fill.background()
        return bg

    def add_header(slide, tag_text, title_text, dark=False):
        # Category Tag
        tag_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.7), Inches(0.4))
        tf_tag = tag_box.text_frame
        tf_tag.word_wrap = True
        p_tag = tf_tag.paragraphs[0]
        p_tag.text = tag_text.upper()
        p_tag.font.size = Pt(11)
        p_tag.font.bold = True
        p_tag.font.color.rgb = MINT if dark else TEAL
        p_tag.font.name = "Arial"

        # Main Title
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.85), Inches(11.7), Inches(0.8))
        tf = title_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.size = Pt(26)
        p.font.bold = True
        p.font.color.rgb = RGBColor(255, 255, 255) if dark else NAVY
        p.font.name = "Arial"

    # =========================================================================
    # SLIDE 1: TITLE SLIDE (Dark Forest Theme)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    add_bg(s1, dark=True)

    # Accent top bar
    bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.2), Inches(1.2), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = MINT
    bar.line.fill.background()

    # Tag
    tb = s1.shapes.add_textbox(Inches(0.8), Inches(1.5), Inches(11), Inches(0.4))
    p = tb.text_frame.paragraphs[0]
    p.text = "CSE276 • AI FOUNDATIONS • CAPSTONE PROJECT"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = MINT
    p.font.name = "Arial"

    # Big Title
    tb = s1.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(11.5), Inches(2.0))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "HydroGuard: Groundwater Level Prediction & Early Warning System"
    p.font.size = Pt(38)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)
    p.font.name = "Arial"

    # Subtitle
    tb = s1.shapes.add_textbox(Inches(0.8), Inches(4.2), Inches(11.5), Inches(1.0))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "A hybrid AI platform coupling chronological machine learning regression, recursive multi-horizon time-series forecasting, and an explainable rule-based expert system for Indian aquifer resilience."
    p.font.size = Pt(16)
    p.font.color.rgb = RGBColor(209, 250, 229)
    p.font.name = "Arial"

    # Badges / Meta
    badges = [
        ("ML Models", "Linear Reg., RF, GBR (R²=0.9704)"),
        ("Expert System", "7 IF-THEN Rules + Explanations"),
        ("Dataset", "CGWB National Telemetry (936 Obs)"),
        ("Interface", "Interactive Streamlit + ESRI Satellite")
    ]
    for idx, (b_title, b_sub) in enumerate(badges):
        x = Inches(0.8 + idx * 2.95)
        card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(5.5), Inches(2.75), Inches(1.3))
        card.fill.solid()
        card.fill.fore_color.rgb = RGBColor(6, 78, 59)
        card.line.color.rgb = RGBColor(16, 185, 129)
        card.line.width = Pt(1)

        ctb = s1.shapes.add_textbox(x + Inches(0.15), Inches(5.6), Inches(2.45), Inches(1.1))
        ctf = ctb.text_frame
        ctf.word_wrap = True
        cp1 = ctf.paragraphs[0]
        cp1.text = b_title.upper()
        cp1.font.size = Pt(10)
        cp1.font.bold = True
        cp1.font.color.rgb = MINT
        cp2 = ctf.add_paragraph()
        cp2.text = b_sub
        cp2.font.size = Pt(12)
        cp2.font.color.rgb = RGBColor(255, 255, 255)

    s1.notes_slide.notes_text_frame.text = (
        "Good morning / afternoon professors and evaluators. Today I am presenting 'HydroGuard: Groundwater Level Prediction "
        "and Early Warning System', developed for the AI Foundations CSE276 project.\n\n"
        "Groundwater depletion is one of the most critical environmental challenges in India, where over 60% of irrigated "
        "agriculture and 85% of rural drinking water depend on aquifers. Our project combines real machine learning "
        "regression pipelines with an explainable expert system to analyze historical trends, forecast future water levels up "
        "to 12 months ahead, and trigger actionable early warnings."
    )

    # =========================================================================
    # SLIDE 2: PROBLEM STATEMENT & MOTIVATION
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_bg(s2)
    add_header(s2, "Context & Need", "The Groundwater Crisis & Need for AI Early Warnings")

    cards_s2 = [
        ("The Challenge", "Severe Aquifer Depletion",
         "• Over 65% of India's groundwater units face over-exploitation or critical depletion.\n"
         "• Intensive agricultural tubewell pumping exceeds natural monsoon recharge rates.\n"
         "• Subsurface aquifer dynamics are invisible until wells run completely dry.",
         CRITICAL_RED),
        ("The Limitation", "Lagged Conventional Monitoring",
         "• Government departments collect readings 4 times/year (pre/post-monsoon).\n"
         "• Data is archived retrospectively without forward-looking automated forecasting.\n"
         "• Policymakers and farmers lack advance warning before drought conditions peak.",
         AMBER),
        ("The AI Solution", "HydroGuard Hybrid Architecture",
         "• Data-driven recursive Machine Learning to predict water table depth 1–12 months ahead.\n"
         "• Rule-Based Expert System providing transparent, deterministic safety classifications.\n"
         "• User-friendly interactive GIS portal with satellite monitoring network.",
         EMERALD)
    ]

    for idx, (tag, title, body, border_color) in enumerate(cards_s2):
        x = Inches(0.8 + idx * 3.95)
        card = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.8), Inches(3.75), Inches(4.8))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = border_color
        card.line.width = Pt(2)

        ctb = s2.shapes.add_textbox(x + Inches(0.2), Inches(2.0), Inches(3.35), Inches(4.4))
        ctf = ctb.text_frame
        ctf.word_wrap = True
        
        p1 = ctf.paragraphs[0]
        p1.text = tag.upper()
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = border_color

        p2 = ctf.add_paragraph()
        p2.text = title
        p2.font.size = Pt(18)
        p2.font.bold = True
        p2.font.color.rgb = NAVY

        p3 = ctf.add_paragraph()
        p3.text = "\n" + body
        p3.font.size = Pt(13)
        p3.font.color.rgb = TEXT_DARK

    s2.notes_slide.notes_text_frame.text = (
        "Here we outline the core motivation behind this system. Unlike surface water bodies like lakes and rivers, "
        "aquifers are completely subsurface. When an aquifer drops below 20 meters below ground level, tubewells fail "
        "catastrophically without visual warning.\n\n"
        "Traditional CGWB monitoring is descriptive and archival. HydroGuard bridges this gap by transforming static "
        "telemetry into predictive intelligence, giving agricultural departments and local authorities up to 12 months "
        "of advance lead time to enforce recharge and extraction limits."
    )

    # =========================================================================
    # SLIDE 3: DATASET & PREPROCESSING PIPELINE
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_bg(s3)
    add_header(s3, "Data Engineering", "CGWB National Dataset & Rigorous Feature Engineering")

    # Left Card: Schema & Rules
    c_left = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8))
    c_left.fill.solid()
    c_left.fill.fore_color.rgb = CARD_BG
    c_left.line.color.rgb = CARD_BORDER
    c_left.line.width = Pt(1.5)

    tb = s3.shapes.add_textbox(Inches(1.0), Inches(2.0), Inches(5.2), Inches(4.4))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "CGWB Benchmark Schema & Rules"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = EMERALD

    p_body = tf.add_paragraph()
    p_body.text = (
        "\n• 936 observations across 18 monitoring stations in 7 Indian states (2012–2024).\n"
        "• Measurement Convention (Crucial):\n"
        "  - Recorded in metres below ground level (mbgl).\n"
        "  - INVERSE SCALE: Higher numerical value = deeper water table = greater depletion.\n"
        "  - Lower value = shallower water table = healthy recharge.\n"
        "• Data Hygiene:\n"
        "  - Deduplication across (Station, Date).\n"
        "  - Chronological sorting per monitoring station.\n"
        "  - Outlier verification & missing rainfall imputation."
    )
    p_body.font.size = Pt(13)
    p_body.font.color.rgb = TEXT_DARK

    # Right Card: Feature Engineering
    c_right = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.8), Inches(5.7), Inches(4.8))
    c_right.fill.solid()
    c_right.fill.fore_color.rgb = CARD_BG
    c_right.line.color.rgb = CARD_BORDER
    c_right.line.width = Pt(1.5)

    tb = s3.shapes.add_textbox(Inches(7.0), Inches(2.0), Inches(5.3), Inches(4.4))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Feature Engineering & Temporal Integrity"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = TEAL

    p_body = tf.add_paragraph()
    p_body.text = (
        "\n1. Autoregressive Lag Features:\n"
        "   - Lag-1, Lag-2, Lag-3, Lag-4 previous groundwater levels.\n"
        "2. Rolling Moving Windows:\n"
        "   - 3-period and 6-period moving averages capturing multi-seasonal aquifer inertia.\n"
        "3. Cyclical Trigonometric Encodings:\n"
        "   - sin(2π × month/12) and cos(2π × month/12) for monsoon cycles.\n"
        "4. Temporal Splitting Protocol:\n"
        "   - 80% Train, 20% Test strictly by CHRONOLOGICAL CUTOFF.\n"
        "   - No random shuffling to guarantee zero future data leakage."
    )
    p_body.font.size = Pt(13)
    p_body.font.color.rgb = TEXT_DARK

    s3.notes_slide.notes_text_frame.text = (
        "A critical engineering point that evaluators inspect is how time-series data was handled. "
        "First, we strictly adhered to the CGWB measurement convention: mbgl (meters below ground level). "
        "In mbgl, higher numbers mean the water is deeper down, which indicates depletion.\n\n"
        "Second, we engineered lag features (lags 1 through 4), rolling statistical windows, and cyclical sine/cosine "
        "transformations so the model understands seasonal monsoon periodicity.\n\n"
        "Most importantly, we used chronological time-series splitting—never random shuffling—so past data only predicts future data."
    )

    # =========================================================================
    # SLIDE 4: ML MODEL ARCHITECTURE & MULTI-STEP RECURSIVE FORECASTING
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_bg(s4)
    add_header(s4, "Model Architecture", "Multi-Algorithm Training & Recursive Horizon Forecasting")

    models_info = [
        ("Linear Regression", "Optimal Baseline", 
         "Models smooth hydrological decay trends and baseline seasonal oscillations with high stability.",
         "R² = 0.9704 | RMSE = 0.30 mbgl"),
        ("Random Forest", "Non-Linear Ensemble",
         "Averages 100 decision trees to capture abrupt threshold shifts and extreme monsoon precipitation spikes.",
         "R² = 0.1666 | RMSE = 1.60 mbgl"),
        ("Gradient Boosting", "Sequential Boosting",
         "Iteratively minimizes residual errors to capture subtle non-linear depletion curvature.",
         "R² = 0.3848 | RMSE = 1.38 mbgl")
    ]

    for idx, (name, tag, desc, score) in enumerate(models_info):
        x = Inches(0.8 + idx * 3.95)
        card = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.8), Inches(3.75), Inches(2.7))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = EMERALD if idx == 0 else CARD_BORDER
        card.line.width = Pt(2.5 if idx == 0 else 1)

        tb = s4.shapes.add_textbox(x + Inches(0.2), Inches(1.9), Inches(3.35), Inches(2.5))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = tag.upper()
        p1.font.size = Pt(10)
        p1.font.bold = True
        p1.font.color.rgb = EMERALD if idx == 0 else TEXT_MUTED

        p2 = tf.add_paragraph()
        p2.text = name
        p2.font.size = Pt(18)
        p2.font.bold = True
        p2.font.color.rgb = NAVY

        p3 = tf.add_paragraph()
        p3.text = desc
        p3.font.size = Pt(11)
        p3.font.color.rgb = TEXT_DARK

        p4 = tf.add_paragraph()
        p4.text = "\n" + score
        p4.font.size = Pt(11)
        p4.font.bold = True
        p4.font.color.rgb = EMERALD if idx == 0 else TEXT_MUTED

    # Bottom Banner: Recursive Forecasting Explanation
    rec_card = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(4.7), Inches(11.7), Inches(2.0))
    rec_card.fill.solid()
    rec_card.fill.fore_color.rgb = RGBColor(6, 78, 59)
    rec_card.line.fill.background()

    tb = s4.shapes.add_textbox(Inches(1.0), Inches(4.8), Inches(11.3), Inches(1.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Iterative Multi-Horizon Recursive Forecasting Pipeline (1, 3, 6, 12 Months)"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = MINT

    p2 = tf.add_paragraph()
    p2.text = (
        "• Real models predict only one step ahead. To project 3, 6, or 12 months ahead without hardcoding:\n"
        "  Step t+1 is predicted → Fed back dynamically as Lag-1 for Step t+2 → Rolling statistics update dynamically.\n"
        "• Multi-step predictions simulate real hydrological aquifer inertia without generating unrealistic synthetic discontinuities."
    )
    p2.font.size = Pt(13)
    p2.font.color.rgb = RGBColor(240, 253, 248)

    s4.notes_slide.notes_text_frame.text = (
        "In our machine learning experiments, we trained three distinct algorithms: Linear Regression, Random Forest, "
        "and Gradient Boosting Regressors. As shown, Linear Regression achieved the best generalizability on the test set "
        "with an R² of 0.9704 and an RMSE of only 0.30 meters.\n\n"
        "Why did Linear Regression beat decision trees? Because groundwater levels in established monitoring wells follow "
        "continuous physics-based depletion gradients and smooth cyclical oscillations. Decision trees split the feature space "
        "into step-functions and cannot extrapolate trends beyond the historical training envelope.\n\n"
        "Furthermore, we implemented an iterative recursive forecasting loop: predicting month 1, using that as the lag for month 2, "
        "and continuing recursively up to 12 months."
    )

    # =========================================================================
    # SLIDE 5: MODEL EVALUATION & LEADERBOARD
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_bg(s5)
    add_header(s5, "Performance Benchmarks", "Chronological Model Evaluation & Error Metrics")

    # Table of metrics
    rows = 4
    cols = 5
    left = Inches(0.8)
    top = Inches(1.8)
    width = Inches(11.7)
    height = Inches(2.2)

    table_shape = s5.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table

    headers = ["Model Algorithm", "MAE (mbgl)", "MSE", "RMSE (mbgl)", "R² Score"]
    for col_idx, h in enumerate(headers):
        cell = table.cell(0, col_idx)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = DARK_FOREST
        for p in cell.text_frame.paragraphs:
            p.font.bold = True
            p.font.size = Pt(13)
            p.font.color.rgb = RGBColor(255, 255, 255)
            p.alignment = PP_ALIGN.CENTER

    data = [
        ["Linear Regression (Best)", "0.2284", "0.0910", "0.3017", "0.9704"],
        ["Gradient Boosting Regressor", "1.0462", "1.8936", "1.3761", "0.3848"],
        ["Random Forest Regressor", "1.2255", "2.5651", "1.6016", "0.1666"]
    ]

    for row_idx, row_data in enumerate(data):
        for col_idx, val in enumerate(row_data):
            cell = table.cell(row_idx + 1, col_idx)
            cell.text = val
            cell.fill.solid()
            if row_idx == 0:
                cell.fill.fore_color.rgb = RGBColor(236, 253, 245)
            else:
                cell.fill.fore_color.rgb = CARD_BG
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(12)
                p.font.bold = (row_idx == 0)
                p.font.color.rgb = EMERALD if row_idx == 0 else TEXT_DARK
                p.alignment = PP_ALIGN.CENTER if col_idx > 0 else PP_ALIGN.LEFT

    # Evaluation Highlights below table
    cards_eval = [
        ("Mean Absolute Error (MAE)", "0.228 mbgl", "Average deviation of predicted water table depth is ~22 cm from actual ground truth."),
        ("Root Mean Square Error", "0.301 mbgl", "Penalizes large errors heavily; confirms absence of massive outlier predictions."),
        ("Coefficient of Determination", "R² = 97.04%", "Explains over 97% of the total variance across temporal seasonal shifts.")
    ]

    for idx, (m_title, m_val, m_desc) in enumerate(cards_eval):
        x = Inches(0.8 + idx * 3.95)
        card = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(4.3), Inches(3.75), Inches(2.4))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER
        card.line.width = Pt(1.5)

        tb = s5.shapes.add_textbox(x + Inches(0.2), Inches(4.45), Inches(3.35), Inches(2.1))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = m_title
        p1.font.size = Pt(12)
        p1.font.bold = True
        p1.font.color.rgb = TEXT_MUTED

        p2 = tf.add_paragraph()
        p2.text = m_val
        p2.font.size = Pt(24)
        p2.font.bold = True
        p2.font.color.rgb = EMERALD

        p3 = tf.add_paragraph()
        p3.text = m_desc
        p3.font.size = Pt(11)
        p3.font.color.rgb = TEXT_DARK

    s5.notes_slide.notes_text_frame.text = (
        "Here are the exact numerical evaluation metrics. Evaluating on the out-of-sample chronological test set: "
        "Linear Regression achieved an MAE of 0.2284 meters—which is an error margin of barely 23 centimeters over multi-year "
        "unseen test observations. An R² score of 0.9704 demonstrates that our engineered features successfully capture the physical "
        "depletion and recharge cycles."
    )

    # =========================================================================
    # SLIDE 6: RULE-BASED EXPERT SYSTEM (EXPLAINABLE AI)
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    add_bg(s6)
    add_header(s6, "Decision Support", "Explainable Rule-Based Expert System (Rules 1 to 7)")

    # 4 Status Tiers
    tiers = [
        ("SAFE", "≤ 5.0 mbgl", "Recharge sustainable; routine observation.", EMERALD),
        ("MODERATE", "5.0 – 10.0 mbgl", "Water table dropping; monitor non-essential extraction.", AMBER),
        ("LOW", "10.0 – 20.0 mbgl", "Severe stress; promote rainwater harvesting & recharge.", RGBColor(234, 88, 12)),
        ("CRITICAL", "> 20.0 mbgl", "Aquifer collapse risk; immediate curtailment of pumping.", CRITICAL_RED)
    ]

    for idx, (status, range_str, act, clr) in enumerate(tiers):
        x = Inches(0.8 + idx * 2.95)
        card = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.8), Inches(2.75), Inches(1.6))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = clr
        card.line.width = Pt(2)

        tb = s6.shapes.add_textbox(x + Inches(0.15), Inches(1.9), Inches(2.45), Inches(1.4))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = status
        p1.font.size = Pt(16)
        p1.font.bold = True
        p1.font.color.rgb = clr

        p2 = tf.add_paragraph()
        p2.text = range_str
        p2.font.size = Pt(13)
        p2.font.bold = True
        p2.font.color.rgb = NAVY

        p3 = tf.add_paragraph()
        p3.text = act
        p3.font.size = Pt(10)
        p3.font.color.rgb = TEXT_DARK

    # Bottom Card: The 7 Rules
    rule_card = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(3.6), Inches(11.7), Inches(3.2))
    rule_card.fill.solid()
    rule_card.fill.fore_color.rgb = CARD_BG
    rule_card.line.color.rgb = CARD_BORDER
    rule_card.line.width = Pt(1.5)

    tb = s6.shapes.add_textbox(Inches(1.0), Inches(3.7), Inches(11.3), Inches(3.0))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "Inference Engine Architecture: Transparent IF-THEN Rules"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = DARK_FOREST

    rules_text = (
        "• RULE 1: IF depth ≤ safe_threshold THEN Classify as SAFE (Maintain sustainable water management)\n"
        "• RULE 2: IF safe_threshold < depth ≤ moderate_threshold THEN Classify as MODERATE (Avoid excess extraction)\n"
        "• RULE 3: IF moderate_threshold < depth ≤ critical_threshold THEN Classify as LOW (Rainwater harvesting priority)\n"
        "• RULE 4: IF predicted_depth > critical_threshold THEN Classify as CRITICAL (Emergency extraction freeze)\n"
        "• RULE 5: IF status == CRITICAL THEN Trigger emergency red alert bulletin to authorities\n"
        "• RULE 6: IF consecutive trend == Depleting THEN Mandate artificial aquifer recharge shafts\n"
        "• RULE 7: IF consecutive trend == Recharging THEN Issue positive recovery advisory\n"
        "★ Explainable AI Trace: The UI outputs the exact rule ID, condition, and reasoning behind every decision."
    )
    p2 = tf.add_paragraph()
    p2.text = rules_text
    p2.font.size = Pt(11.5)
    p2.font.color.rgb = TEXT_DARK

    s6.notes_slide.notes_text_frame.text = (
        "One common weakness of pure black-box ML models in government deployments is the lack of explainability. "
        "To solve this, HydroGuard integrates a transparent Rule-Based Expert System using 7 deterministic IF-THEN rules.\n\n"
        "We categorize aquifers into 4 tiers: SAFE, MODERATE, LOW, and CRITICAL. The thresholds are completely configurable "
        "via dashboard sliders to adapt to regional hydrogeological norms. Crucially, the system prints the exact rule fired, "
        "why it fired, and provides concrete sustainable mitigation measures."
    )

    # =========================================================================
    # SLIDE 7: DASHBOARD UI & GIS SATELLITE NETWORK
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    add_bg(s7)
    add_header(s7, "Frontend Architecture", "HydroGuard 7-Page Interactive Dashboard")

    pages = [
        ("1. Home Dashboard", "High-level KPI statistics, critical alert tickers, and active station monitoring summary."),
        ("2. Location Analysis", "Cascading State → District → Station picker with complete historical data exploration and CSV download."),
        ("3. Prediction Engine", "Recursive multi-step forecast selection (1, 3, 6, 12 months) with algorithm comparison toggle."),
        ("4. Visual Analytics", "5 core graphs: Historical depth, forecast trajectory, monthly seasonality, condition distribution, ML comparison."),
        ("5. Expert System", "Explainable AI rule execution trace, threshold sliders, and targeted mitigation action plans."),
        ("6. Model Performance", "Chronological train/test split metrics (MAE, MSE, RMSE, R²), sample sizes, and model comparison leaderboard."),
        ("7. Dataset Hub", "Custom CSV dataset uploader with schema validation and one-click in-browser model retraining.")
    ]

    for idx, (p_title, p_desc) in enumerate(pages):
        col = idx // 4
        row = idx % 4
        x = Inches(0.8 + col * 5.9)
        y = Inches(1.8 + row * 1.25)
        
        card = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(5.6), Inches(1.1))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER
        card.line.width = Pt(1)

        tb = s7.shapes.add_textbox(x + Inches(0.15), y + Inches(0.1), Inches(5.3), Inches(0.9))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = p_title
        p1.font.size = Pt(13)
        p1.font.bold = True
        p1.font.color.rgb = EMERALD

        p2 = tf.add_paragraph()
        p2.text = p_desc
        p2.font.size = Pt(10.5)
        p2.font.color.rgb = TEXT_DARK

    s7.notes_slide.notes_text_frame.text = (
        "The frontend is implemented entirely in Streamlit with modern CSS glassmorphism, responsive KPI cards, and "
        "Plotly interactive visualizations.\n\n"
        "It features 7 dedicated pages covering every requirement: from geographic exploration to model retraining. "
        "Users can upload their own CSV datasets, validate columns, and retrain the machine learning models on the fly without "
        "restarting the application."
    )

    # =========================================================================
    # SLIDE 8: SUSTAINABLE RECOMMENDATIONS & MITIGATION
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    add_bg(s8)
    add_header(s8, "Policy & Impact", "Sustainable Groundwater Management Strategies")

    recs = [
        ("Managed Aquifer Recharge (MAR)", "Artificial Recharge",
         "• Construction of check dams, percolation tanks, and recharge shafts in over-exploited blocks.\n"
         "• Routing excess monsoon runoff into depleted unconfined aquifers.",
         EMERALD),
        ("Demand-Side Interventions", "Extraction Quotas",
         "• Shift from flood irrigation to high-efficiency micro-irrigation (drip & sprinkler).\n"
         "• Crop diversification: replacing water-intensive paddy and sugarcane with millets and pulses.",
         TEAL),
        ("Community & Policy Governance", "Smart Metering",
         "• Real-time IoT piezometer telemetry on commercial tubewells.\n"
         "• Community-led participatory groundwater budgeting and seasonal extraction caps.",
         CYAN)
    ]

    for idx, (tag, title, body, clr) in enumerate(recs):
        x = Inches(0.8 + idx * 3.95)
        card = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.8), Inches(3.75), Inches(4.8))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = clr
        card.line.width = Pt(2)

        tb = s8.shapes.add_textbox(x + Inches(0.2), Inches(2.0), Inches(3.35), Inches(4.4))
        tf = tb.text_frame
        tf.word_wrap = True

        p1 = tf.paragraphs[0]
        p1.text = tag.upper()
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = clr

        p2 = tf.add_paragraph()
        p2.text = title
        p2.font.size = Pt(18)
        p2.font.bold = True
        p2.font.color.rgb = NAVY

        p3 = tf.add_paragraph()
        p3.text = "\n" + body
        p3.font.size = Pt(13)
        p3.font.color.rgb = TEXT_DARK

    s8.notes_slide.notes_text_frame.text = (
        "AI is only as good as the action it drives. When HydroGuard flags an aquifer as LOW or CRITICAL, the expert system "
        "prescribes actionable interventions. On the supply side, artificial recharge shafts capture peak monsoon rainfall. "
        "On the demand side, shifting from flood irrigation to drip irrigation reduces agricultural water withdrawal by 40 to 60%."
    )

    # =========================================================================
    # SLIDE 9: CONCLUSION & FUTURE WORK (Dark Forest Theme)
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    add_bg(s9, dark=True)
    add_header(s9, "Summary & Outlook", "Project Achievements & Future Scope", dark=True)

    # Left: Achievements
    card_l = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8))
    card_l.fill.solid()
    card_l.fill.fore_color.rgb = RGBColor(6, 78, 59)
    card_l.line.color.rgb = MINT
    card_l.line.width = Pt(1.5)

    tb = s9.shapes.add_textbox(Inches(1.0), Inches(2.0), Inches(5.2), Inches(4.4))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Academic & Technical Contributions"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = MINT

    p_body = tf.add_paragraph()
    p_body.text = (
        "\n✔ Genuine ML Training: Trained & evaluated Linear Regression, Random Forest, & GBR without dummy outputs.\n"
        "✔ State-of-the-art Evaluation: 0.228 mbgl MAE, 97.04% R² score on strict chronological validation.\n"
        "✔ Multi-Step Horizon Forecasts: Recursive multi-month predictions up to 12 months.\n"
        "✔ Explainable AI Expert System: 7 IF-THEN rules with transparent reasoning traces.\n"
        "✔ Full-Stack Interactive Portal: Modern 7-page dashboard with ESRI satellite mapping and live retraining."
    )
    p_body.font.size = Pt(12.5)
    p_body.font.color.rgb = RGBColor(240, 253, 248)

    # Right: Future Scope
    card_r = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.8), Inches(5.7), Inches(4.8))
    card_r.fill.solid()
    card_r.fill.fore_color.rgb = RGBColor(6, 78, 59)
    card_r.line.color.rgb = CYAN
    card_r.line.width = Pt(1.5)

    tb = s9.shapes.add_textbox(Inches(7.0), Inches(2.0), Inches(5.3), Inches(4.4))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Future Extensions"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = CYAN

    p_body = tf.add_paragraph()
    p_body.text = (
        "\n1. NASA GRACE Satellite Gravimetry:\n"
        "   - Integrating satellite terrestrial water storage anomalies for deep confined aquifers.\n"
        "2. Deep Learning Ensembles:\n"
        "   - Implementing LSTM and Temporal Fusion Transformers (TFT) for sub-daily telemetry.\n"
        "3. Live IoT Piezometer Ingestion:\n"
        "   - Direct API integration with CGWB National Water Informatics Centre (NWIC).\n"
        "4. Automated SMS/WhatsApp Alerts:\n"
        "   - Disseminating vernacular early warnings directly to local farmer cooperatives."
    )
    p_body.font.size = Pt(12.5)
    p_body.font.color.rgb = RGBColor(240, 253, 248)

    s9.notes_slide.notes_text_frame.text = (
        "In summary, HydroGuard successfully demonstrates an end-to-end applied AI solution for groundwater prediction. "
        "It meets and exceeds all academic criteria for AI Foundations: genuine ML training, chronological testing, "
        "explainable expert logic, and interactive usability.\n\n"
        "Thank you professors and evaluators. I am now open to your questions."
    )

    # Save to project folder
    output_path = os.path.join(os.getcwd(), "HydroGuard_Project_Presentation.pptx")
    updated_path = os.path.join(os.getcwd(), "HydroGuard_Project_Presentation_Updated.pptx")
    original_path = os.path.join(os.getcwd(), "HydroGuard_Project_Presentation_Original.pptx")
    
    # Save to the original 9-slide file
    prs.save(original_path)
    print(f"Presentation saved successfully to: {original_path}")
    
    try:
        prs.save(updated_path)
        print(f"Presentation saved successfully to: {updated_path}")
    except PermissionError:
        print("Note: Updated file was locked by PowerPoint")

    try:
        prs.save(output_path)
        print(f"Presentation saved successfully to: {output_path}")
    except PermissionError:
        print("Note: HydroGuard_Project_Presentation.pptx was locked by PowerPoint")
        
    return original_path

if __name__ == "__main__":
    create_deck()
