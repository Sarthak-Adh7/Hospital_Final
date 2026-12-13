from pathlib import Path
from datetime import datetime
import joblib
import pandas as pd

_MODEL = None


def _bundle():
    global _MODEL
    if _MODEL is None:
        _MODEL = joblib.load(Path(__file__).resolve().parent / "models" / "appointment_model.joblib")
    return _MODEL


def predict_slot(appt_date, time_value, doctor_load=0, existing_bookings=0):
    """Return predicted wait/load for one appointment slot."""
    if isinstance(appt_date, str):
        appt_date = datetime.strptime(appt_date, "%Y-%m-%d").date()
    if isinstance(time_value, str):
        time_value = datetime.strptime(time_value, "%H:%M").time()
    hour = time_value.hour + time_value.minute / 60
    row = pd.DataFrame([{
        "day_of_week": appt_date.weekday(),
        "hour": hour,
        "doctor_load": doctor_load,
        "existing_bookings": existing_bookings,
    }])
    pred = _bundle()["model"].predict(row)[0]
    wait = max(1, int(round(pred[0])))
    load = max(0, min(100, int(round(pred[1]))))
    score = max(0, min(100, int(round(100 - (wait * 0.8) - (load * 0.35)))))
    return {"wait_time": wait, "load_percent": load, "score": score}


def predict_slots(appt_date, time_values, doctor_load=0, existing_bookings=None):
    """Batch-predict many slots in one model call for a faster Find Slots page."""
    if isinstance(appt_date, str):
        appt_date = datetime.strptime(appt_date, "%Y-%m-%d").date()
    existing_bookings = existing_bookings or [0] * len(time_values)
    rows = []
    for value, booked in zip(time_values, existing_bookings):
        t = datetime.strptime(value, "%H:%M").time() if isinstance(value, str) else value
        rows.append({
            "day_of_week": appt_date.weekday(),
            "hour": t.hour + t.minute / 60,
            "doctor_load": doctor_load,
            "existing_bookings": booked,
        })
    if not rows:
        return []
    predictions = _bundle()["model"].predict(pd.DataFrame(rows))
    results = []
    for pred in predictions:
        wait = max(1, int(round(pred[0])))
        load = max(0, min(100, int(round(pred[1]))))
        score = max(0, min(100, int(round(100 - (wait * 0.8) - (load * 0.35)))))
        results.append({"wait_time": wait, "load_percent": load, "score": score})
    return results
