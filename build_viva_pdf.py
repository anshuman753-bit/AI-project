"""
Generates a clean, professional, high-impact PDF cheat sheet:
"HydroGuard_Viva_And_Presentation_Script.pdf"
Contains the easiest 1-2 line answers for all viva questions (especially app.py)
plus an easy spoken presentation script at the end.
"""

import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

PDF_PATH = r"c:\Users\Anshuman Sharma\OneDrive\Documents\CSE276 Project\HydroGuard_Viva_And_Presentation_Script.pdf"

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            super(NumberedCanvas, self).showPage()
        super(NumberedCanvas, self).save()

    def draw_page_number(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))
        # Header rule & text
        self.drawString(54, 750, "HydroGuard — Viva Voce Master Cheat Sheet & Presentation Script (CSE276)")
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(54, 744, 558, 744)
        
        # Footer rule & text
        self.line(54, 45, 558, 45)
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 32, page_text)
        self.drawString(54, 32, "Lovely Professional University • CSE276 AI Foundations")
        self.restoreState()

def build_pdf():
    doc = SimpleDocTemplate(
        PDF_PATH,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )
    
    styles = getSampleStyleSheet()
    
    # Custom Palette
    FOREST = colors.HexColor("#064E3B")
    EMERALD = colors.HexColor("#059669")
    TEAL = colors.HexColor("#0D9488")
    NAVY = colors.HexColor("#0F172A")
    SLATE = colors.HexColor("#334155")
    MUTED = colors.HexColor("#64748B")
    CRITICAL = colors.HexColor("#E11D48")
    LIGHT_BG = colors.HexColor("#F8FAFC")
    EMERALD_LIGHT = colors.HexColor("#ECFDF5")
    
    # Custom Paragraph Styles
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=26,
        textColor=FOREST,
        spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=11,
        leading=14,
        textColor=TEAL,
        spaceAfter=15
    )
    section_h1 = ParagraphStyle(
        "SectionH1",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        textColor=FOREST,
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    )
    q_title = ParagraphStyle(
        "QTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=13,
        textColor=NAVY
    )
    q_code = ParagraphStyle(
        "QCode",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=8,
        leading=10,
        textColor=MUTED
    )
    a_text = ParagraphStyle(
        "AText",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=13,
        textColor=SLATE
    )
    a_bold = ParagraphStyle(
        "ABold",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=13,
        textColor=EMERALD
    )
    script_slide_title = ParagraphStyle(
        "SlideTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=14,
        textColor=FOREST,
        spaceBefore=8,
        spaceAfter=3,
        keepWithNext=True
    )
    script_say = ParagraphStyle(
        "ScriptSay",
        parent=styles["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=9.5,
        leading=13.5,
        textColor=SLATE
    )

    story = []
    
    # ---------------------------------------------------------
    # HEADER BANNER
    # ---------------------------------------------------------
    story.append(Paragraph("HydroGuard: Viva Master Cheat Sheet", title_style))
    story.append(Paragraph("Easiest 1–2 Line Answers for Code Questions (app.py) + Complete Presentation Script", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=EMERALD, spaceAfter=12))

    # ---------------------------------------------------------
    # PART 1: TOP 5 GOLDEN RULES (Memorize these 5 lines!)
    # ---------------------------------------------------------
    story.append(Paragraph("🔥 The 5 Golden Facts to Memorize First", section_h1))
    
    golden_data = [
        [
            Paragraph("<b>1. What is mbgl?</b>", q_title),
            Paragraph("<b>Metres Below Ground Level.</b> Higher value = deeper water table = <b>Severe Depletion</b>. Lower value = water near surface = <b>Recharged</b>.", a_text)
        ],
        [
            Paragraph("<b>2. Train / Test Split</b>", q_title),
            Paragraph("<b>Chronological 80:20 split.</b> Never use random shuffle in time-series to prevent <b>future data leakage</b>.", a_text)
        ],
        [
            Paragraph("<b>3. Best ML Model</b>", q_title),
            Paragraph("<b>Linear Regression (R² = 0.9704, MAE = 0.228 mbgl / 23 cm).</b> Tree models cannot extrapolate ongoing depletion trends.", a_text)
        ],
        [
            Paragraph("<b>4. Expert System Role</b>", q_title),
            Paragraph("<b>Symbolic AI (7 IF-THEN rules).</b> Converts raw numbers into human-readable safety tiers (SAFE, MODERATE, LOW, CRITICAL) and actionable advice.", a_text)
        ],
        [
            Paragraph("<b>5. Multi-Step Forecast</b>", q_title),
            Paragraph("<b>Autoregressive recursive loop.</b> Month 1's prediction becomes Lag 1 for Month 2, dynamically forecasting up to 12 months.", a_text)
        ]
    ]
    t_golden = Table(golden_data, colWidths=[150, 354])
    t_golden.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), LIGHT_BG),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_golden)
    story.append(Spacer(1, 10))

    # ---------------------------------------------------------
    # PART 2: APP.PY SPECIFIC QUESTIONS (Easiest 1-Line Answers)
    # ---------------------------------------------------------
    story.append(Paragraph("💻 Direct `app.py` Code Questions & Easy Answers", section_h1))

    app_qa = [
        (
            "Q1: What does `st.session_state` do? (Lines 63–84)",
            "if 'raw_df' not in st.session_state: st.session_state.raw_df = df",
            "Streamlit re-runs the entire Python script on every single click. <b>st.session_state saves our data and trained models in server memory</b> so they don't get erased when a user clicks a button."
        ),
        (
            "Q2: What is `@st.cache_data(ttl=600)` on line 88?",
            "@st.cache_data(ttl=600) def get_all_stations_summary(...):",
            "<b>It caches the station summary in memory for 10 minutes (600 seconds)</b> so the app doesn't slow down by recalculating summaries on every dropdown change."
        ),
        (
            "Q3: Why `delta_color='inverse'` on line 511?",
            "m3.metric('Projected Change', f'{delta:+.2f} m', delta_color='inverse')",
            "Because in groundwater (mbgl), <b>an increase is bad (depletion) and a decrease is good (recharge)</b>. 'inverse' turns positive changes RED and negative changes GREEN."
        ),
        (
            "Q4: What happens when the user clicks 'Forecast' on line 453?",
            "if predict_button: forecast_res = generate_future_forecast(...)",
            "It runs the recursive time-series model for the chosen horizon (1, 3, 6, 12 months), stores results in session state, and passes the predicted depth to the Expert System to generate alerts."
        ),
        (
            "Q5: How do the cascading dropdowns work? (Lines 342–355)",
            "selected_state -> filters districts -> selected_district -> filters stations",
            "<b>Selecting a State filters the list of Districts, and selecting a District filters the Stations</b>, guaranteeing users can never pick an invalid well location."
        ),
        (
            "Q6: What does `st.rerun()` do on line 658?",
            "expert_system.update_thresholds(...); st.rerun()",
            "<b>It immediately restarts the script execution</b> so the newly adjusted threshold sliders update the entire dashboard and map in real time."
        ),
        (
            "Q7: How does CSV download work without creating temp files? (Line 404)",
            "st.download_button(data=csv_data, file_name='...', mime='text/csv')",
            "It converts the station records into an in-memory UTF-8 byte stream directly via <b>st.download_button()</b>, sending it straight to the browser without creating temporary files on the hard drive."
        ),
        (
            "Q8: How does live model retraining work inside Streamlit? (Lines 877–895)",
            "new_pipeline.train_and_evaluate_all(); new_pipeline.save_model('models')",
            "It trains all 3 algorithms live on the selected well, saves the best model to <b>models/trained_model.pkl</b>, and updates <b>st.session_state.model_pipeline</b> without needing a server restart."
        ),
        (
            "Q9: Why do you have `sys.path.insert(0, ROOT_DIR)` at the top? (Lines 15–17)",
            "ROOT_DIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ROOT_DIR)",
            "It tells Python to always look inside our project root folder so that internal imports like <b>from src.prediction import ...</b> always work properly."
        )
    ]

    for q, code, ans in app_qa:
        card = [
            [Paragraph(f"<b>{q}</b>", q_title)],
            [Paragraph(f"<code>{code}</code>", q_code)],
            [Paragraph(f"<b>👉 Say this:</b> {ans}", a_text)]
        ]
        t = Table(card, colWidths=[504])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.white),
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#CBD5E1")),
            ('LINEBELOW', (0,0), (-1,0), 0.5, colors.HexColor("#E2E8F0")),
            ('LINEBELOW', (0,1), (-1,1), 0.5, colors.HexColor("#E2E8F0")),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('TOPPADDING', (0,0), (-1,-1), 4),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ('LEFTPADDING', (0,0), (-1,-1), 6),
            ('RIGHTPADDING', (0,0), (-1,-1), 6),
        ]))
        story.append(t)
        story.append(Spacer(1, 6))

    story.append(PageBreak())

    # ---------------------------------------------------------
    # PART 3: BACKEND CODE QUESTIONS (src/*.py)
    # ---------------------------------------------------------
    story.append(Paragraph("⚙️ Core Backend Code Questions (src/*.py)", section_h1))

    backend_qa = [
        (
            "Why use sin/cos for month? (data_preprocessing.py line 174)",
            "Month is cyclical. sin and cos connect December (12) and January (1) so the model knows they are adjacent winter months, not far apart."
        ),
        (
            "What does .shift(1) do? (data_preprocessing.py line 179)",
            "It creates Lag 1 by pulling the previous observation down by one row, capturing aquifer memory (what the water level was last month)."
        ),
        (
            "Why did Linear Regression beat Random Forest? (model_training.py)",
            "Groundwater has a continuous downward slope. Decision trees split data into step-boxes and cannot predict values outside their historical training range. Linear Regression extrapolates continuous linear trends smoothly."
        ),
        (
            "How does recursive forecasting work? (prediction.py line 135–139)",
            "The model predicts month 1, adds it to the depth history, and that prediction becomes Lag 1 to predict month 2, repeating up to month 12."
        ),
        (
            "What do MAE and RMSE mean? (evaluation.py)",
            "MAE (0.228 m) means on average our prediction is off by only 23 cm. RMSE (0.301 m) penalizes big errors; because it is close to MAE, we have zero big outlier mistakes."
        ),
        (
            "What are the 4 Expert System tiers? (expert_system.py)",
            "SAFE (≤ 5 mbgl), MODERATE (5–10 mbgl), LOW (10–20 mbgl), and CRITICAL (> 20 mbgl). Critical triggers an immediate alert to stop heavy tubewell pumping."
        )
    ]

    for q, ans in backend_qa:
        card = [
            [Paragraph(f"<b>{q}</b>", q_title)],
            [Paragraph(f"<b>👉 Say this:</b> {ans}", a_text)]
        ]
        t = Table(card, colWidths=[504])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), LIGHT_BG),
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#CBD5E1")),
            ('LINEBELOW', (0,0), (-1,0), 0.5, colors.HexColor("#E2E8F0")),
            ('TOPPADDING', (0,0), (-1,-1), 4),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ('LEFTPADDING', (0,0), (-1,-1), 6),
            ('RIGHTPADDING', (0,0), (-1,-1), 6),
        ]))
        story.append(t)
        story.append(Spacer(1, 6))

    story.append(Spacer(1, 10))

    # ---------------------------------------------------------
    # PART 4: EASY PRESENTATION SCRIPT (Word-for-Word)
    # ---------------------------------------------------------
    story.append(Paragraph("🎤 Easy Slide-by-Slide Presentation Speech Script", section_h1))
    story.append(Paragraph("Read this naturally during your presentation. It takes about 4 to 5 minutes total.", subtitle_style))

    slides = [
        (
            "Slide 1: Title Slide",
            "\"Good morning teachers. Today I am presenting my AI Foundations capstone project: HydroGuard, a Groundwater Level Prediction and Early Warning System. Our project combines real Machine Learning time-series regression with an explainable Rule-Based Expert System to protect Indian aquifers from severe depletion.\""
        ),
        (
            "Slide 2: Problem & Motivation",
            "\"India is the largest extractor of groundwater globally. Over 65% of our agricultural units are under critical water stress. The main problem is that government monitoring is retrospective—we only find out an aquifer is depleted after wells dry up. HydroGuard solves this by giving authorities up to 12 months of advance warning.\""
        ),
        (
            "Slide 3: Dataset & Feature Engineering",
            "\"We used 936 observations from the Central Ground Water Board across 18 stations in 7 states. A crucial domain rule is mbgl—metres below ground level. Higher values mean deeper water tables and worse depletion. We engineered lag features (lags 1 through 4), rolling moving averages, and cyclical sine/cosine month encodings to capture seasonal monsoon cycles. Most importantly, we used a strict chronological train/test split to prevent data leakage.\""
        ),
        (
            "Slide 4: ML Architecture & Recursive Forecasting",
            "\"We trained three models: Linear Regression, Random Forest, and Gradient Boosting. Real models only predict one step ahead. To predict 3, 6, or 12 months ahead without fake numbers, we built an iterative recursive forecasting loop: the prediction for month 1 dynamically becomes Lag 1 for month 2, repeating up to month 12.\""
        ),
        (
            "Slide 5: Model Evaluation & Results",
            "\"Evaluating on our unseen chronological test set, Linear Regression achieved the best performance with an R-squared of 0.9704 and an MAE of 0.2284 meters—meaning our predictions are accurate to within roughly 23 centimeters. Linear Regression outperformed tree models because groundwater follows smooth, continuous physical inertia trends, which tree algorithms cannot extrapolate beyond historical ranges.\""
        ),
        (
            "Slide 6: Rule-Based Expert System (Explainable AI)",
            "\"To avoid black-box opacity, we built a Rule-Based Expert System using 7 IF-THEN rules. It classifies aquifers into four tiers: SAFE, MODERATE, LOW, and CRITICAL. The thresholds are completely configurable. Crucially, the app prints the exact rule fired, why it fired, and recommended actions like rainwater harvesting and tubewell pumping cuts.\""
        ),
        (
            "Slide 7: Frontend UI & Satellite Map",
            "\"Our application is built in Streamlit and features 7 modules: a high-resolution orbital satellite map using ESRI tiles, interactive Plotly trend graphs, multi-horizon forecast selectors, and a custom CSV upload hub with live model retraining.\""
        ),
        (
            "Slide 8: Sustainable Recommendations",
            "\"When HydroGuard flags an aquifer as critical, it prescribes actionable mitigation: constructing check dams for Managed Aquifer Recharge, shifting from flood irrigation to drip irrigation, and implementing extraction quotas.\""
        ),
        (
            "Slide 9: Conclusion & Q&A",
            "\"In conclusion, HydroGuard demonstrates a complete end-to-end AI system: genuine chronological ML, recursive forecasting, explainable rules, and an interactive interface. Thank you, and I am now ready for your questions.\""
        )
    ]

    for title, script in slides:
        p_card = [
            [Paragraph(f"<b>{title}</b>", script_slide_title)],
            [Paragraph(f"{script}", script_say)]
        ]
        t = Table(p_card, colWidths=[504])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F0FDF8")),
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#A7F3D0")),
            ('LINEBELOW', (0,0), (-1,0), 0.5, colors.HexColor("#6EE7B7")),
            ('TOPPADDING', (0,0), (-1,-1), 4),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ('LEFTPADDING', (0,0), (-1,-1), 6),
            ('RIGHTPADDING', (0,0), (-1,-1), 6),
        ]))
        story.append(t)
        story.append(Spacer(1, 5))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF generated successfully at: {PDF_PATH}")
    return PDF_PATH

if __name__ == "__main__":
    build_pdf()
