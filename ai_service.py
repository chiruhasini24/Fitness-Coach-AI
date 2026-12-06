import os
import requests

def _safe_template(profile, bmi, predictions):
    """Fallback plan used when no AI API key is configured or the API is unavailable."""
    location = profile["location"]
    equipment = profile["equipment"]
    goal = profile["goal"]
    level = profile["fitness_level"]
    duration = profile["duration"]

    if location == "Home" or equipment == "No equipment":
        exercises = [
            ("Marching in place", "2", "45 seconds", "30 sec"),
            ("Bodyweight squat", "2", "8-10 reps", "45 sec"),
            ("Wall push-up", "2", "8-10 reps", "45 sec"),
            ("Glute bridge", "2", "10 reps", "45 sec"),
            ("Standing knee raise", "2", "10 each side", "30 sec"),
        ]
    else:
        exercises = [
            ("Treadmill walk", "1", "5 minutes", "—"),
            ("Machine chest press (light)", "2", "8-10 reps", "60 sec"),
            ("Seated cable row (light)", "2", "8-10 reps", "60 sec"),
            ("Bodyweight squat", "2", "8-10 reps", "45 sec"),
            ("Easy cycling", "1", "5 minutes", "—"),
        ]

    if level == "Beginner":
        exercises = exercises[:4]

    lines = [
        f"YOUR STARTER WORKOUT — {duration} MINUTES",
        f"Goal: {goal} | Predicted category: {predictions['workout_category']}",
        f"Suggested intensity: {predictions['intensity']}",
        "",
        "Warm-up (5 minutes): easy walking or marching and gentle joint movements.",
        "",
        "Main session:"
    ]
    for name, sets, reps, rest in exercises:
        lines.append(f"• {name} — {sets} set(s), {reps}; rest: {rest}")
    lines += [
        "",
        "Cool-down (3–5 minutes): slow walking and comfortable gentle stretches.",
        "",
        "Progression: start comfortably. If the session feels easy and you recover well, increase only one variable gradually (reps, time, or resistance). Stop if you feel pain, dizziness, chest discomfort, or unusual shortness of breath.",
        "This is a general educational starter plan, not medical advice. Ask a qualified professional before exercising if you have an injury, medical condition, or activity restriction."
    ]
    return "\n".join(lines)

def generate_workout_plan(profile, bmi, predictions):
    api_key = os.getenv("AI_API_KEY", "").strip()
    endpoint = os.getenv("AI_API_URL", "https://api.openai.com/v1/chat/completions").strip()
    model = os.getenv("AI_MODEL", "gpt-4o-mini").strip()

    if not api_key:
        return _safe_template(profile, bmi, predictions), False

    system_prompt = (
        "You are a cautious general fitness education assistant. Create a practical, "
        "beginner-safe workout plan, not a diagnosis or medical prescription. Do not "
        "recommend extreme exercise, rapid weight loss, supplements, or calorie targets. "
        "Respect reported limitations: if any limitation is listed, advise professional "
        "clearance and avoid exercises that may aggravate it. Include warm-up, exercises "
        "with sets/reps/rest, cool-down, and safety reminders. Keep the plan within the "
        "requested duration. Return plain text."
    )
    user_prompt = (
        f"User profile: {profile}\nBMI (rough screening measure only): {bmi}\n"
        f"ML predictions: {predictions}\n"
        "Generate a suitable general workout plan. Do not infer medical fitness from BMI."
    )
    try:
        response = requests.post(
            endpoint,
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                "temperature": 0.5
            },
            timeout=35
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Empty AI response")
        return content.strip(), True
    except Exception:
        # Avoid exposing API errors or secrets in the browser; use safe local fallback.
        return _safe_template(profile, bmi, predictions), False
