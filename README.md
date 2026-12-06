# FitnessCoach AI

A student web-development + machine-learning project that predicts a workout category and intensity, then generates a starter workout plan.

## Live Demo

Try the application here:

[FitnessCoach AI - Live Website](https://fitness-coach-ai-12vs.onrender.com)

## What is included?

- Responsive HTML/CSS/JavaScript frontend
- Flask backend
- Two Random Forest classification pipelines:
  - Workout category prediction
  - Workout intensity prediction
- SQLite workout-plan history
- Optional generative AI API connection
- Local fallback plan generator so the project works without an API key

## Important note about the ML dataset

The first-run training script creates `machine_learning/demo_training_data.csv`, a **synthetic teaching dataset**. It is included so you can train and run the project immediately. Its labels are generated from simple rules and are not real-world or medically validated fitness recommendations. Do not report its test accuracy as evidence of real fitness prediction performance. For a serious evaluation, replace it with a suitable, licensed dataset, document its source, inspect its target labels, and retrain/evaluate the models.

## Requirements

- Python 3.10 or newer
- VS Code (recommended)
- Internet only if you want to use the optional AI API or download Python packages

## Setup in VS Code (Windows)

1. Extract the ZIP file.
2. Open the extracted `FitnessCoach-AI` folder in VS Code.
3. Open Terminal → New Terminal.
4. Create a virtual environment:

   ```powershell
   py -m venv .venv
   ```

5. Activate it:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt terminal and run:

   ```cmd
   .venv\Scripts\activate.bat
   ```

6. Install packages:

   ```powershell
   pip install -r requirements.txt
   ```

7. Train the ML models and create the demo CSV:

   ```powershell
   python train_models.py
   ```

8. Start the website:

   ```powershell
   python app.py
   ```

9. Open the local address shown in the terminal, normally `http://127.0.0.1:5000`.

Keep the terminal running while using the website. Press `Ctrl + C` to stop the server.

## Optional: enable generative AI

1. Copy `.env.example` and rename the copy to `.env`.
2. Add your API key to `AI_API_KEY` and set the API URL/model if required by your provider.
3. Restart Flask.

The app sends the submitted profile and ML predictions to the configured API. Keep the key private. Never place it in `static/js/main.js`, HTML, or a public GitHub repository. If the API is not configured or fails, the app uses its local fallback plan and marks it as `LOCAL DEMO PLAN`.

## How the ML part works

`train_models.py`:
- creates a synthetic example dataset;
- splits data into training and test sets;
- preprocesses numeric columns with scaling;
- one-hot encodes categorical columns;
- trains two Random Forest classifiers;
- prints accuracy and classification reports;
- saves the fitted pipelines in `machine_learning/models/`.

`machine_learning/predict.py` loads the saved models and predicts the category and intensity from a new profile.

## Project flow

User form → Flask API → BMI calculation → ML predictions → AI plan generation (or local fallback) → SQLite history → frontend result.

## Important limitations and safety

- This is an educational prototype, not a medical or clinical tool.
- BMI is a rough screening measure and is not a diagnosis or a complete health assessment.
- The synthetic model is for demonstrating the ML workflow only.
- The AI plan may be inaccurate. Review all exercises before use.
- Users with injuries, health conditions, pregnancy, pain, or exercise restrictions should seek advice from a qualified professional before starting a workout.
- The current `Mark session complete` action is a demo interaction; it does not yet provide a full calendar-based progress system.

## Updated dashboard pages
The interface now has four separate pages:
- `/` — Dashboard
- `/profile` — Build a workout profile
- `/workout` — Highlighted workout output and ML predictions
- `/progress` — Recent generated plan history

The workout result is intentionally emphasized with a purple/lime gradient panel, stronger border and glow. The background has subtle animated purple and lime ambient lighting that matches the existing theme.
