from flask import Flask, render_template, request, jsonify
from pathlib import Path
import sqlite3
import os
from dotenv import load_dotenv

from machine_learning.predict import get_predictions
from ai_service import generate_workout_plan

load_dotenv()
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "fitness.db"

app = Flask(__name__)

def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS workout_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                name TEXT,
                goal TEXT,
                fitness_level TEXT,
                workout_category TEXT,
                intensity TEXT,
                duration INTEGER,
                plan_text TEXT
            )
        """)
        con.commit()

@app.route("/")
def home():
    return render_template("dashboard.html", active="dashboard")

@app.route("/profile")
def profile_page():
    return render_template("profile.html", active="profile")

@app.route("/workout")
def workout_page():
    return render_template("workout.html", active="workout")

@app.route("/progress")
def progress_page():
    return render_template("progress.html", active="progress")

@app.route("/api/generate", methods=["POST"])
def generate():
    data = request.get_json(silent=True) or {}
    required = ["age", "height_cm", "weight_kg", "goal", "fitness_level",
                "activity_level", "location", "duration", "frequency", "equipment"]
    missing = [key for key in required if data.get(key) in (None, "")]
    if missing:
        return jsonify({"error": "Please complete all required fields: " + ", ".join(missing)}), 400

    try:
        profile = {
            "age": int(data["age"]),
            "height_cm": float(data["height_cm"]),
            "weight_kg": float(data["weight_kg"]),
            "goal": str(data["goal"]),
            "fitness_level": str(data["fitness_level"]),
            "activity_level": str(data["activity_level"]),
            "location": str(data["location"]),
            "duration": int(data["duration"]),
            "frequency": int(data["frequency"]),
            "equipment": str(data["equipment"]),
            "sleep_hours": float(data.get("sleep_hours", 7)),
            "experience_months": int(data.get("experience_months", 0)),
            "limitations": str(data.get("limitations", "None reported")),
            "preferred_workout": str(data.get("preferred_workout", "Mixed"))
        }
    except (TypeError, ValueError):
        return jsonify({"error": "Please enter valid numeric values."}), 400

    if not (16 <= profile["age"] <= 90):
        return jsonify({"error": "For this student project demo, enter an age between 16 and 90."}), 400
    if not (100 <= profile["height_cm"] <= 230 and 30 <= profile["weight_kg"] <= 250):
        return jsonify({"error": "Please check the height and weight values."}), 400
    if not (15 <= profile["duration"] <= 90 and 1 <= profile["frequency"] <= 7):
        return jsonify({"error": "Workout duration or weekly frequency is outside the supported range."}), 400

    bmi = round(profile["weight_kg"] / ((profile["height_cm"] / 100) ** 2), 1)
    predictions = get_predictions(profile, bmi)
    plan, ai_used = generate_workout_plan(profile, bmi, predictions)

    with sqlite3.connect(DB_PATH) as con:
        con.execute("""
            INSERT INTO workout_history
            (name, goal, fitness_level, workout_category, intensity, duration, plan_text)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            str(data.get("name", "Guest"))[:80], profile["goal"], profile["fitness_level"],
            predictions["workout_category"], predictions["intensity"],
            profile["duration"], plan
        ))
        con.commit()

    return jsonify({
        "bmi": bmi,
        "bmi_note": "BMI is a rough screening measure, not a diagnosis or a complete measure of health.",
        "predictions": predictions,
        "plan": plan,
        "ai_used": ai_used
    })

@app.route("/api/history")
def history():
    with sqlite3.connect(DB_PATH) as con:
        rows = con.execute("""
            SELECT id, created_at, name, goal, workout_category, intensity, duration
            FROM workout_history ORDER BY id DESC LIMIT 10
        """).fetchall()
    return jsonify([
        {"id": r[0], "created_at": r[1], "name": r[2], "goal": r[3],
         "category": r[4], "intensity": r[5], "duration": r[6]} for r in rows
    ])

@app.route("/api/complete", methods=["POST"])
def complete():
    # Simple progress event endpoint; the starter version tracks completions in the browser.
    return jsonify({"message": "Workout completion recorded in this session."})

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
