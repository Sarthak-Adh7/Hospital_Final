from pathlib import Path
import joblib
import pandas as pd

_MODEL = None


def _bundle():
    global _MODEL
    if _MODEL is None:
        _MODEL = joblib.load(Path(__file__).resolve().parent / "models" / "bed_occupancy_model.joblib")
    return _MODEL


def predict_next_day(day_of_week, total_beds, current_occupied, scheduled_admissions=0, expected_discharges=0, emergency_pressure=0):
    if total_beds <= 0:
        return 0
    row = pd.DataFrame([{
        "day_of_week": day_of_week,
        "total_beds": total_beds,
        "current_occupied": current_occupied,
        "current_occupancy_pct": current_occupied / total_beds,
        "scheduled_admissions": scheduled_admissions,
        "expected_discharges": expected_discharges,
        "emergency_pressure": emergency_pressure,
    }])
    predicted_pct = float(_bundle()["model"].predict(row)[0])
    predicted_pct = max(0.0, min(1.0, predicted_pct))
    value = int(round(predicted_pct * total_beds))
    return max(0, min(total_beds, value))
