"""
train_model.py — Trains a Random Forest classifier to predict mental health risk.

Since we can't always guarantee a real dataset is present,
this script generates a realistic synthetic dataset based on
PHQ-9 and GAD-7 clinical patterns, then trains and saves the model.
"""

import os
import pickle
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, accuracy_score

MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")
ENCODER_PATH = os.path.join(os.path.dirname(__file__), "encoder.pkl")

FEATURES = [
    "sleep_hours",      # Hours of sleep (0–12)
    "mood_score",       # Self-rated mood (1–10, 10=best)
    "stress_level",     # Stress rating (1–10, 10=most stressed)
    "social_activity",  # Social interactions today (0–10)
    "skipped_meals",    # Number of meals skipped (0–3)
    "concentration",    # Ability to focus (1–10, 10=best)
    "hopelessness",     # Feeling of hopelessness (1–10, 10=most hopeless)
    "anxiety",          # Anxiety level (1–10, 10=most anxious)
    "fatigue",          # Fatigue level (1–10, 10=most fatigued)
]

def generate_synthetic_data(n_samples=2000):
    """
    Generate realistic synthetic mental health data.
    Patterns are based on PHQ-9 and GAD-7 clinical indicators.
    """
    np.random.seed(42)
    data = []

    for _ in range(n_samples):
        risk = np.random.choice(["Low", "Medium", "High"], p=[0.4, 0.35, 0.25])

        if risk == "Low":
            row = {
                "sleep_hours":     np.clip(np.random.normal(7.5, 1.0), 5, 10),
                "mood_score":      np.clip(np.random.normal(7.5, 1.2), 5, 10),
                "stress_level":    np.clip(np.random.normal(3.0, 1.5), 1, 6),
                "social_activity": np.clip(np.random.normal(6.0, 1.5), 2, 10),
                "skipped_meals":   np.random.choice([0, 1], p=[0.85, 0.15]),
                "concentration":   np.clip(np.random.normal(7.0, 1.2), 4, 10),
                "hopelessness":    np.clip(np.random.normal(2.0, 1.0), 1, 5),
                "anxiety":         np.clip(np.random.normal(2.5, 1.2), 1, 5),
                "fatigue":         np.clip(np.random.normal(3.0, 1.2), 1, 6),
                "risk_level":      risk
            }
        elif risk == "Medium":
            row = {
                "sleep_hours":     np.clip(np.random.normal(5.5, 1.2), 3, 8),
                "mood_score":      np.clip(np.random.normal(5.0, 1.5), 3, 7),
                "stress_level":    np.clip(np.random.normal(6.0, 1.5), 3, 9),
                "social_activity": np.clip(np.random.normal(4.0, 1.5), 1, 7),
                "skipped_meals":   np.random.choice([0, 1, 2], p=[0.4, 0.4, 0.2]),
                "concentration":   np.clip(np.random.normal(5.0, 1.5), 2, 8),
                "hopelessness":    np.clip(np.random.normal(5.0, 1.5), 2, 8),
                "anxiety":         np.clip(np.random.normal(5.5, 1.5), 2, 8),
                "fatigue":         np.clip(np.random.normal(5.5, 1.5), 2, 8),
                "risk_level":      risk
            }
        else:  # High
            row = {
                "sleep_hours":     np.clip(np.random.normal(3.5, 1.5), 0, 6),
                "mood_score":      np.clip(np.random.normal(2.5, 1.2), 1, 5),
                "stress_level":    np.clip(np.random.normal(8.5, 1.2), 5, 10),
                "social_activity": np.clip(np.random.normal(1.5, 1.0), 0, 4),
                "skipped_meals":   np.random.choice([1, 2, 3], p=[0.2, 0.4, 0.4]),
                "concentration":   np.clip(np.random.normal(2.5, 1.2), 1, 5),
                "hopelessness":    np.clip(np.random.normal(8.0, 1.2), 5, 10),
                "anxiety":         np.clip(np.random.normal(8.5, 1.0), 5, 10),
                "fatigue":         np.clip(np.random.normal(8.0, 1.2), 5, 10),
                "risk_level":      risk
            }

        data.append(row)

    df = pd.DataFrame(data)
    return df

def train_model():
    print("🔄 Generating training data...")
    df = generate_synthetic_data(2000)

    X = df[FEATURES]
    y = df["risk_level"]

    # Encode labels
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)

    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
    )

    print("🤖 Training Random Forest model...")
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=10,
        random_state=42,
        class_weight="balanced"
    )
    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"\n✅ Model Accuracy: {acc * 100:.2f}%")
    print("\n📊 Classification Report:")
    print(classification_report(y_test, y_pred, target_names=le.classes_))

    # Feature importance
    importances = model.feature_importances_
    feat_imp = sorted(zip(FEATURES, importances), key=lambda x: x[1], reverse=True)
    print("\n🔑 Feature Importance:")
    for feat, imp in feat_imp:
        print(f"   {feat:<20} {imp:.4f}")

    # Save model and encoder
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)
    with open(ENCODER_PATH, "wb") as f:
        pickle.dump(le, f)

    print(f"\n💾 Model saved to: {MODEL_PATH}")
    print(f"💾 Encoder saved to: {ENCODER_PATH}")
    return model, le

def load_model():
    with open(MODEL_PATH, "rb") as f:
        model = pickle.load(f)
    with open(ENCODER_PATH, "rb") as f:
        le = pickle.load(f)
    return model, le

def predict_risk(input_data: dict):
    """
    input_data: dict with keys matching FEATURES
    Returns: (risk_level string, confidence float)
    """
    model, le = load_model()
    X = pd.DataFrame([input_data])[FEATURES]
    pred_encoded = model.predict(X)[0]
    proba = model.predict_proba(X)[0]
    confidence = round(float(max(proba)) * 100, 2)
    risk_level = le.inverse_transform([pred_encoded])[0]
    return risk_level, confidence

if __name__ == "__main__":
    train_model()
