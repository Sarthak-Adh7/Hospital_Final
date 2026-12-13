"""Generate deterministic synthetic hospital operations data for the college demo.

The project does not contain real hospital history, so the ML models are trained on
clearly labelled synthetic data. A fixed seed makes the datasets reproducible.
"""
from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
DATA.mkdir(exist_ok=True)
RNG = np.random.default_rng(42)


def generate_appointment_data(rows=5000):
    day = RNG.integers(0, 7, rows)
    hour = RNG.choice([9, 9.5, 10, 10.5, 11, 11.5, 12, 12.5, 14, 14.5, 15, 15.5, 16, 16.5, 17], rows)
    doctor_load = RNG.integers(0, 13, rows)
    existing_bookings = RNG.integers(0, 5, rows)
    is_weekend = (day >= 5).astype(int)
    morning_peak = ((hour >= 10) & (hour <= 12)).astype(int)

    demand = 24 + 3.2 * doctor_load + 10 * existing_bookings + 14 * morning_peak - 8 * is_weekend + RNG.normal(0, 5, rows)
    load_percent = np.clip(demand, 8, 100)
    wait_time = np.clip(4 + 0.32 * load_percent + 2.2 * existing_bookings + RNG.normal(0, 3, rows), 3, 60)

    df = pd.DataFrame({
        "day_of_week": day,
        "hour": hour,
        "doctor_load": doctor_load,
        "existing_bookings": existing_bookings,
        "wait_time": np.rint(wait_time).astype(int),
        "load_percent": np.rint(load_percent).astype(int),
    })
    df.to_csv(DATA / "appointment_training_data.csv", index=False)


def generate_bed_data(rows=7000):
    # Include small demo hospitals as well as larger facilities.  The target is
    # occupancy percentage, which generalises much better across capacities.
    total_beds = RNG.integers(3, 151, rows)
    current_pct = RNG.uniform(0.0, 0.92, rows)
    current_occupied = np.rint(total_beds * current_pct).astype(int)
    admissions = np.minimum(RNG.poisson(np.maximum(0.4, total_beds * 0.055)), total_beds)
    discharges = np.minimum(RNG.poisson(np.maximum(0.2, current_occupied * 0.10)), current_occupied)
    emergency = np.minimum(RNG.poisson(np.maximum(0.15, total_beds * 0.018)), total_beds)
    day = RNG.integers(0, 7, rows)
    weekend = (day >= 5).astype(int)

    # A small fraction of scheduled outpatient activity can translate to an
    # admission; appointments themselves are never treated as occupied beds.
    net = admissions + emergency - discharges - weekend
    next_occupied = np.clip(np.rint(current_occupied + net + RNG.normal(0, 1.2, rows)), 0, total_beds).astype(int)
    next_pct = next_occupied / total_beds

    df = pd.DataFrame({
        "day_of_week": day,
        "total_beds": total_beds,
        "current_occupied": current_occupied,
        "current_occupancy_pct": current_occupied / total_beds,
        "scheduled_admissions": admissions,
        "expected_discharges": discharges,
        "emergency_pressure": emergency,
        "next_day_occupancy_pct": next_pct,
    })
    df.to_csv(DATA / "bed_occupancy_training_data.csv", index=False)


if __name__ == "__main__":
    generate_appointment_data()
    generate_bed_data()
    print(f"Synthetic datasets written to {DATA}")
