"""
Train the two demo ML classifiers.

IMPORTANT:
This script creates a clearly labelled synthetic teaching dataset so the project
runs immediately. It is NOT real clinical/fitness evidence. Replace it with a
properly sourced, licensed and reviewed dataset before making real-world claims.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

ROOT = Path(__file__).resolve().parent
ML_DIR = ROOT / "machine_learning"
MODEL_DIR = ML_DIR / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)
DATA_PATH = ML_DIR / "demo_training_data.csv"

def make_demo_data(n=1800, seed=42):
    rng = np.random.default_rng(seed)
    goals = np.array(["Weight management", "Muscle building", "General fitness", "Endurance", "Flexibility"])
    levels = np.array(["Beginner", "Intermediate", "Advanced"])
    activity = np.array(["Sedentary", "Light", "Moderate", "Active"])
    locations = np.array(["Home", "Gym"])
    equipment = np.array(["No equipment", "Dumbbells", "Resistance bands", "Full gym"])
    preferred = np.array(["Cardio", "Strength", "Yoga", "Mixed"])

    rows = []
    for _ in range(n):
        age = int(rng.integers(18, 66))
        bmi = float(np.clip(rng.normal(24.5, 4.5), 16, 40))
        level = str(rng.choice(levels, p=[0.5, 0.35, 0.15]))
        goal = str(rng.choice(goals))
        act = str(rng.choice(activity, p=[0.25, 0.3, 0.3, 0.15]))
        exp = int(rng.integers(0, 61))
        loc = str(rng.choice(locations))
        freq = int(rng.integers(1, 7))
        sleep = float(np.clip(rng.normal(7, 1.2), 4, 10))
        equip = str(rng.choice(equipment))
        pref = str(rng.choice(preferred))

        if goal == "Endurance" or pref == "Cardio":
            category = "Cardio"
        elif goal == "Muscle building" or pref == "Strength":
            category = "Strength"
        elif goal == "Flexibility" or pref == "Yoga":
            category = "Flexibility"
        else:
            category = "Mixed"

        score = (level == "Advanced") * 2 + (level == "Intermediate") + (act == "Active") + (exp >= 18) + (freq >= 4) + (sleep >= 7)
        if age >= 60:
            score -= 1
        intensity = "Low" if score <= 1 else ("High" if score >= 5 else "Moderate")

        rows.append([age, bmi, level, goal, act, exp, loc, freq, sleep, equip, pref, category, intensity])

    columns = ["age", "bmi", "fitness_level", "goal", "activity_level",
               "experience_months", "location", "frequency", "sleep_hours",
               "equipment", "preferred_workout", "workout_category", "intensity"]
    return pd.DataFrame(rows, columns=columns)

def build_pipeline():
    numeric = ["age", "bmi", "experience_months", "frequency", "sleep_hours"]
    categorical = ["fitness_level", "goal", "activity_level", "location", "equipment", "preferred_workout"]
    prep = ColumnTransformer([
        ("num", StandardScaler(), numeric),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical)
    ])
    return prep

def train_target(df, target, filename):
    X = df.drop(columns=["workout_category", "intensity"])
    y = df[target]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    model = Pipeline([
        ("preprocess", build_pipeline()),
        ("classifier", RandomForestClassifier(
            n_estimators=180, max_depth=12, min_samples_leaf=2,
            random_state=42, class_weight="balanced"
        ))
    ])
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    print(f"\n===== {target.upper()} MODEL =====")
    print(f"Accuracy: {accuracy_score(y_test, pred):.3f}")
    print(classification_report(y_test, pred, zero_division=0))
    joblib.dump(model, MODEL_DIR / filename)

if __name__ == "__main__":
    df = make_demo_data()
    df.to_csv(DATA_PATH, index=False)
    print(f"Created demo dataset: {DATA_PATH}")
    print("Dataset shape:", df.shape)
    print("\nTraining labels are synthetic teaching labels, not expert-validated recommendations.")
    train_target(df, "workout_category", "workout_model.joblib")
    train_target(df, "intensity", "intensity_model.joblib")
    print("\nModels saved in machine_learning/models/")
