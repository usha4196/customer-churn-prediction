import streamlit as st
import pandas as pd
import joblib
import json

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ChurnGuard AI",
    page_icon="🔮",
    layout="centered",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=DM+Sans:wght@300;400;500&display=swap');

/* ── Reset & Base ── */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [data-testid="stAppViewContainer"] {
    background: #0a0a0f;
    color: #e8e6f0;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(ellipse 80% 50% at 20% 0%, rgba(108,43,217,0.18) 0%, transparent 60%),
        radial-gradient(ellipse 60% 40% at 80% 100%, rgba(0,210,255,0.10) 0%, transparent 60%),
        #0a0a0f;
    min-height: 100vh;
}

[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stToolbar"] { display: none; }
.block-container { max-width: 780px; padding: 2rem 1.5rem 4rem; }

/* ── Hero ── */
.hero {
    text-align: center;
    padding: 3.5rem 0 2rem;
    animation: fadeDown 0.7s ease both;
}
.hero-badge {
    display: inline-block;
    background: linear-gradient(135deg, rgba(108,43,217,0.25), rgba(0,210,255,0.15));
    border: 1px solid rgba(108,43,217,0.4);
    color: #a78bfa;
    font-size: 0.72rem;
    font-weight: 500;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    padding: 0.35rem 1rem;
    border-radius: 99px;
    margin-bottom: 1.2rem;
}
.hero h1 {
    font-family: 'Syne', sans-serif;
    font-size: clamp(2.4rem, 6vw, 3.6rem);
    font-weight: 800;
    line-height: 1.08;
    background: linear-gradient(135deg, #ffffff 0%, #a78bfa 50%, #38bdf8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0.9rem;
}
.hero p {
    color: #8b8a9e;
    font-size: 1.05rem;
    font-weight: 300;
    max-width: 480px;
    margin: 0 auto;
    line-height: 1.6;
}

/* ── Card ── */
.card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 20px;
    padding: 2rem;
    margin-bottom: 1.5rem;
    backdrop-filter: blur(12px);
    animation: fadeUp 0.6s ease both;
}
.card-title {
    font-family: 'Syne', sans-serif;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #6c2bd9;
    margin-bottom: 1.2rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.card-title::after {
    content: '';
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, rgba(108,43,217,0.4), transparent);
}

/* ── Streamlit widget overrides ── */
div[data-testid="stSelectbox"] label,
div[data-testid="stSlider"] label,
div[data-testid="stNumberInput"] label {
    color: #b0aec8 !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.04em !important;
    margin-bottom: 0.3rem !important;
}

div[data-testid="stSelectbox"] > div > div {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    color: #e8e6f0 !important;
    transition: border-color 0.2s;
}
div[data-testid="stSelectbox"] > div > div:hover {
    border-color: rgba(108,43,217,0.6) !important;
}

div[data-testid="stNumberInput"] input {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    color: #e8e6f0 !important;
}
div[data-testid="stNumberInput"] input:focus {
    border-color: rgba(108,43,217,0.6) !important;
    box-shadow: 0 0 0 3px rgba(108,43,217,0.15) !important;
}

/* Slider accent */
div[data-testid="stSlider"] [data-baseweb="slider"] [role="slider"] {
    background: #6c2bd9 !important;
    border-color: #6c2bd9 !important;
}

/* ── Button ── */
div[data-testid="stButton"] > button {
    width: 100%;
    background: linear-gradient(135deg, #6c2bd9 0%, #4f46e5 50%, #0ea5e9 100%);
    color: white;
    border: none;
    border-radius: 14px;
    padding: 0.9rem 2rem;
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    letter-spacing: 0.05em;
    cursor: pointer;
    transition: all 0.25s ease;
    box-shadow: 0 4px 24px rgba(108,43,217,0.35);
    margin-top: 0.5rem;
}
div[data-testid="stButton"] > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 32px rgba(108,43,217,0.5);
}
div[data-testid="stButton"] > button:active {
    transform: translateY(0);
}

/* ── Result boxes ── */
.result-churn {
    background: linear-gradient(135deg, rgba(239,68,68,0.12), rgba(239,68,68,0.04));
    border: 1px solid rgba(239,68,68,0.35);
    border-radius: 16px;
    padding: 1.8rem;
    text-align: center;
    animation: pulse-red 2s ease infinite;
}
.result-stay {
    background: linear-gradient(135deg, rgba(16,185,129,0.12), rgba(16,185,129,0.04));
    border: 1px solid rgba(16,185,129,0.35);
    border-radius: 16px;
    padding: 1.8rem;
    text-align: center;
    animation: pulse-green 2s ease infinite;
}
.result-emoji { font-size: 3rem; margin-bottom: 0.6rem; }
.result-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.5rem;
    font-weight: 800;
    margin-bottom: 0.4rem;
}
.result-churn .result-title { color: #f87171; }
.result-stay  .result-title { color: #34d399; }
.result-prob {
    font-size: 0.9rem;
    color: #8b8a9e;
    font-weight: 300;
}

/* ── Stats row ── */
.stats-row {
    display: flex;
    gap: 1rem;
    margin-bottom: 1.5rem;
    animation: fadeUp 0.5s ease both;
}
.stat-box {
    flex: 1;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px;
    padding: 1.1rem;
    text-align: center;
}
.stat-num {
    font-family: 'Syne', sans-serif;
    font-size: 1.6rem;
    font-weight: 800;
    background: linear-gradient(135deg, #a78bfa, #38bdf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.stat-label { font-size: 0.72rem; color: #6b6a7e; margin-top: 0.2rem; letter-spacing: 0.06em; }

/* ── Animations ── */
@keyframes fadeDown {
    from { opacity: 0; transform: translateY(-20px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(16px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes pulse-red {
    0%,100% { box-shadow: 0 0 0 0 rgba(239,68,68,0); }
    50%      { box-shadow: 0 0 24px 4px rgba(239,68,68,0.12); }
}
@keyframes pulse-green {
    0%,100% { box-shadow: 0 0 0 0 rgba(16,185,129,0); }
    50%      { box-shadow: 0 0 24px 4px rgba(16,185,129,0.12); }
}
</style>
""", unsafe_allow_html=True)

# ── Load model ────────────────────────────────────────────────────────────────
@st.cache_resource
def load_model():
    m = joblib.load(r"C:\Users\usha4\OneDrive\Desktop\customer churn prediction\models\churn_model.pkl")
    with open(r"C:\Users\usha4\OneDrive\Desktop\customer churn prediction\models\columns.json") as f:
        cols = json.load(f)
    return m, cols

model, model_columns = load_model()

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-badge">✦ AI-Powered Analytics</div>
    <h1>ChurnGuard AI</h1>
    <p>Predict customer churn instantly using machine learning — keep your best customers before it's too late.</p>
</div>
""", unsafe_allow_html=True)

# ── Stats row ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="stats-row">
    <div class="stat-box">
        <div class="stat-num">79%</div>
        <div class="stat-label">Model Accuracy</div>
    </div>
    <div class="stat-box">
        <div class="stat-num">7,043</div>
        <div class="stat-label">Trained On</div>
    </div>
    <div class="stat-box">
        <div class="stat-num">30</div>
        <div class="stat-label">Features</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Form ──────────────────────────────────────────────────────────────────────
st.markdown('<div class="card"><div class="card-title">👤 Customer Profile</div>', unsafe_allow_html=True)
col1, col2 = st.columns(2)
with col1:
    gender   = st.selectbox("Gender", ["Male", "Female"])
    partner  = st.selectbox("Partner", ["Yes", "No"])
    senior   = st.selectbox("Senior Citizen", [0, 1], format_func=lambda x: "Yes" if x else "No")
with col2:
    dependents = st.selectbox("Dependents", ["Yes", "No"])
    tenure     = st.slider("Tenure (months)", 0, 72, 12)
    internet   = st.selectbox("Internet Service", ["DSL", "Fiber optic", "No"])
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="card"><div class="card-title">💳 Billing & Contract</div>', unsafe_allow_html=True)
col3, col4 = st.columns(2)
with col3:
    monthly_charges = st.number_input("Monthly Charges ($)", 0.0, 200.0, 65.0, step=0.5)
    contract        = st.selectbox("Contract Type", ["Month-to-month", "One year", "Two year"])
with col4:
    total_charges = st.number_input("Total Charges ($)", 0.0, 10000.0, 1200.0, step=10.0)
    payment       = st.selectbox("Payment Method", [
        "Electronic check", "Mailed check",
        "Bank transfer (automatic)", "Credit card (automatic)"
    ])
st.markdown('</div>', unsafe_allow_html=True)

# ── Predict ───────────────────────────────────────────────────────────────────
if st.button("🔮 Predict Churn Risk"):
    input_data = {
        "SeniorCitizen": senior,
        "tenure": tenure,
        "MonthlyCharges": monthly_charges,
        "TotalCharges": total_charges,
        "gender_Male": 1 if gender == "Male" else 0,
        "Partner_Yes": 1 if partner == "Yes" else 0,
        "Dependents_Yes": 1 if dependents == "Yes" else 0,
        "Contract_One year": 1 if contract == "One year" else 0,
        "Contract_Two year": 1 if contract == "Two year" else 0,
        "InternetService_Fiber optic": 1 if internet == "Fiber optic" else 0,
        "InternetService_No": 1 if internet == "No" else 0,
        "PaymentMethod_Credit card (automatic)": 1 if payment == "Credit card (automatic)" else 0,
        "PaymentMethod_Electronic check": 1 if payment == "Electronic check" else 0,
        "PaymentMethod_Mailed check": 1 if payment == "Mailed check" else 0,
    }

    input_df = pd.DataFrame([input_data])
    input_df = input_df.reindex(columns=model_columns, fill_value=0)

    prediction  = model.predict(input_df)[0]
    probability = model.predict_proba(input_df)[0][1]

    if prediction == 1:
        st.markdown(f"""
        <div class="result-churn">
            <div class="result-emoji">⚠️</div>
            <div class="result-title">High Churn Risk</div>
            <div class="result-prob">This customer has a <strong style="color:#f87171">{probability:.0%}</strong> probability of churning.<br>Consider reaching out with a retention offer.</div>
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="result-stay">
            <div class="result-emoji">✅</div>
            <div class="result-title">Customer Will Stay</div>
            <div class="result-prob">This customer has only a <strong style="color:#34d399">{probability:.0%}</strong> churn probability.<br>Keep up the great service!</div>
        </div>""", unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; margin-top:3rem; color:#3d3c50; font-size:0.75rem; letter-spacing:0.08em;">
    CHURNGUARD AI &nbsp;·&nbsp; BUILT WITH STREAMLIT &nbsp;·&nbsp; RANDOM FOREST MODEL
</div>
""", unsafe_allow_html=True)