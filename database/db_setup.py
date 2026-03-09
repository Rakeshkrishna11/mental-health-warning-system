import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "mental_health.db")

def get_connection():
    return sqlite3.connect(DB_PATH)

def setup_database():
    conn = get_connection()
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Daily responses table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS responses (
            response_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            date TEXT DEFAULT (DATE('now')),
            sleep_hours REAL,
            mood_score INTEGER,
            stress_level INTEGER,
            social_activity INTEGER,
            skipped_meals INTEGER,
            concentration INTEGER,
            hopelessness INTEGER,
            anxiety INTEGER,
            fatigue INTEGER,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    # Predictions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            prediction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            date TEXT DEFAULT (DATE('now')),
            risk_level TEXT,
            confidence_score REAL,
            suggestions TEXT,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    conn.commit()
    conn.close()
    print("✅ Database setup complete.")

def save_user(name, age, gender):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (name, age, gender) VALUES (?, ?, ?)",
        (name, age, gender)
    )
    conn.commit()
    user_id = cursor.lastrowid
    conn.close()
    return user_id

def get_user_by_name(name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE name = ?", (name,))
    user = cursor.fetchone()
    conn.close()
    return user

def save_response(user_id, data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO responses 
        (user_id, sleep_hours, mood_score, stress_level, social_activity,
         skipped_meals, concentration, hopelessness, anxiety, fatigue)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        data["sleep_hours"],
        data["mood_score"],
        data["stress_level"],
        data["social_activity"],
        data["skipped_meals"],
        data["concentration"],
        data["hopelessness"],
        data["anxiety"],
        data["fatigue"]
    ))
    conn.commit()
    conn.close()

def save_prediction(user_id, risk_level, confidence, suggestions):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO predictions (user_id, risk_level, confidence_score, suggestions)
        VALUES (?, ?, ?, ?)
    """, (user_id, risk_level, confidence, suggestions))
    conn.commit()
    conn.close()

def get_user_history(user_id, days=30):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.date, p.risk_level, p.confidence_score,
               r.sleep_hours, r.mood_score, r.stress_level
        FROM predictions p
        JOIN responses r ON p.user_id = r.user_id AND p.date = r.date
        WHERE p.user_id = ?
        ORDER BY p.date DESC
        LIMIT ?
    """, (user_id, days))
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_recent_predictions(user_id, days=5):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT risk_level FROM predictions
        WHERE user_id = ?
        ORDER BY date DESC
        LIMIT ?
    """, (user_id, days))
    rows = cursor.fetchall()
    conn.close()
    return [r[0] for r in rows]

def get_recent_responses(user_id, days=5):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT mood_score, sleep_hours, stress_level FROM responses
        WHERE user_id = ?
        ORDER BY date DESC
        LIMIT ?
    """, (user_id, days))
    rows = cursor.fetchall()
    conn.close()
    return rows

if __name__ == "__main__":
    setup_database()
