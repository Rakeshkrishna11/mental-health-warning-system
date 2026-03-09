"""
warning_engine.py — Analyzes user history and triggers early warnings.
This is what makes the app a TRUE early warning system, not just a predictor.
"""

from database.db_setup import get_recent_predictions, get_recent_responses

RISK_SCORE = {"Low": 1, "Medium": 2, "High": 3}

def analyze_warnings(user_id):
    """
    Analyzes last 5 days of data and returns a list of warnings.
    Returns: list of warning dicts with {type, message, severity}
    """
    warnings = []

    recent_preds = get_recent_predictions(user_id, days=5)
    recent_responses = get_recent_responses(user_id, days=5)

    if not recent_preds:
        return warnings  # Not enough data yet

    # ── Warning 1: Consistently High Risk ──────────────────────────────────
    high_count = recent_preds.count("High")
    if high_count >= 4:
        warnings.append({
            "type": "🚨 URGENT",
            "message": (
                f"You've been at HIGH risk for {high_count} of the last 5 days. "
                "Please consider reaching out to a mental health professional or a trusted person."
            ),
            "severity": "high",
            "action": "iCall India: 9152987821 | Vandrevala Foundation: 1860-2662-345"
        })
    elif high_count >= 2:
        warnings.append({
            "type": "⚠️ WARNING",
            "message": f"You've had {high_count} high-risk days recently. Monitor yourself closely.",
            "severity": "medium",
            "action": "Try journaling or a 10-minute mindfulness exercise today."
        })

    # ── Warning 2: Worsening Trend ─────────────────────────────────────────
    if len(recent_preds) >= 3:
        scores = [RISK_SCORE.get(r, 1) for r in recent_preds[:3]]  # Most recent 3
        if scores[0] >= scores[1] >= scores[2] and scores[0] > 1:
            warnings.append({
                "type": "📈 TREND ALERT",
                "message": "Your risk level has been increasing over the last 3 days.",
                "severity": "medium",
                "action": "Take a break today. Small changes make a big difference."
            })

    # ── Warning 3: Chronic Poor Sleep ─────────────────────────────────────
    if recent_responses:
        sleep_values = [r[1] for r in recent_responses if r[1] is not None]
        if len(sleep_values) >= 3 and all(s < 5 for s in sleep_values[:3]):
            warnings.append({
                "type": "😴 SLEEP ALERT",
                "message": "You've slept less than 5 hours for 3+ consecutive days.",
                "severity": "medium",
                "action": "Sleep deprivation severely impacts mental health. Try a consistent bedtime tonight."
            })

    # ── Warning 4: Persistent Low Mood ────────────────────────────────────
    if recent_responses:
        mood_values = [r[0] for r in recent_responses if r[0] is not None]
        if len(mood_values) >= 3 and all(m <= 3 for m in mood_values[:3]):
            warnings.append({
                "type": "😔 MOOD ALERT",
                "message": "Your mood has been consistently low for 3+ days.",
                "severity": "medium",
                "action": "Talk to someone you trust. You don't have to face this alone."
            })

    # ── Warning 5: High Sustained Stress ──────────────────────────────────
    if recent_responses:
        stress_values = [r[2] for r in recent_responses if r[2] is not None]
        if len(stress_values) >= 3 and all(s >= 8 for s in stress_values[:3]):
            warnings.append({
                "type": "😰 STRESS ALERT",
                "message": "You've reported very high stress for 3+ days.",
                "severity": "medium",
                "action": "Try deep breathing (4-7-8 technique) or a short walk outside."
            })

    return warnings


def get_suggestions(risk_level):
    """Returns personalized suggestions based on risk level."""
    suggestions = {
        "Low": [
            "✅ Keep up your healthy habits!",
            "🧘 Try a 5-minute meditation to maintain balance.",
            "📖 Read something you enjoy today.",
            "🏃 A short walk can boost your mood further.",
            "💬 Reach out to a friend just to connect.",
        ],
        "Medium": [
            "🌿 Take short breaks every 90 minutes today.",
            "📵 Reduce social media use for a few hours.",
            "💧 Stay hydrated — dehydration worsens anxiety.",
            "🎵 Listen to calming music or a podcast.",
            "📝 Write down 3 things you are grateful for tonight.",
            "🛌 Aim for 7-8 hours of sleep tonight.",
        ],
        "High": [
            "🆘 Please talk to someone you trust today.",
            "📞 iCall India Helpline: 9152987821 (free, confidential)",
            "🧘 Try box breathing: inhale 4s → hold 4s → exhale 4s → hold 4s.",
            "🚶 Go outside for even 10 minutes — sunlight helps.",
            "🍽️ Eat a proper meal today, even if small.",
            "📵 Step away from news and social media.",
            "🛌 Rest is not weakness — your body needs recovery.",
        ]
    }
    return suggestions.get(risk_level, suggestions["Medium"])


def get_risk_color(risk_level):
    colors = {"Low": "green", "Medium": "orange", "High": "red"}
    return colors.get(risk_level, "gray")


def get_risk_emoji(risk_level):
    emojis = {"Low": "🟢", "Medium": "🟡", "High": "🔴"}
    return emojis.get(risk_level, "⚪")
