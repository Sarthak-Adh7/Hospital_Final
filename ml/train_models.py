"""Train both Random Forest models and save evaluation metrics."""
from pathlib import Path
import json
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
MODELS = BASE / "models"
MODELS.mkdir(exist_ok=True)


def metrics(y_true, y_pred):
    return {
        "mae": round(float(mean_absolute_error(y_true, y_pred)), 3),
        "rmse": round(float(mean_squared_error(y_true, y_pred) ** 0.5), 3),
        "r2": round(float(r2_score(y_true, y_pred)), 3),
    }


def train_appointment():
    df = pd.read_csv(DATA / "appointment_training_data.csv")
    features = ["day_of_week", "hour", "doctor_load", "existing_bookings"]
    targets = ["wait_time", "load_percent"]
    X_train, X_test, y_train, y_test = train_test_split(df[features], df[targets], test_size=0.2, random_state=42)
    model = RandomForestRegressor(n_estimators=160, max_depth=12, min_samples_leaf=3, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    joblib.dump({"model": model, "features": features}, MODELS / "appointment_model.joblib")
    return {
        "wait_time": metrics(y_test["wait_time"], pred[:, 0]),
        "load_percent": metrics(y_test["load_percent"], pred[:, 1]),
    }


def train_bed():
    df = pd.read_csv(DATA / "bed_occupancy_training_data.csv")
    features = ["day_of_week", "total_beds", "current_occupied", "current_occupancy_pct", "scheduled_admissions", "expected_discharges", "emergency_pressure"]
    X_train, X_test, y_train, y_test = train_test_split(df[features], df["next_day_occupancy_pct"], test_size=0.2, random_state=42)
    model = RandomForestRegressor(n_estimators=140, max_depth=11, min_samples_leaf=3, random_state=42, n_jobs=1)
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    joblib.dump({"model": model, "features": features}, MODELS / "bed_occupancy_model.joblib")
    return metrics(y_test, pred)


if __name__ == "__main__":
    results = {"appointment_model": train_appointment(), "bed_occupancy_model": train_bed()}
    (MODELS / "metrics.json").write_text(json.dumps(results, indent=2))
    print(json.dumps(results, indent=2))
