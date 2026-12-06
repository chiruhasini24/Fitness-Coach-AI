from pathlib import Path
import joblib
import pandas as pd

MODEL_DIR = Path(__file__).resolve().parent / "models"

def _load_model(filename):
    path = MODEL_DIR / filename
    if not path.exists():
        raise FileNotFoundError(
            f"Model file not found: {path}. Run 'python train_models.py' from the project folder first."
        )
    return joblib.load(path)

def get_predictions(profile, bmi):
    workout_model = _load_model("workout_model.joblib")
    intensity_model = _load_model("intensity_model.joblib")

    row = pd.DataFrame([{
        "age": profile["age"],
        "bmi": bmi,
        "fitness_level": profile["fitness_level"],
        "goal": profile["goal"],
        "activity_level": profile["activity_level"],
        "experience_months": profile["experience_months"],
        "location": profile["location"],
        "frequency": profile["frequency"],
        "sleep_hours": profile["sleep_hours"],
        "equipment": profile["equipment"],
        "preferred_workout": profile["preferred_workout"]
    }])

    return {
        "workout_category": str(workout_model.predict(row)[0]),
        "intensity": str(intensity_model.predict(row)[0])
    }
