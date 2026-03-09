"""
app.py — Mental Health Early Warning System
Main Streamlit application.

Run with: streamlit run app.py
"""

import os
import sys
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

# ── Add project root to path ───────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.db_setup import (
    setup_database, save_user, get_user_by_name,
    save_response, save_prediction, get_user_history
)
from model.train_model import predict_risk, load_model, MODEL_PATH
from engine.warning_engine import (
    analyze_warnings, get_suggestions, get_risk_color, get_risk_emoji
)

# ── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Mental Health Early Warning System",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #2E4057;
        text-align: center;
        padding: 1rem 0 0.5rem 0;
    }
    .sub-header {
        font-size: 1rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .risk-card {
        padding: 1.5rem;
        border-radius: 12px;
        text-align: center;
        margin: 1rem 0;
    }
    .risk-high   { background: #ffe0e0; border: 2px solid #e53e3e; }
    .risk-medium { background: #fff3cd; border: 2px solid #f6ad55; }
    .risk-low    { background: #e0f7e9; border: 2px solid #38a169; }
    .warning-box {
        padding: 1rem 1.5rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 5px solid;
    }
    .warn-high   { background: #fff5f5; border-color: #e53e3e; }
    .warn-medium { background: #fffbeb; border-color: #f6ad55; }
    .suggestion-item {
        padding: 0.4rem 0.8rem;
        background: #f7f9fc;
        border-radius: 8px;
        margin: 0.3rem 0;
        font-size: 0.95rem;
    }
    .stSlider > div > div > div { color: #2E4057; }
    footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── Init ───────────────────────────────────────────────────────────────────
setup_database()

# Train model if not present
if not os.path.exists(MODEL_PATH):
    with st.spinner("⚙️ Training AI model for the first time... (takes ~10 seconds)"):
        from model.train_model import train_model
        train_model()

# ── Session State ──────────────────────────────────────────────────────────
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "user_name" not in st.session_state:
    st.session_state.user_name = None

# ══════════════════════════════════════════════════════════════════════════
# SIDEBAR — User Login / Register
# ══════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.image("https://img.icons8.com/color/96/mental-health.png", width=80)
    st.title("🧠 MindCheck")
    st.caption("Your daily mental health companion")
    st.divider()

    if st.session_state.user_id is None:
        st.subheader("👤 Get Started")
        tab_login, tab_register = st.tabs(["Login", "Register"])

        with tab_register:
            reg_name   = st.text_input("Full Name", key="reg_name")
            reg_age    = st.number_input("Age", 10, 100, 20, key="reg_age")
            reg_gender = st.selectbox("Gender", ["Prefer not to say", "Male", "Female", "Other"], key="reg_gender")
            if st.button("Create Account", use_container_width=True):
                if reg_name.strip():
                    existing = get_user_by_name(reg_name.strip())
                    if existing:
                        st.warning("Name already exists. Please login.")
                    else:
                        uid = save_user(reg_name.strip(), reg_age, reg_gender)
                        st.session_state.user_id   = uid
                        st.session_state.user_name = reg_name.strip()
                        st.success(f"Welcome, {reg_name}! 🎉")
                        st.rerun()
                else:
                    st.error("Please enter your name.")

        with tab_login:
            login_name = st.text_input("Your Name", key="login_name")
            if st.button("Login", use_container_width=True):
                user = get_user_by_name(login_name.strip())
                if user:
                    st.session_state.user_id   = user[0]
                    st.session_state.user_name = user[1]
                    st.success(f"Welcome back, {user[1]}! 👋")
                    st.rerun()
                else:
                    st.error("User not found. Please register first.")
    else:
        st.success(f"👋 Hi, {st.session_state.user_name}!")
        st.caption(f"📅 {datetime.now().strftime('%A, %d %B %Y')}")
        st.divider()
        st.markdown("**Navigation**")
        page = st.radio("", ["📋 Daily Check-in", "📈 My Trends", "ℹ️ About"], label_visibility="collapsed")
        st.divider()
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.user_id   = None
            st.session_state.user_name = None
            st.rerun()
    
    st.divider()
    st.caption("🔒 Your data is stored locally and privately.")
    st.caption("⚕️ This app does not replace professional help.")

# ══════════════════════════════════════════════════════════════════════════
# MAIN CONTENT
# ══════════════════════════════════════════════════════════════════════════

if st.session_state.user_id is None:
    # ── Landing Page ───────────────────────────────────────────────────────
    st.markdown('<div class="main-header">🧠 Mental Health Early Warning System</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">AI-powered daily check-ins to help you stay ahead of your mental health</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("**📋 Daily Check-in**\nAnswer 10 quick questions about your day — takes under 2 minutes.")
    with col2:
        st.info("**🤖 AI Risk Prediction**\nOur model assesses your mental health risk: Low, Medium, or High.")
    with col3:
        st.info("**📈 Trend Tracking**\nSee how you've been doing over the past 30 days with visual charts.")

    st.divider()
    st.markdown("### ⚠️ Disclaimer")
    st.warning(
        "This app is a supportive tool for self-awareness, **not a medical diagnosis**. "
        "If you are in crisis, please contact a professional immediately.\n\n"
        "**India Helplines:**\n"
        "- iCall: 9152987821\n"
        "- Vandrevala Foundation: 1860-2662-345 (24/7)\n"
        "- NIMHANS: 080-46110007"
    )

else:
    # ── Authenticated Pages ────────────────────────────────────────────────
    if "page" not in dir():
        page = "📋 Daily Check-in"

    # ════════════════════════════════════════════════════════════════════════
    # PAGE 1: Daily Check-in
    # ════════════════════════════════════════════════════════════════════════
    if page == "📋 Daily Check-in":
        st.markdown('<div class="main-header">📋 Daily Mental Health Check-in</div>', unsafe_allow_html=True)
        st.markdown('<div class="sub-header">Answer honestly — your responses are private and help the AI assess you better</div>', unsafe_allow_html=True)

        with st.form("checkin_form"):
            st.markdown("### 😴 Sleep")
            sleep_hours = st.slider("How many hours did you sleep last night?", 0.0, 12.0, 7.0, 0.5)

            st.markdown("### 😊 Mood & Emotions")
            col1, col2 = st.columns(2)
            with col1:
                mood_score    = st.slider("Rate your overall mood today (10 = great)", 1, 10, 5)
                hopelessness  = st.slider("Did you feel hopeless or empty? (10 = very much)", 1, 10, 3)
            with col2:
                anxiety       = st.slider("How anxious did you feel today? (10 = very anxious)", 1, 10, 3)
                fatigue       = st.slider("How fatigued/exhausted do you feel? (10 = extremely)", 1, 10, 4)

            st.markdown("### 😰 Stress & Focus")
            col3, col4 = st.columns(2)
            with col3:
                stress_level  = st.slider("Stress level today (10 = extremely stressed)", 1, 10, 4)
            with col4:
                concentration = st.slider("Ability to concentrate (10 = very focused)", 1, 10, 6)

            st.markdown("### 🤝 Lifestyle")
            col5, col6 = st.columns(2)
            with col5:
                social_activity = st.slider("Social interactions today (10 = very social)", 0, 10, 5)
            with col6:
                skipped_meals   = st.select_slider("Meals skipped today", options=[0, 1, 2, 3], value=0)

            st.divider()
            submitted = st.form_submit_button("🔍 Analyze My Mental Health", use_container_width=True)

        if submitted:
            input_data = {
                "sleep_hours":     sleep_hours,
                "mood_score":      mood_score,
                "stress_level":    stress_level,
                "social_activity": social_activity,
                "skipped_meals":   skipped_meals,
                "concentration":   concentration,
                "hopelessness":    hopelessness,
                "anxiety":         anxiety,
                "fatigue":         fatigue,
            }

            # Save to DB
            save_response(st.session_state.user_id, input_data)

            # Predict
            with st.spinner("🤖 AI is analyzing your responses..."):
                risk_level, confidence = predict_risk(input_data)

            # Get suggestions & warnings
            suggestions = get_suggestions(risk_level)
            save_prediction(st.session_state.user_id, risk_level, confidence, " | ".join(suggestions))
            warnings = analyze_warnings(st.session_state.user_id)

            st.divider()

            # ── Result Card ────────────────────────────────────────────────
            emoji = get_risk_emoji(risk_level)
            css_class = f"risk-{risk_level.lower()}"
            st.markdown(f"""
            <div class="risk-card {css_class}">
                <h1>{emoji} {risk_level} Risk</h1>
                <p style="font-size:1.1rem;">Model Confidence: <strong>{confidence}%</strong></p>
            </div>
            """, unsafe_allow_html=True)

            # ── Warnings ───────────────────────────────────────────────────
            if warnings:
                st.markdown("### 🚨 Early Warnings")
                for w in warnings:
                    css = "warn-high" if w["severity"] == "high" else "warn-medium"
                    st.markdown(f"""
                    <div class="warning-box {css}">
                        <strong>{w['type']}</strong><br>
                        {w['message']}<br>
                        <small>💡 {w['action']}</small>
                    </div>
                    """, unsafe_allow_html=True)

            # ── Suggestions ────────────────────────────────────────────────
            st.markdown("### 💡 Today's Suggestions")
            for s in suggestions:
                st.markdown(f'<div class="suggestion-item">{s}</div>', unsafe_allow_html=True)

            # ── Input Summary Radar Chart ──────────────────────────────────
            st.markdown("### 📊 Your Response Overview")
            categories = ["Sleep", "Mood", "Low Stress", "Social", "Focus", "Low Fatigue"]
            values = [
                sleep_hours / 12 * 10,
                mood_score,
                10 - stress_level,
                social_activity,
                concentration,
                10 - fatigue,
            ]
            fig = go.Figure(data=go.Scatterpolar(
                r=values + [values[0]],
                theta=categories + [categories[0]],
                fill='toself',
                line_color='#4A90D9',
                fillcolor='rgba(74,144,217,0.2)'
            ))
            fig.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
                showlegend=False,
                height=400,
                margin=dict(l=40, r=40, t=40, b=40)
            )
            st.plotly_chart(fig, use_container_width=True)

    # ════════════════════════════════════════════════════════════════════════
    # PAGE 2: My Trends
    # ════════════════════════════════════════════════════════════════════════
    elif page == "📈 My Trends":
        st.markdown('<div class="main-header">📈 Your 30-Day Mental Health Trends</div>', unsafe_allow_html=True)

        history = get_user_history(st.session_state.user_id, days=30)

        if not history:
            st.info("No data yet. Complete your first daily check-in to start tracking! 📋")
        else:
            df = pd.DataFrame(history, columns=[
                "Date", "Risk Level", "Confidence", "Sleep Hours", "Mood Score", "Stress Level"
            ])
            df["Date"] = pd.to_datetime(df["Date"])
            df = df.sort_values("Date")

            risk_map = {"Low": 1, "Medium": 2, "High": 3}
            df["Risk Score"] = df["Risk Level"].map(risk_map)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("📅 Days Tracked", len(df))
            with col2:
                most_common = df["Risk Level"].mode()[0]
                st.metric("📊 Most Common Risk", most_common)
            with col3:
                avg_mood = round(df["Mood Score"].mean(), 1)
                st.metric("😊 Avg Mood Score", f"{avg_mood}/10")

            st.divider()

            # Risk trend
            st.markdown("#### 🔴 Risk Level Over Time")
            fig1 = go.Figure()
            color_map = {"Low": "#38a169", "Medium": "#f6ad55", "High": "#e53e3e"}
            for level in ["Low", "Medium", "High"]:
                mask = df["Risk Level"] == level
                fig1.add_trace(go.Scatter(
                    x=df[mask]["Date"], y=df[mask]["Risk Score"],
                    mode="markers", name=level,
                    marker=dict(size=12, color=color_map[level])
                ))
            fig1.add_trace(go.Scatter(
                x=df["Date"], y=df["Risk Score"],
                mode="lines", name="Trend",
                line=dict(color="#aaa", dash="dot", width=1),
                showlegend=False
            ))
            fig1.update_layout(
                yaxis=dict(tickvals=[1, 2, 3], ticktext=["Low", "Medium", "High"]),
                height=350, margin=dict(l=10, r=10, t=10, b=10)
            )
            st.plotly_chart(fig1, use_container_width=True)

            # Sleep & Mood
            st.markdown("#### 😴 Sleep & Mood Over Time")
            fig2 = go.Figure()
            fig2.add_trace(go.Bar(x=df["Date"], y=df["Sleep Hours"], name="Sleep Hours", marker_color="#4A90D9", opacity=0.7))
            fig2.add_trace(go.Scatter(x=df["Date"], y=df["Mood Score"], name="Mood Score", line=dict(color="#f6ad55", width=2), yaxis="y2"))
            fig2.update_layout(
                yaxis=dict(title="Sleep Hours", range=[0, 12]),
                yaxis2=dict(title="Mood Score", range=[0, 10], overlaying="y", side="right"),
                height=350, margin=dict(l=10, r=10, t=10, b=10),
                legend=dict(orientation="h")
            )
            st.plotly_chart(fig2, use_container_width=True)

            # Risk distribution pie
            st.markdown("#### 🥧 Risk Distribution")
            risk_counts = df["Risk Level"].value_counts().reset_index()
            risk_counts.columns = ["Risk Level", "Count"]
            fig3 = px.pie(risk_counts, values="Count", names="Risk Level",
                          color="Risk Level",
                          color_discrete_map=color_map,
                          hole=0.4)
            fig3.update_layout(height=350)
            st.plotly_chart(fig3, use_container_width=True)

            # Raw data table
            with st.expander("📄 View Raw Data"):
                st.dataframe(df.drop(columns=["Risk Score"]).set_index("Date"), use_container_width=True)

    # ════════════════════════════════════════════════════════════════════════
    # PAGE 3: About
    # ════════════════════════════════════════════════════════════════════════
    elif page == "ℹ️ About":
        st.markdown('<div class="main-header">ℹ️ About This Project</div>', unsafe_allow_html=True)
        st.markdown("""
        ## 🧠 Mental Health Early Warning System

        This project was built to help people track and understand their mental health patterns
        using the power of AI — making early intervention accessible to everyone.

        ---

        ### 🛠️ Tech Stack
        | Component | Technology |
        |---|---|
        | Language | Python |
        | ML Model | Random Forest (Scikit-learn) |
        | Database | SQLite |
        | UI | Streamlit |
        | Charts | Plotly |

        ### 🤖 How the AI Works
        - Trained on **2000 synthetic samples** based on clinical PHQ-9 and GAD-7 patterns
        - Uses **Random Forest** with 200 estimators
        - Predicts **Low / Medium / High** risk with a confidence score
        - Key features: sleep, mood, stress, anxiety, hopelessness, fatigue

        ### 🚨 Early Warning Logic
        The app doesn't just predict — it **monitors trends over 5 days** and warns you if:
        - You've been at High risk for 4+ days
        - Your risk is worsening over 3 consecutive days
        - Sleep has been under 5 hours for 3+ days
        - Mood has been below 3/10 for 3+ days
        - Stress has been above 8/10 for 3+ days

        ---
        ### ⚕️ Important Note
        This app is for **self-awareness only** and does not replace professional mental health care.

        **India Helplines:**
        - **iCall:** 9152987821
        - **Vandrevala Foundation:** 1860-2662-345 (24/7)
        - **NIMHANS:** 080-46110007
        - **Snehi:** 044-24640050
        """)
