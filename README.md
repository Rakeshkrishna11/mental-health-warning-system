# 🧠 Mental Health Early Warning System

> An AI-powered daily check-in app that predicts mental health risk levels and triggers early warnings based on 5-day trend analysis.

![Python](https://img.shields.io/badge/Python-3.9+-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red)
![Scikit-learn](https://img.shields.io/badge/ScikitLearn-1.4+-orange)
![SQLite](https://img.shields.io/badge/Database-SQLite-green)

---

## 🎯 Problem Statement

Mental health issues often go undetected until they reach a crisis point. Most people don't track their daily patterns, making it hard to notice warning signs early.

This app solves that by:
- Taking a 2-minute daily check-in (10 questions)
- Predicting risk level with an AI model (Low / Medium / High)
- **Monitoring 5-day trends** to trigger early warnings BEFORE it gets critical
- Showing visual insights to help users understand their own patterns

---

## 🖥️ Demo

| Daily Check-in | Risk Result | 30-Day Trends |
|---|---|---|
| 10 simple sliders | AI prediction + confidence | Line charts + pie charts |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.9+ |
| ML Model | Random Forest Classifier (Scikit-learn) |
| Database | SQLite (local, no setup needed) |
| UI | Streamlit |
| Charts | Plotly |
| Training Data | Synthetic data based on PHQ-9 & GAD-7 patterns |

---

## 📁 Project Structure

```
mental-health-warning-system/
│
├── app.py                      ← Main Streamlit UI
├── requirements.txt
├── README.md
│
├── model/
│   ├── train_model.py          ← ML training + prediction
│   ├── model.pkl               ← Saved trained model (auto-generated)
│   └── encoder.pkl             ← Label encoder (auto-generated)
│
├── database/
│   └── db_setup.py             ← SQLite schema + queries
│
└── engine/
    └── warning_engine.py       ← 5-day trend analysis + warnings
```

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/mental-health-warning-system.git
cd mental-health-warning-system
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

> **Note:** The AI model trains automatically on first launch (~10 seconds).

---

## 🤖 How the AI Works

### Model: Random Forest Classifier
- 200 decision trees trained on 2000 synthetic samples
- Based on clinical PHQ-9 (depression) and GAD-7 (anxiety) questionnaire patterns
- Outputs: `Low`, `Medium`, or `High` risk + confidence score

### Input Features
| Feature | Description |
|---|---|
| `sleep_hours` | Hours slept last night |
| `mood_score` | Self-rated mood (1–10) |
| `stress_level` | Stress today (1–10) |
| `social_activity` | Social interaction (0–10) |
| `skipped_meals` | Meals skipped (0–3) |
| `concentration` | Focus level (1–10) |
| `hopelessness` | Feelings of hopelessness (1–10) |
| `anxiety` | Anxiety level (1–10) |
| `fatigue` | Fatigue level (1–10) |

---

## 🚨 Early Warning System Logic

The app checks the last 5 days of data and triggers warnings if:

| Condition | Warning |
|---|---|
| High risk 4+ days | 🚨 URGENT — contact professional |
| High risk 2+ days | ⚠️ WARNING — monitor closely |
| Worsening trend 3 days | 📈 TREND ALERT |
| Sleep < 5hrs for 3 days | 😴 SLEEP ALERT |
| Mood ≤ 3 for 3 days | 😔 MOOD ALERT |
| Stress ≥ 8 for 3 days | 😰 STRESS ALERT |

---

## 🗄️ Database Schema

```sql
users       → user_id, name, age, gender, created_at
responses   → response_id, user_id, date, [all 9 features]
predictions → prediction_id, user_id, date, risk_level, confidence, suggestions
```

---

## 📊 Features

- [x] User registration & login
- [x] Daily check-in form (10 questions)
- [x] AI risk prediction with confidence score
- [x] Personalized suggestions per risk level
- [x] 5-day early warning engine
- [x] 30-day trend charts (risk, sleep, mood)
- [x] Risk distribution pie chart
- [x] Radar chart for daily overview
- [x] Local SQLite storage (no cloud, fully private)

---

## ⚕️ Disclaimer

This application is a **self-awareness tool only** and does **not** provide medical diagnosis or replace professional mental health care.

### 🆘 India Mental Health Helplines
- **iCall:** 9152987821
- **Vandrevala Foundation:** 1860-2662-345 (24/7, free)
- **NIMHANS:** 080-46110007
- **Snehi:** 044-24640050

---

## 👤 Author

Built as a social impact AI project to make mental health awareness accessible to everyone.

---

## 📄 License

MIT License — free to use and modify.
